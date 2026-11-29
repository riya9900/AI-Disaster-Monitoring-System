"""Ingestion: run the NLP pipeline on a text and store everything it found."""
from __future__ import annotations

import time
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import Post, PostLocation, PostNeed, ProcessingHistory, utcnow
from ..nlp.duplicates import find_duplicate
from ..nlp.pipeline import analyze
from ..nlp.textutils import normalize_for_duplicates, text_hash
from ..ws import manager
from .settings_service import get_settings_dict

NEED_KIND = {"rescue_request": "need", "resource_offer": "offer", "general_update": "mention"}


def _duplicate_candidates(db: Session, limit: int = 1000) -> list[tuple]:
    rows = db.execute(
        select(Post.id, Post.normalized_text).where(Post.is_relevant.is_(True), Post.is_duplicate.is_(False))
        .order_by(Post.id.desc()).limit(limit)
    ).all()
    if not rows:
        return []
    ids = [r[0] for r in rows]
    places: dict[int, set[str]] = {i: set() for i in ids}
    for pid, name in db.execute(select(PostLocation.post_id, PostLocation.name).where(PostLocation.post_id.in_(ids))):
        places[pid].add(name)
    return [(pid, norm, frozenset(places[pid])) for pid, norm in rows]


def ingest_text(
    db: Session, text: str, *, source: str = "manual", is_simulated: bool = False, scenario: str | None = None,
    author_handle: str = "", external_id: str | None = None, posted_at: datetime | None = None, notify: bool = True,
) -> Post | None:
    """Analyse and store one post.  Returns None when ``external_id`` was already ingested."""
    if external_id and db.scalar(select(Post.id).where(Post.external_id == external_id)):
        return None
    cfg = get_settings_dict(db)
    t0 = time.perf_counter()
    a = analyze(text, tuple(cfg["enabled_languages"]))
    norm = normalize_for_duplicates(text)

    post = Post(
        text=text, normalized_text=norm, text_hash=text_hash(norm), source=source, author_handle=author_handle,
        external_id=external_id, is_simulated=is_simulated, scenario=scenario, posted_at=posted_at or utcnow(),
        language=a.language, language_confidence=a.language_confidence, is_relevant=a.is_relevant,
        category=a.category, category_probs=a.category_probs, disaster_type=a.disaster_type,
        disaster_type_confidence=a.disaster_type_confidence, urgency=a.urgency, urgency_score=a.urgency_score,
        urgency_signals=a.urgency_signals, confidence=a.overall_confidence,
        needs_review=a.is_relevant and a.overall_confidence < cfg["low_confidence_threshold"],
        affected_count=a.affected_count, casualty_mentioned=a.casualty_mentioned, casualty_count=a.casualty_count,
        analysis_notes=a.notes, model_version=a.model, verification_status="unverified",
    )
    if a.primary_location:
        pl = a.primary_location
        post.location_name, post.location_state = pl["name"], pl["state"]
        post.lat, post.lon, post.location_precision = pl["lat"], pl["lon"], pl["precision"]

    for i, loc in enumerate(a.locations):
        post.locations.append(PostLocation(
            name=loc["name"], state=loc["state"], lat=loc["lat"], lon=loc["lon"], precision=loc["precision"],
            matched_text=loc["matched_text"], confidence=loc["confidence"], is_primary=(i == 0)))
    kind = NEED_KIND.get(a.category, "mention")
    for n in a.needs:
        post.needs.append(PostNeed(need_type=n["type"], kind=kind, evidence=n["evidence"]))

    steps = [("ingested", f"source={source}, language={a.language}", a.latency_ms)]
    if not a.is_relevant:
        steps.append(("filtered", "; ".join(a.notes) or "classified as not emergency-related", 0.0))
    else:
        steps.append(("classified", f"{a.category} / {a.disaster_type} / urgency={a.urgency} / confidence={a.overall_confidence}", 0.0))
        dup = find_duplicate(norm, _duplicate_candidates(db), cfg["duplicate_threshold"],
                             frozenset(l["name"] for l in a.locations))
        if dup:
            post.is_duplicate, post.duplicate_of_id, post.duplicate_similarity = True, dup[0], round(dup[1], 3)
            steps.append(("duplicate", f"duplicate of post #{dup[0]} (similarity {dup[1]:.2f})", 0.0))
    total_ms = round((time.perf_counter() - t0) * 1000, 2)
    for step, detail, ms in steps:
        post.history.append(ProcessingHistory(step=step, detail=detail, latency_ms=ms or 0.0))
    post.latency_ms = total_ms
    db.add(post)
    db.commit()
    db.refresh(post)

    if notify:
        manager.broadcast_threadsafe({"type": "post", "id": post.id, "category": post.category, "urgency": post.urgency,
                                      "relevant": post.is_relevant, "duplicate": post.is_duplicate})
    return post
