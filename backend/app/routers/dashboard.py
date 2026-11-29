from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ..database import get_db
from ..models import Post
from ..schemas import PostOut
from ..security import reader
from ..services import queries as q

router = APIRouter(prefix="/api", tags=["dashboard"])


@router.get("/stats/overview")
def stats_overview(db: Session = Depends(get_db), _=Depends(reader)):
    data = q.overview(db)
    ids = data.pop("recent_reports")
    posts = db.scalars(select(Post).where(Post.id.in_(ids)).options(selectinload(Post.locations), selectinload(Post.needs))).all() if ids else []
    by_id = {p.id: p for p in posts}
    data["recent_reports"] = [PostOut.model_validate(by_id[i]) for i in ids if i in by_id]
    return data


@router.get("/stats/analytics")
def stats_analytics(db: Session = Depends(get_db), _=Depends(reader)):
    return q.analytics(db)


@router.get("/stats/needs")
def stats_needs(db: Session = Depends(get_db), _=Depends(reader)):
    return q.needs_summary(db)


@router.get("/stats/resources")
def stats_resources(db: Session = Depends(get_db), _=Depends(reader)):
    return q.resources_summary(db)


@router.get("/map/markers")
def map_markers(f: q.PostFilters = Depends(), include_state_level: bool = Query(True), db: Session = Depends(get_db), _=Depends(reader)):
    """Only posts whose location was resolved to real coordinates become markers; the rest are counted, never invented."""
    base = f.apply(select(Post))
    posts = db.scalars(base.order_by(Post.posted_at.desc()).limit(1500)).all()
    markers, unmapped, approx = [], 0, 0
    for p in posts:
        if p.lat is None or p.lon is None:
            unmapped += 1
            continue
        if p.location_precision == "state":
            approx += 1
            if not include_state_level:
                continue
        markers.append({
            "id": p.id, "lat": p.lat, "lon": p.lon, "category": p.category, "urgency": p.urgency, "disaster_type": p.disaster_type,
            "location_name": p.location_name, "precision": p.location_precision, "text": p.text[:280], "language": p.language,
            "confidence": p.confidence, "verification_status": p.verification_status, "posted_at": p.posted_at,
            "is_simulated": p.is_simulated, "casualty_mentioned": p.casualty_mentioned, "affected_count": p.affected_count,
            "needs": [n.need_type for n in p.needs],
        })
    return {"markers": markers, "unmapped": unmapped, "approximate": approx, "total": len(posts)}
