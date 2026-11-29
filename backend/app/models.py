"""Database tables.

posts                one row per ingested text (relevant, irrelevant and duplicates are all kept)
post_locations       every place found in a post (with coordinates only when the gazetteer knows them)
post_needs           needs (for requests) or offered resources (for offers) found in a post
processing_history   audit trail of what the pipeline did to each post
verification_events  who changed a post's verification status, when and why
evaluation_results   saved evaluation runs (all numbers computed from the labelled set)
users, app_settings  accounts and runtime settings
"""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)  # stored as naive UTC


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(120), default="")
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(20), default="reviewer")  # admin | reviewer | viewer
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)


class Post(Base):
    __tablename__ = "posts"
    id: Mapped[int] = mapped_column(primary_key=True)
    text: Mapped[str] = mapped_column(Text)
    normalized_text: Mapped[str] = mapped_column(Text, default="")
    text_hash: Mapped[str] = mapped_column(String(64), index=True, default="")
    source: Mapped[str] = mapped_column(String(60), default="manual")  # simulated | manual | import | bluesky
    author_handle: Mapped[str] = mapped_column(String(80), default="")
    external_id: Mapped[str | None] = mapped_column(String(120), unique=True, nullable=True)
    is_simulated: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    scenario: Mapped[str | None] = mapped_column(String(40), nullable=True)
    posted_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    # --- AI output
    language: Mapped[str] = mapped_column(String(10), default="unknown", index=True)
    language_confidence: Mapped[float] = mapped_column(Float, default=0.0)
    is_relevant: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    category: Mapped[str] = mapped_column(String(20), default="irrelevant", index=True)
    category_probs: Mapped[dict] = mapped_column(JSON, default=dict)
    disaster_type: Mapped[str | None] = mapped_column(String(20), nullable=True, index=True)
    disaster_type_confidence: Mapped[float] = mapped_column(Float, default=0.0)
    urgency: Mapped[str] = mapped_column(String(10), default="low", index=True)
    urgency_score: Mapped[int] = mapped_column(Integer, default=0)
    urgency_signals: Mapped[list] = mapped_column(JSON, default=list)
    confidence: Mapped[float] = mapped_column(Float, default=0.0)
    needs_review: Mapped[bool] = mapped_column(Boolean, default=False)  # confidence below the configured threshold
    affected_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    casualty_mentioned: Mapped[bool] = mapped_column(Boolean, default=False)
    casualty_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    analysis_notes: Mapped[list] = mapped_column(JSON, default=list)
    model_version: Mapped[str] = mapped_column(String(80), default="")
    latency_ms: Mapped[float] = mapped_column(Float, default=0.0)

    # primary location (denormalised for fast map / filter queries)
    location_name: Mapped[str | None] = mapped_column(String(120), nullable=True, index=True)
    location_state: Mapped[str | None] = mapped_column(String(80), nullable=True)
    lat: Mapped[float | None] = mapped_column(Float, nullable=True)
    lon: Mapped[float | None] = mapped_column(Float, nullable=True)
    location_precision: Mapped[str | None] = mapped_column(String(12), nullable=True)  # city | state | unresolved

    # --- duplicates
    is_duplicate: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    duplicate_of_id: Mapped[int | None] = mapped_column(ForeignKey("posts.id", ondelete="SET NULL"), nullable=True)
    duplicate_similarity: Mapped[float | None] = mapped_column(Float, nullable=True)

    # --- human verification (AI never sets "verified")
    verification_status: Mapped[str] = mapped_column(String(20), default="unverified", index=True)
    verification_note: Mapped[str] = mapped_column(Text, default="")
    verified_by: Mapped[str | None] = mapped_column(String(255), nullable=True)
    verified_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    locations: Mapped[list["PostLocation"]] = relationship(back_populates="post", cascade="all, delete-orphan")
    needs: Mapped[list["PostNeed"]] = relationship(back_populates="post", cascade="all, delete-orphan")
    history: Mapped[list["ProcessingHistory"]] = relationship(back_populates="post", cascade="all, delete-orphan")
    events: Mapped[list["VerificationEvent"]] = relationship(back_populates="post", cascade="all, delete-orphan")

    __table_args__ = (Index("ix_posts_active", "is_relevant", "is_duplicate", "posted_at"),)


class PostLocation(Base):
    __tablename__ = "post_locations"
    id: Mapped[int] = mapped_column(primary_key=True)
    post_id: Mapped[int] = mapped_column(ForeignKey("posts.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(120))
    state: Mapped[str | None] = mapped_column(String(80), nullable=True)
    lat: Mapped[float | None] = mapped_column(Float, nullable=True)
    lon: Mapped[float | None] = mapped_column(Float, nullable=True)
    precision: Mapped[str] = mapped_column(String(12), default="unresolved")
    matched_text: Mapped[str] = mapped_column(String(120), default="")
    confidence: Mapped[float] = mapped_column(Float, default=0.0)
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False)
    post: Mapped[Post] = relationship(back_populates="locations")


class PostNeed(Base):
    __tablename__ = "post_needs"
    id: Mapped[int] = mapped_column(primary_key=True)
    post_id: Mapped[int] = mapped_column(ForeignKey("posts.id", ondelete="CASCADE"), index=True)
    need_type: Mapped[str] = mapped_column(String(20), index=True)
    kind: Mapped[str] = mapped_column(String(10), default="need")  # need | offer | mention
    evidence: Mapped[list] = mapped_column(JSON, default=list)
    post: Mapped[Post] = relationship(back_populates="needs")


class ProcessingHistory(Base):
    __tablename__ = "processing_history"
    id: Mapped[int] = mapped_column(primary_key=True)
    post_id: Mapped[int] = mapped_column(ForeignKey("posts.id", ondelete="CASCADE"), index=True)
    step: Mapped[str] = mapped_column(String(30))  # ingested | filtered | duplicate | classified
    detail: Mapped[str] = mapped_column(Text, default="")
    latency_ms: Mapped[float] = mapped_column(Float, default=0.0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, index=True)
    post: Mapped[Post] = relationship(back_populates="history")


class VerificationEvent(Base):
    __tablename__ = "verification_events"
    id: Mapped[int] = mapped_column(primary_key=True)
    post_id: Mapped[int] = mapped_column(ForeignKey("posts.id", ondelete="CASCADE"), index=True)
    old_status: Mapped[str] = mapped_column(String(20))
    new_status: Mapped[str] = mapped_column(String(20))
    note: Mapped[str] = mapped_column(Text, default="")
    user_email: Mapped[str] = mapped_column(String(255), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, index=True)
    post: Mapped[Post] = relationship(back_populates="events")


class EvaluationResult(Base):
    __tablename__ = "evaluation_results"
    id: Mapped[int] = mapped_column(primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, index=True)
    model_version: Mapped[str] = mapped_column(String(80), default="")
    dataset_size: Mapped[int] = mapped_column(Integer, default=0)
    metrics: Mapped[dict] = mapped_column(JSON, default=dict)


class AppSetting(Base):
    __tablename__ = "app_settings"
    key: Mapped[str] = mapped_column(String(60), primary_key=True)
    value: Mapped[dict] = mapped_column(JSON, default=dict)
