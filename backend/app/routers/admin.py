from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..config import get_settings
from ..database import get_db
from ..integrations import bluesky
from ..models import EvaluationResult, User
from ..schemas import SettingsOut, SettingsUpdate, SimulateIn
from ..security import admin, reader, reviewer
from ..services import simulation as sim
from ..services.evaluation_service import run_and_store
from ..services.ingest import ingest_text
from ..services.settings_service import get_settings_dict, update_settings
from ..ws import manager

router = APIRouter(prefix="/api", tags=["admin"])
log = logging.getLogger("disaster.admin")


@router.get("/settings", response_model=SettingsOut)
def read_settings(db: Session = Depends(get_db), _=Depends(reader)):
    return get_settings_dict(db)


@router.put("/settings", response_model=SettingsOut)
def write_settings(body: SettingsUpdate, _: User = Depends(admin), db: Session = Depends(get_db)):
    changes = body.model_dump(exclude_none=True)
    if "enabled_languages" in changes and not changes["enabled_languages"]:
        raise HTTPException(422, "Keep at least one language enabled")
    return update_settings(db, changes)


@router.get("/system")
def system_info(db: Session = Depends(get_db), _=Depends(reader)):
    s = get_settings()
    return {
        "app": s.app_name, "version": s.app_version, "environment": s.environment,
        "database": "SQLite (local file)" if s.is_sqlite else "PostgreSQL",
        "public_read": s.public_read, "bluesky_configured": bluesky.is_configured(),
        "simulation_running": sim.runner.running, "simulation_remaining": sim.remaining_streamed(db),
        "websocket_clients": len(manager.active),
    }


@router.post("/simulation/seed")
def simulation_seed(body: SimulateIn, _: User = Depends(reviewer), db: Session = Depends(get_db)):
    """Release the next few held-back SIMULATED posts immediately."""
    n = sim.next_streamed(db, body.scenario, body.count)
    if n == 0:
        n = sim.seed_simulated(db, include_streamed=True, scenario=body.scenario)
    return {"released": n, "remaining": sim.remaining_streamed(db)}


@router.post("/simulation/start")
async def simulation_start(body: SimulateIn, _: User = Depends(reviewer)):
    sim.runner.start(body.scenario)
    return {"running": sim.runner.running, "scenario": body.scenario}


@router.post("/simulation/stop")
async def simulation_stop(_: User = Depends(reviewer)):
    sim.runner.stop()
    return {"running": False}


@router.delete("/simulation")
def simulation_clear(_: User = Depends(admin), db: Session = Depends(get_db)):
    """Delete every SIMULATED post (manual / imported posts are kept)."""
    sim.runner.stop()
    return {"deleted": sim.clear_simulated(db)}


@router.post("/simulation/reset")
def simulation_reset(_: User = Depends(admin), db: Session = Depends(get_db)):
    sim.runner.stop()
    deleted = sim.clear_simulated(db)
    return {"deleted": deleted, "seeded": sim.seed_simulated(db)}


@router.get("/evaluation")
def latest_evaluation(db: Session = Depends(get_db), _=Depends(reader)):
    row = db.query(EvaluationResult).order_by(EvaluationResult.id.desc()).first()
    if not row:
        raise HTTPException(404, "No evaluation has been run yet")
    return {"id": row.id, "created_at": row.created_at, "model_version": row.model_version,
            "dataset_size": row.dataset_size, "metrics": row.metrics}


@router.post("/evaluation/run")
def run_eval(_: User = Depends(reviewer), db: Session = Depends(get_db)):
    row = run_and_store(db)
    return {"id": row.id, "created_at": row.created_at, "model_version": row.model_version,
            "dataset_size": row.dataset_size, "metrics": row.metrics}


@router.post("/integrations/bluesky/pull")
def bluesky_pull(_: User = Depends(admin), db: Session = Depends(get_db)):
    if not bluesky.is_configured():
        raise HTTPException(503, "Bluesky is not configured. Set BLUESKY_HANDLE and BLUESKY_APP_PASSWORD in backend/.env")
    imported = 0
    try:
        for query in bluesky.QUERIES:
            for item in bluesky.fetch_posts(query, 20):
                post = ingest_text(db, item["text"], source="bluesky", author_handle=item["author"][:80],
                                   external_id=f"bsky:{item['uri']}"[:120], notify=False)
                imported += post is not None
    except Exception as e:  # network / auth errors from the external service
        log.warning("bluesky pull failed: %s", e)
        raise HTTPException(502, f"Bluesky request failed: {e}")
    return {"imported": imported}
