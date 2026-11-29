"""Simulated disaster events: seeding and the live "stream" demo.  All rows are labelled is_simulated=True."""
from __future__ import annotations

import asyncio
import logging
import random
from datetime import timedelta

from fastapi.concurrency import run_in_threadpool
from sqlalchemy import delete, select

from ..data.simulated_posts import SCENARIOS, all_posts
from ..database import SessionLocal
from ..models import Post, utcnow
from ..ws import manager
from .ingest import ingest_text
from .settings_service import get_settings_dict

log = logging.getLogger("disaster.sim")


def _external_id(scenario: str, idx: int) -> str:
    return f"sim:{scenario}:{idx}"


def seed_simulated(db, include_streamed: bool = False, scenario: str = "all") -> int:
    """Insert simulated posts that are not already present.  Returns how many were added."""
    now = utcnow()
    added = 0
    rows = sorted(all_posts(), key=lambda r: -r[4])  # oldest first
    for sc, idx, lang, text, mins, streamed in rows:
        if scenario != "all" and sc != scenario:
            continue
        if streamed and not include_streamed:
            continue
        post = ingest_text(db, text, source="simulated", is_simulated=True, scenario=sc,
                           author_handle=f"sim_user_{(idx * 7 + len(sc) * 13) % 97 + 10}",
                           external_id=_external_id(sc, idx), posted_at=now - timedelta(minutes=mins), notify=False)
        added += post is not None
    return added


def next_streamed(db, scenario: str = "all", count: int = 1) -> int:
    """Release the next held-back simulated posts (posted_at = now)."""
    pending = []
    for sc, idx, lang, text, mins, streamed in all_posts():
        if not streamed or (scenario != "all" and sc != scenario):
            continue
        if not db.scalar(select(Post.id).where(Post.external_id == _external_id(sc, idx))):
            pending.append((sc, idx, text))
    random.shuffle(pending)
    done = 0
    for sc, idx, text in pending[:count]:
        post = ingest_text(db, text, source="simulated", is_simulated=True, scenario=sc,
                           author_handle=f"sim_user_{random.randint(10, 99)}", external_id=_external_id(sc, idx),
                           posted_at=utcnow())
        done += post is not None
    return done


def remaining_streamed(db) -> int:
    """How many held-back simulated posts have not been released yet."""
    return sum(
        1 for sc, idx, _lang, _text, _mins, streamed in all_posts()
        if streamed and not db.scalar(select(Post.id).where(Post.external_id == _external_id(sc, idx)))
    )


def clear_simulated(db) -> int:
    ids = db.scalars(select(Post.id).where(Post.is_simulated.is_(True))).all()
    if ids:
        db.execute(delete(Post).where(Post.is_simulated.is_(True)))
        db.commit()
    return len(ids)


class SimulationRunner:
    """Background task that releases one simulated post every few seconds."""

    def __init__(self) -> None:
        self.task: asyncio.Task | None = None
        self.scenario = "all"

    @property
    def running(self) -> bool:
        return self.task is not None and not self.task.done()

    def start(self, scenario: str = "all") -> None:
        if self.running:
            return
        self.scenario = scenario
        self.task = asyncio.create_task(self._loop())

    def stop(self) -> None:
        if self.task:
            self.task.cancel()
            self.task = None

    def _step(self) -> int:
        db = SessionLocal()
        try:
            return next_streamed(db, self.scenario, 1)
        finally:
            db.close()

    def _interval(self) -> int:
        db = SessionLocal()
        try:
            return int(get_settings_dict(db)["simulation_interval_seconds"])
        finally:
            db.close()

    async def _loop(self) -> None:
        try:
            while True:
                released = await run_in_threadpool(self._step)
                if not released:
                    await manager.broadcast({"type": "simulation", "state": "finished"})
                    break
                await asyncio.sleep(await run_in_threadpool(self._interval))
        except asyncio.CancelledError:
            pass
        finally:
            await manager.broadcast({"type": "simulation", "state": "stopped"})


runner = SimulationRunner()
