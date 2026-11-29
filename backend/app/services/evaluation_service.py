from __future__ import annotations

from sqlalchemy.orm import Session

from ..models import EvaluationResult
from ..nlp.evaluation import run_evaluation
from ..nlp.pipeline import PIPELINE_VERSION
from ..nlp.classifier import MODEL_NAME
from .settings_service import get_settings_dict


def run_and_store(db: Session) -> EvaluationResult:
    cfg = get_settings_dict(db)
    metrics = run_evaluation(duplicate_threshold=cfg["duplicate_threshold"])
    row = EvaluationResult(model_version=f"{MODEL_NAME}+rules v{PIPELINE_VERSION}", dataset_size=metrics["dataset"]["posts"], metrics=metrics)
    db.add(row)
    db.commit()
    db.refresh(row)
    return row
