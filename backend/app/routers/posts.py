from __future__ import annotations

import csv
import io
import json
from datetime import datetime

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from ..database import get_db
from ..models import Post, User, VerificationEvent, utcnow
from ..nlp.pipeline import analyze
from ..schemas import (AnalyzeIn, PostCreate, PostList, PostOut, VerificationEventOut, VerificationUpdate)
from ..security import reader, reviewer
from ..services.ingest import ingest_text
from ..services.queries import URGENCY_RANK, PostFilters
from ..services.settings_service import get_settings_dict
from ..ws import manager

router = APIRouter(prefix="/api", tags=["posts"])

SORTS = {
    "newest": [Post.posted_at.desc()], "oldest": [Post.posted_at.asc()],
    "urgency": [Post.urgency_score.desc(), Post.posted_at.desc()],
    "confidence": [Post.confidence.desc()], "confidence_asc": [Post.confidence.asc()],
}
MAX_IMPORT = 500


def _load(db: Session, post_id: int) -> Post:
    post = db.scalar(select(Post).where(Post.id == post_id).options(selectinload(Post.locations), selectinload(Post.needs)))
    if not post:
        raise HTTPException(404, "Post not found")
    return post


@router.get("/posts", response_model=PostList)
def list_posts(f: PostFilters = Depends(), sort: str = Query("newest"), limit: int = Query(25, ge=1, le=200),
               offset: int = Query(0, ge=0), db: Session = Depends(get_db), _=Depends(reader)):
    base = f.apply(select(Post))
    total = db.scalar(select(func.count()).select_from(base.subquery())) or 0
    stmt = base.order_by(*SORTS.get(sort, SORTS["newest"])).limit(limit).offset(offset).options(
        selectinload(Post.locations), selectinload(Post.needs))
    return PostList(items=db.scalars(stmt).all(), total=total, limit=limit, offset=offset)


@router.get("/posts/{post_id}", response_model=PostOut)
def get_post(post_id: int, db: Session = Depends(get_db), _=Depends(reader)):
    return _load(db, post_id)


@router.get("/posts/{post_id}/history")
def post_history(post_id: int, db: Session = Depends(get_db), _=Depends(reader)):
    post = _load(db, post_id)
    return {
        "processing": [{"step": h.step, "detail": h.detail, "latency_ms": h.latency_ms, "at": h.created_at} for h in post.history],
        "verification": [VerificationEventOut.model_validate(e) for e in sorted(post.events, key=lambda e: e.created_at)],
    }


@router.post("/posts", response_model=PostOut, status_code=201)
def submit_post(body: PostCreate, user: User = Depends(reviewer), db: Session = Depends(get_db)):
    """Manual submission - the text is analysed immediately."""
    post = ingest_text(db, body.text, source="manual", author_handle=body.author_handle or user.email,
                       posted_at=body.posted_at)
    return _load(db, post.id)


@router.post("/nlp/analyze")
def analyze_only(body: AnalyzeIn, db: Session = Depends(get_db), _=Depends(reader)):
    """Stateless preview: run the pipeline without saving anything."""
    cfg = get_settings_dict(db)
    return analyze(body.text, tuple(cfg["enabled_languages"])).to_dict()


def _rows_from_upload(filename: str, raw: bytes) -> list[dict]:
    text = raw.decode("utf-8-sig")
    if filename.lower().endswith(".json"):
        data = json.loads(text)
        if isinstance(data, dict):
            data = data.get("posts", [])
        return [r if isinstance(r, dict) else {"text": str(r)} for r in data]
    if filename.lower().endswith(".csv"):
        return list(csv.DictReader(io.StringIO(text)))
    raise HTTPException(400, "Upload a .csv or .json file")


@router.post("/posts/import")
async def import_posts(file: UploadFile = File(...), user: User = Depends(reviewer), db: Session = Depends(get_db)):
    """Import a CSV (columns: text, optional author, posted_at) or JSON (list of objects/strings) file."""
    raw = await file.read()
    if len(raw) > 2_000_000:
        raise HTTPException(413, "File too large (max 2 MB)")
    try:
        rows = _rows_from_upload(file.filename or "", raw)
    except (json.JSONDecodeError, UnicodeDecodeError, csv.Error) as e:
        raise HTTPException(400, f"Could not read file: {e}")
    if len(rows) > MAX_IMPORT:
        raise HTTPException(400, f"Too many rows ({len(rows)}). Maximum is {MAX_IMPORT} per import.")
    stats = {"rows": len(rows), "imported": 0, "relevant": 0, "duplicates": 0, "filtered": 0, "skipped": 0}
    for row in rows:
        text = (row.get("text") or row.get("content") or "").strip()
        if len(text) < 5 or len(text) > 2000:
            stats["skipped"] += 1
            continue
        posted = None
        if row.get("posted_at"):
            try:
                posted = datetime.fromisoformat(str(row["posted_at"]).replace("Z", "+00:00")).replace(tzinfo=None)
            except ValueError:
                posted = None
        post = ingest_text(db, text, source="import", author_handle=str(row.get("author") or row.get("author_handle") or "")[:80],
                           posted_at=posted, notify=False)
        stats["imported"] += 1
        stats["relevant"] += post.is_relevant
        stats["duplicates"] += post.is_duplicate
        stats["filtered"] += not post.is_relevant
    await manager.broadcast({"type": "import", "imported": stats["imported"]})
    return stats


@router.patch("/posts/{post_id}/verification", response_model=PostOut)
def update_verification(post_id: int, body: VerificationUpdate, user: User = Depends(reviewer), db: Session = Depends(get_db)):
    post = _load(db, post_id)
    if body.status in ("verified", "rejected") and len(body.note.strip()) < 5:
        raise HTTPException(422, "Please add a note explaining the basis for verifying or rejecting this report")
    old = post.verification_status
    post.verification_status = body.status
    post.verification_note = body.note.strip()
    post.verified_by = user.email if body.status in ("verified", "rejected") else None
    post.verified_at = utcnow() if body.status in ("verified", "rejected") else None
    post.events.append(VerificationEvent(old_status=old, new_status=body.status, note=body.note.strip(), user_email=user.email))
    db.commit()
    manager.broadcast_threadsafe({"type": "verification", "id": post.id, "status": body.status})
    return _load(db, post_id)
