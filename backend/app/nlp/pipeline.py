"""The end-to-end analysis pipeline: raw text in, structured emergency data out.

Hybrid design
-------------
1. ``language``     - script detection (language.py)
2. ``hazard``       - lexicon scoring for flood / earthquake / fire / landslide / storm / other
3. ``category``     - blend of an ML classifier (65%) and rule cues (35%)
4. ``relevance``    - rules veto posts with no emergency vocabulary; the ML model vetoes idioms
5. ``extraction``   - needs, locations (gazetteer), counts, casualties
6. ``urgency``      - transparent additive scoring (extractor.score_urgency)
7. ``confidence``   - weighted blend, documented in ``overall_confidence``

Nothing in this module touches the database, so it can be unit-tested alone.
"""
from __future__ import annotations

import time
from dataclasses import asdict, dataclass, field

from . import extractor as ex
from .classifier import MODEL_NAME, classifier
from .language import SUPPORTED, detect_language
from .textutils import fold

PIPELINE_VERSION = "1.0"
ML_WEIGHT, RULE_WEIGHT = 0.65, 0.35
CATEGORIES = ["rescue_request", "resource_offer", "general_update"]


@dataclass
class Analysis:
    language: str
    language_confidence: float
    romanized: bool
    is_relevant: bool
    relevance_confidence: float
    category: str  # rescue_request | resource_offer | general_update | irrelevant
    category_probs: dict[str, float]
    disaster_type: str | None
    disaster_type_confidence: float
    urgency: str
    urgency_score: int
    urgency_signals: list[str]
    needs: list[dict]
    locations: list[dict]
    primary_location: dict | None
    affected_count: int | None
    casualty_mentioned: bool
    casualty_count: int | None
    overall_confidence: float
    latency_ms: float
    notes: list[str] = field(default_factory=list)
    model: str = f"{MODEL_NAME}+rules v{PIPELINE_VERSION}"

    def to_dict(self) -> dict:
        return asdict(self)


def analyze(text: str, enabled_languages: tuple[str, ...] = SUPPORTED) -> Analysis:
    t0 = time.perf_counter()
    notes: list[str] = []
    folded = fold(text)

    lang = detect_language(text)
    hazard = ex.detect_disaster_type(folded)
    needs = ex.extract_needs(folded)

    # ---- relevance ---------------------------------------------------------
    probs = classifier.predict_proba(text)
    p_irrelevant = probs.get("irrelevant", 0.0)
    has_vocab = hazard.disaster_type is not None or bool(needs)
    relevant = has_vocab and p_irrelevant < 0.6
    if hazard.false_positive_hits and hazard.disaster_type and not needs and p_irrelevant >= 0.35:
        relevant = False
        notes.append("idiom/advert pattern: " + ", ".join(hazard.false_positive_hits[:2]))
    if lang.code not in enabled_languages and lang.code != "unknown":
        relevant = False
        notes.append(f"language '{lang.code}' is disabled in settings")
    if not has_vocab:
        notes.append("no emergency vocabulary found")
    relevance_conf = round(1 - p_irrelevant if relevant else max(p_irrelevant, 0.0 if has_vocab else 0.9), 3)

    # ---- category ----------------------------------------------------------
    cues = ex.category_cues(folded)
    ml = {c: probs.get(c, 0.0) for c in CATEGORIES}
    ml_total = sum(ml.values()) or 1.0
    blended = {c: ML_WEIGHT * ml[c] / ml_total + RULE_WEIGHT * cues[c] for c in CATEGORIES}
    category = max(blended, key=blended.get) if relevant else "irrelevant"
    cat_conf = blended.get(category, 0.0) if relevant else p_irrelevant

    # ---- information extraction -------------------------------------------
    affected = ex.extract_affected_count(folded)
    cas = ex.extract_casualties(folded)
    locations = ex.extract_locations(text, folded)
    primary = locations[0] if locations else None

    if relevant:
        urgency, u_score, signals = ex.score_urgency(folded, category, affected, cas["mentioned"])
    else:
        urgency, u_score, signals = "low", 0, []

    disaster_type = hazard.disaster_type if relevant else hazard.disaster_type
    if relevant and disaster_type is None:
        disaster_type = "other"
    type_conf = hazard.type_confidence if hazard.disaster_type else (0.4 if relevant else 0.0)

    # ---- overall confidence ------------------------------------------------
    # 50% category probability, 25% hazard evidence, 15% location evidence, 10% language confidence
    loc_conf = primary["confidence"] if primary else 0.0
    overall = 0.5 * cat_conf + 0.25 * type_conf + 0.15 * loc_conf + 0.10 * lang.confidence
    if not relevant:
        overall = relevance_conf

    return Analysis(
        language=lang.code, language_confidence=lang.confidence, romanized=lang.romanized,
        is_relevant=relevant, relevance_confidence=relevance_conf,
        category=category, category_probs={k: round(v, 4) for k, v in blended.items()},
        disaster_type=disaster_type, disaster_type_confidence=round(type_conf, 3),
        urgency=urgency, urgency_score=u_score, urgency_signals=signals,
        needs=needs if relevant else [], locations=locations if relevant else [],
        primary_location=primary if relevant else None,
        affected_count=affected if relevant else None,
        casualty_mentioned=cas["mentioned"] if relevant else False,
        casualty_count=cas["count"] if relevant else None,
        overall_confidence=round(max(0.0, min(overall, 0.99)), 3),
        latency_ms=round((time.perf_counter() - t0) * 1000, 2), notes=notes,
    )
