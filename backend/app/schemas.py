"""Pydantic request / response models."""
from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

Verification = Literal["unverified", "under_review", "verified", "rejected"]
Category = Literal["rescue_request", "resource_offer", "general_update", "irrelevant"]
Urgency = Literal["critical", "high", "medium", "low"]


class ORM(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# ---------------------------------------------------------------- auth
class LoginIn(BaseModel):
    email: str
    password: str


class UserOut(ORM):
    id: int
    email: str
    name: str
    role: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class UserCreate(BaseModel):
    email: str = Field(min_length=5, max_length=255)
    name: str = Field(default="", max_length=120)
    password: str = Field(min_length=8, max_length=72)
    role: Literal["admin", "reviewer", "viewer"] = "reviewer"


# ---------------------------------------------------------------- posts
class LocationOut(ORM):
    name: str
    state: str | None
    lat: float | None
    lon: float | None
    precision: str
    confidence: float
    is_primary: bool


class NeedOut(ORM):
    need_type: str
    kind: str
    evidence: list[str] = []


class PostOut(ORM):
    id: int
    text: str
    source: str
    author_handle: str
    is_simulated: bool
    scenario: str | None
    posted_at: datetime
    created_at: datetime
    language: str
    language_confidence: float
    is_relevant: bool
    category: str
    category_probs: dict
    disaster_type: str | None
    disaster_type_confidence: float
    urgency: str
    urgency_score: int
    urgency_signals: list
    confidence: float
    needs_review: bool
    affected_count: int | None
    casualty_mentioned: bool
    casualty_count: int | None
    analysis_notes: list
    model_version: str
    latency_ms: float
    location_name: str | None
    location_state: str | None
    lat: float | None
    lon: float | None
    location_precision: str | None
    is_duplicate: bool
    duplicate_of_id: int | None
    duplicate_similarity: float | None
    verification_status: str
    verification_note: str
    verified_by: str | None
    verified_at: datetime | None
    locations: list[LocationOut] = []
    needs: list[NeedOut] = []


class PostList(BaseModel):
    items: list[PostOut]
    total: int
    limit: int
    offset: int


class PostCreate(BaseModel):
    text: str = Field(min_length=5, max_length=2000)
    author_handle: str = Field(default="", max_length=80)
    posted_at: datetime | None = None

    @field_validator("text")
    @classmethod
    def strip_text(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 5:
            raise ValueError("text is too short")
        return v


class AnalyzeIn(BaseModel):
    text: str = Field(min_length=2, max_length=2000)


class VerificationUpdate(BaseModel):
    status: Verification
    note: str = Field(default="", max_length=1000)


class VerificationEventOut(ORM):
    old_status: str
    new_status: str
    note: str
    user_email: str
    created_at: datetime


class SimulateIn(BaseModel):
    scenario: Literal["flood", "earthquake", "fire", "all"] = "all"
    count: int = Field(default=5, ge=1, le=50)


class SettingsOut(BaseModel):
    duplicate_threshold: float
    low_confidence_threshold: float
    enabled_languages: list[str]
    refresh_seconds: int
    simulation_interval_seconds: int


class SettingsUpdate(BaseModel):
    duplicate_threshold: float | None = Field(default=None, ge=0.3, le=1.0)
    low_confidence_threshold: float | None = Field(default=None, ge=0.0, le=1.0)
    enabled_languages: list[Literal["en", "hi", "pa"]] | None = None
    refresh_seconds: int | None = Field(default=None, ge=5, le=300)
    simulation_interval_seconds: int | None = Field(default=None, ge=1, le=60)
