"""Runtime settings stored in the database (editable from the Settings page)."""
from __future__ import annotations

from sqlalchemy.orm import Session

from ..models import AppSetting

DEFAULTS = {
    "duplicate_threshold": 0.55,
    "low_confidence_threshold": 0.6,
    "enabled_languages": ["en", "hi", "pa"],
    "refresh_seconds": 15,
    "simulation_interval_seconds": 4,
}


def get_settings_dict(db: Session) -> dict:
    out = dict(DEFAULTS)
    for row in db.query(AppSetting).all():
        if row.key in DEFAULTS:
            out[row.key] = row.value.get("v", DEFAULTS[row.key])
    return out


def update_settings(db: Session, changes: dict) -> dict:
    for key, value in changes.items():
        if key not in DEFAULTS or value is None:
            continue
        row = db.get(AppSetting, key)
        if row:
            row.value = {"v": value}
        else:
            db.add(AppSetting(key=key, value={"v": value}))
    db.commit()
    return get_settings_dict(db)
