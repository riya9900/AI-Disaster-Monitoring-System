"""Shared query helpers: post filters and statistics for every dashboard page."""
from __future__ import annotations

import statistics
from collections import Counter, defaultdict
from datetime import timedelta

from fastapi import Query
from sqlalchemy import Select, and_, func, or_, select
from sqlalchemy.orm import Session

from ..models import EvaluationResult, Post, PostNeed, ProcessingHistory, VerificationEvent, utcnow

URGENCY_RANK = {"critical": 4, "high": 3, "medium": 2, "low": 1}
ACTIVE = and_(Post.is_relevant.is_(True), Post.is_duplicate.is_(False))


class PostFilters:
    """Query-string filters shared by /posts and /map."""

    def __init__(
        self,
        search: str | None = Query(None, max_length=200),
        category: str | None = Query(None),
        disaster_type: str | None = Query(None),
        urgency: str | None = Query(None),
        verification: str | None = Query(None),
        language: str | None = Query(None),
        need: str | None = Query(None),
        location: str | None = Query(None),
        simulated: bool | None = Query(None),
        include_hidden: bool = Query(False, description="include irrelevant posts and duplicates"),
        only_hidden: str | None = Query(None, description="'irrelevant' or 'duplicate'"),
        needs_review: bool | None = Query(None),
        casualty: bool | None = Query(None),
    ):
        self.__dict__.update(locals())
        del self.__dict__["self"]

    def apply(self, stmt: Select) -> Select:
        if self.only_hidden == "irrelevant":
            stmt = stmt.where(Post.is_relevant.is_(False))
        elif self.only_hidden == "duplicate":
            stmt = stmt.where(Post.is_duplicate.is_(True), Post.is_relevant.is_(True))
        elif not self.include_hidden:
            stmt = stmt.where(ACTIVE)
        if self.search:
            like = f"%{self.search.strip()}%"
            stmt = stmt.where(or_(Post.text.ilike(like), Post.location_name.ilike(like), Post.author_handle.ilike(like)))
        for col, val in ((Post.category, self.category), (Post.disaster_type, self.disaster_type), (Post.urgency, self.urgency),
                         (Post.verification_status, self.verification), (Post.language, self.language),
                         (Post.location_name, self.location)):
            if val:
                stmt = stmt.where(col.in_(val.split(",")))
        if self.need:
            stmt = stmt.where(Post.id.in_(select(PostNeed.post_id).where(PostNeed.need_type.in_(self.need.split(",")))))
        if self.simulated is not None:
            stmt = stmt.where(Post.is_simulated.is_(self.simulated))
        if self.needs_review is not None:
            stmt = stmt.where(Post.needs_review.is_(self.needs_review))
        if self.casualty is not None:
            stmt = stmt.where(Post.casualty_mentioned.is_(self.casualty))
        return stmt


def _counts(db: Session, col, where=ACTIVE) -> dict:
    return {k: v for k, v in db.execute(select(col, func.count()).where(where).group_by(col)).all() if k is not None}


def _post_count_with_need(db: Session, needs: list[str], extra) -> int:
    return db.scalar(select(func.count(func.distinct(Post.id))).join(PostNeed, PostNeed.post_id == Post.id)
                     .where(ACTIVE, extra, PostNeed.need_type.in_(needs))) or 0


def overview(db: Session) -> dict:
    total = db.scalar(select(func.count()).select_from(Post)) or 0
    irrelevant = db.scalar(select(func.count()).select_from(Post).where(Post.is_relevant.is_(False))) or 0
    dups = db.scalar(select(func.count()).select_from(Post).where(Post.is_relevant.is_(True), Post.is_duplicate.is_(True))) or 0
    active = db.scalar(select(func.count()).select_from(Post).where(ACTIVE)) or 0
    cats = _counts(db, Post.category)
    urg = _counts(db, Post.urgency)
    ver = _counts(db, Post.verification_status)
    rescue = Post.category == "rescue_request"
    cards = {
        "processed_total": total, "monitored_posts": active, "filtered_irrelevant": irrelevant, "duplicates_filtered": dups,
        "rescue_requests": cats.get("rescue_request", 0), "resource_offers": cats.get("resource_offer", 0),
        "general_updates": cats.get("general_update", 0), "critical_emergencies": urg.get("critical", 0),
        "medical_requests": _post_count_with_need(db, ["medicine", "medical_team"], rescue),
        "food_water_requests": _post_count_with_need(db, ["food", "water"], rescue),
        "shelter_requests": _post_count_with_need(db, ["shelter", "clothing"], rescue),
        "verified": ver.get("verified", 0), "unverified": ver.get("unverified", 0) + ver.get("under_review", 0),
        "rejected": ver.get("rejected", 0), "casualty_reports": db.scalar(select(func.count()).select_from(Post).where(ACTIVE, Post.casualty_mentioned.is_(True))) or 0,
        "unverified_casualty_reports": db.scalar(select(func.count()).select_from(Post).where(
            ACTIVE, Post.casualty_mentioned.is_(True), Post.verification_status != "verified")) or 0,
    }

    # hourly timeline (last 24 h)
    now = utcnow().replace(minute=0, second=0, microsecond=0)
    buckets = {now - timedelta(hours=h): Counter() for h in range(23, -1, -1)}
    for posted, cat in db.execute(select(Post.posted_at, Post.category).where(ACTIVE, Post.posted_at >= now - timedelta(hours=24))):
        key = posted.replace(minute=0, second=0, microsecond=0)
        if key in buckets:
            buckets[key][cat] += 1
    timeline = [{"hour": k.isoformat(), "rescue_request": c["rescue_request"], "resource_offer": c["resource_offer"],
                 "general_update": c["general_update"]} for k, c in buckets.items()]

    loc_rows = db.execute(
        select(Post.location_name, func.count(), func.sum(func.cast(Post.urgency == "critical", Integer_()))).where(ACTIVE, Post.location_name.is_not(None))
        .group_by(Post.location_name).order_by(func.count().desc()).limit(8)).all()
    top_locations = [{"name": n, "count": c, "critical": int(k or 0)} for n, c, k in loc_rows]

    recent = db.scalars(select(Post).where(ACTIVE, Post.category == "rescue_request").order_by(Post.posted_at.desc()).limit(40)).all()
    recent.sort(key=lambda p: (-URGENCY_RANK[p.urgency], -p.posted_at.timestamp()))

    activity = []
    for h, p in db.execute(select(ProcessingHistory, Post).join(Post, Post.id == ProcessingHistory.post_id)
                           .where(ProcessingHistory.step.in_(["classified", "filtered", "duplicate"]))
                           .order_by(ProcessingHistory.id.desc()).limit(10)):
        activity.append({"type": h.step, "at": h.created_at.isoformat(), "post_id": p.id, "text": p.text[:110], "detail": h.detail})
    for e, p in db.execute(select(VerificationEvent, Post).join(Post, Post.id == VerificationEvent.post_id)
                           .order_by(VerificationEvent.id.desc()).limit(6)):
        activity.append({"type": "verification", "at": e.created_at.isoformat(), "post_id": p.id, "text": p.text[:110],
                         "detail": f"{e.old_status} → {e.new_status} by {e.user_email}"})
    activity.sort(key=lambda a: a["at"], reverse=True)

    return {
        "cards": cards, "timeline": timeline, "priority_distribution": urg, "disaster_types": _counts(db, Post.disaster_type),
        "category_distribution": cats, "top_locations": top_locations, "recent_reports": [p.id for p in recent[:6]],
        "activity": activity[:12], "has_simulated": bool(db.scalar(select(func.count()).select_from(Post).where(Post.is_simulated.is_(True)))),
    }


def Integer_():  # tiny helper to avoid importing at module top for a single use
    from sqlalchemy import Integer
    return Integer


def analytics(db: Session) -> dict:
    all_lat = [r for (r,) in db.execute(select(Post.latency_ms))]
    all_lat.sort()
    p95 = all_lat[min(len(all_lat) - 1, int(0.95 * len(all_lat)))] if all_lat else 0
    dup_rows = db.execute(select(Post.duplicate_similarity).where(Post.is_duplicate.is_(True))).all()
    exact = sum(1 for (s,) in dup_rows if s is not None and s >= 0.999)
    total = db.scalar(select(func.count()).select_from(Post)) or 0
    relevant = db.scalar(select(func.count()).select_from(Post).where(Post.is_relevant.is_(True))) or 0
    ev = db.scalar(select(EvaluationResult).order_by(EvaluationResult.id.desc()).limit(1))
    return {
        "processed_total": total, "relevant": relevant, "irrelevant": total - relevant,
        "duplicates": {"total": len(dup_rows), "exact": exact, "near": len(dup_rows) - exact,
                       "share_of_relevant": round(len(dup_rows) / relevant, 4) if relevant else 0},
        "by_language": _counts(db, Post.language, Post.is_relevant.is_(True)),
        "by_language_all": {k: v for k, v in db.execute(select(Post.language, func.count()).group_by(Post.language)).all()},
        "category_distribution": _counts(db, Post.category), "urgency_distribution": _counts(db, Post.urgency),
        "disaster_types": _counts(db, Post.disaster_type), "verification": _counts(db, Post.verification_status),
        "needs_review": db.scalar(select(func.count()).select_from(Post).where(ACTIVE, Post.needs_review.is_(True))) or 0,
        "live_latency_ms": {"mean": round(statistics.mean(all_lat), 2) if all_lat else 0,
                            "median": round(statistics.median(all_lat), 2) if all_lat else 0, "p95": round(p95, 2),
                            "samples": len(all_lat)},
        "evaluation": ({"id": ev.id, "created_at": ev.created_at.isoformat(), "model_version": ev.model_version,
                        "dataset_size": ev.dataset_size, "metrics": ev.metrics} if ev else None),
    }


def needs_summary(db: Session) -> dict:
    rows = db.execute(
        select(PostNeed.need_type, Post.location_name, Post.urgency, Post.id)
        .join(Post, Post.id == PostNeed.post_id).where(ACTIVE, PostNeed.kind == "need")).all()
    by_type: dict[str, dict] = defaultdict(lambda: {"count": 0, "critical": 0, "post_ids": []})
    matrix: dict[str, Counter] = defaultdict(Counter)
    loc_totals: Counter = Counter()
    for ntype, loc, urg, pid in rows:
        d = by_type[ntype]
        d["count"] += 1
        d["critical"] += urg == "critical"
        d["post_ids"].append(pid)
        key = loc or "Unknown location"
        matrix[ntype][key] += 1
        loc_totals[key] += 1
    top_locs = [l for l, _ in loc_totals.most_common(10)]
    return {
        "by_type": {k: {"count": v["count"], "critical": v["critical"]} for k, v in by_type.items()},
        "locations": top_locs,
        "matrix": {nt: {l: matrix[nt].get(l, 0) for l in top_locs} for nt in matrix},
        "total_need_mentions": len(rows),
    }


def resources_summary(db: Session) -> dict:
    rows = db.execute(select(PostNeed.need_type, func.count(func.distinct(Post.id))).join(Post, Post.id == PostNeed.post_id)
                      .where(ACTIVE, PostNeed.kind == "offer").group_by(PostNeed.need_type)).all()
    offers = db.scalar(select(func.count()).select_from(Post).where(ACTIVE, Post.category == "resource_offer")) or 0
    return {"total_offers": offers, "by_type": {k: v for k, v in rows}}
