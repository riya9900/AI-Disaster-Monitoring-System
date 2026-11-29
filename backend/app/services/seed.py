"""First-run setup: admin user, evaluation baseline and demo data."""
from __future__ import annotations

import logging

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..config import get_settings
from ..models import EvaluationResult, Post, User
from ..security import hash_password
from .evaluation_service import run_and_store
from .simulation import seed_simulated

log = logging.getLogger("disaster.seed")


def ensure_user(db: Session, email: str, password: str, role: str, name: str) -> None:
    if not email or not password:
        return
    user = db.scalar(select(User).where(User.email == email))
    if user is None:
        db.add(User(email=email, name=name, password_hash=hash_password(password), role=role))
        db.commit()
        log.info("created %s account %s", role, email)


def run_startup_tasks(db: Session) -> None:
    s = get_settings()
    ensure_user(db, s.admin_email, s.admin_password, "admin", "Administrator")
    ensure_user(db, s.reviewer_email, s.reviewer_password, "reviewer", "Reviewer")
    if not db.scalar(select(func.count()).select_from(EvaluationResult)):
        run_and_store(db)
    if s.seed_demo_data and not db.scalar(select(func.count()).select_from(Post)):
        n = seed_simulated(db)
        log.info("seeded %d SIMULATED posts", n)
