"""Rule-based information extraction.

Everything here is explainable: each result carries the evidence (matched words)
so a reviewer can see *why* the system decided something.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from .gazetteer import Place, find_places
from .lexicons import (
    CASUALTY_TERMS, DISASTER_TERMS, FALSE_POSITIVE_TERMS, NEED_TERMS, NEGATORS, OFFER_TERMS, PEOPLE_WORDS,
    REQUEST_TERMS, UPDATE_TERMS, URGENCY_CRITICAL, URGENCY_HIGH, URGENCY_MEDIUM,
)
from .textutils import WORD_CHARS, TermSet, fold

DISASTER_SETS = {k: TermSet(v) for k, v in DISASTER_TERMS.items()}
NEED_SETS = {k: TermSet(v) for k, v in NEED_TERMS.items()}
FALSE_POSITIVES = TermSet(FALSE_POSITIVE_TERMS)
OFFER_SET, REQUEST_SET, UPDATE_SET = TermSet(OFFER_TERMS), TermSet(REQUEST_TERMS), TermSet(UPDATE_TERMS)
CRIT_SET, HIGH_SET, MED_SET = TermSet(URGENCY_CRITICAL), TermSet(URGENCY_HIGH), TermSet(URGENCY_MEDIUM)
CASUALTY_SET = TermSet(CASUALTY_TERMS)

_PEOPLE_RE = re.compile(rf"(\d[\d,]*(?:\.\d+)?)\s*(lakh|lakhs|thousand|crore|हजार|लाख|ਹਜ਼ਾਰ|ਲੱਖ)?\s*\+?\s*(?:{PEOPLE_WORDS})(?![{WORD_CHARS}])")
_MULT = {"lakh": 100_000, "lakhs": 100_000, "लाख": 100_000, "ਲੱਖ": 100_000, "thousand": 1000, "हजार": 1000, "ਹਜ਼ਾਰ": 1000, "crore": 10_000_000}
_CASUALTY_NUM_BEFORE = re.compile(
    rf"(\d[\d,]*)\s*(?:[^\d\s.,;!?]+\s+){{0,2}}?(?:dead|died|killed|deaths?|bodies|missing|drowned|मौत|मृत|मारे|लापता|ਮੌਤ|ਮਰ|ਮ੍ਰਿਤਕ|ਲਾਪਤਾ|ਲਾਸ਼)"
)
_CASUALTY_NUM_AFTER = re.compile(
    r"(?:death toll|casualties|fatalities|मृतकों की संख्या|मौतों की संख्या|ਮੌਤਾਂ ਦੀ ਗਿਣਤੀ)[^\d]{0,30}(\d[\d,]*)"
)
_UNRESOLVED_RE = re.compile(r"\b(?:in|at|near|from|around|of)\s+([A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+)?)")
_UNRESOLVED_STOP = {
    "India", "Please", "The", "We", "Our", "I", "My", "It", "This", "That", "There", "Help", "Urgent", "Emergency",
    "Sir", "NDRF", "SDRF", "IMD", "NDMA", "SOS", "Army", "Police", "Govt", "Monday", "Tuesday", "Wednesday", "Thursday",
    "Friday", "Saturday", "Sunday", "North", "South", "East", "West", "Central",
}


# --------------------------------------------------------------------- relevance
@dataclass
class HazardEvidence:
    disaster_type: str | None
    type_scores: dict[str, float]
    type_confidence: float
    hits: dict[str, list[str]]
    false_positive_hits: list[str] = field(default_factory=list)


def detect_disaster_type(folded: str) -> HazardEvidence:
    scores: dict[str, float] = {}
    hits: dict[str, list[str]] = {}
    for dtype, ts in DISASTER_SETS.items():
        h = ts.hits(folded)
        if h:
            hits[dtype] = h
            scores[dtype] = float(len(set(h)) + 0.5 * (len(h) - len(set(h))))
    # "other" is a weak generic bucket: only wins when nothing specific matched.
    specific = {k: v for k, v in scores.items() if k != "other"}
    if specific:
        best = max(specific, key=specific.get)
        total = sum(specific.values())
        conf = 0.55 + 0.4 * (specific[best] / total) * min(1.0, specific[best] / 2)
    elif "other" in scores:
        best, conf = "other", 0.5
    else:
        best, conf = None, 0.0
    return HazardEvidence(best, scores, round(min(conf, 0.97), 3), hits, FALSE_POSITIVES.hits(folded))


# --------------------------------------------------------------------- needs
def extract_needs(folded: str) -> list[dict]:
    needs = []
    for ntype, ts in NEED_SETS.items():
        h = ts.hits(folded)
        if h:
            needs.append({"type": ntype, "evidence": sorted(set(h))[:5]})
    # "rescue" duplicated by evacuation/boat posts is fine; keep order stable
    return needs


# --------------------------------------------------------------------- category cues
def category_cues(folded: str) -> dict[str, float]:
    """Rule-based evidence for each category, normalised to sum to 1."""
    off, req, upd = OFFER_SET.count(folded), REQUEST_SET.count(folded), UPDATE_SET.count(folded)
    # ``help`` inside an offer ("ready to help") should not look like a request
    raw = {"resource_offer": off * 1.0, "rescue_request": req * 1.0, "general_update": upd * 0.8}
    total = sum(raw.values())
    if total == 0:
        return {"resource_offer": 0.2, "rescue_request": 0.2, "general_update": 0.6}
    return {k: v / total for k, v in raw.items()}


# --------------------------------------------------------------------- people / casualties
def _to_int(s: str) -> int | None:
    try:
        return int(s.replace(",", ""))
    except ValueError:
        return None


def extract_affected_count(folded: str) -> int | None:
    best = None
    for m in _PEOPLE_RE.finditer(folded):
        try:
            n = int(float(m.group(1).replace(",", "")) * _MULT.get(m.group(2) or "", 1))
        except ValueError:
            continue
        if 0 < n < 100_000_000:
            best = n if best is None else max(best, n)
    return best


def extract_casualties(folded: str) -> dict:
    mentioned = False
    for m in CASUALTY_SET.find(folded):
        before = folded[max(0, m.start() - 25): m.start()]
        after = folded[m.end(): m.end() + 18]
        if any(n in before for n in NEGATORS) or any(n in after for n in ("नहीं", "ਨਹੀਂ", "none", "nil")):
            continue
        mentioned = True
        break
    count = None
    if mentioned:
        for rx in (_CASUALTY_NUM_BEFORE, _CASUALTY_NUM_AFTER):
            m = rx.search(folded)
            if m:
                count = _to_int(m.group(1))
                break
    return {"mentioned": mentioned, "count": count}


# --------------------------------------------------------------------- urgency
def score_urgency(folded: str, category: str, affected: int | None, casualty: bool) -> tuple[str, int, list[str]]:
    crit, high, med = CRIT_SET.hits(folded), HIGH_SET.hits(folded), MED_SET.hits(folded)
    score = 4 * min(len(set(crit)), 2) + 2 * min(len(set(high)), 3) + min(len(set(med)), 2)
    signals = sorted(set(crit))[:4] + sorted(set(high))[:4]
    if affected:
        if affected >= 50:
            score += 2
        elif affected >= 10:
            score += 1
        signals.append(f"{affected} people")
    if casualty:
        score += 2
        signals.append("casualty mention")

    if category == "resource_offer":
        return "low", score, signals
    if category == "rescue_request":
        score += 2  # a direct request for help is never "low"
        level = "critical" if score >= 8 else "high" if score >= 4 else "medium"
        return level, score, signals
    # general update: informational, so it can be at most "high"
    level = "high" if score >= 4 else "medium" if score >= 1 else "low"
    return level, score, signals


# --------------------------------------------------------------------- locations
def extract_locations(original: str, folded: str) -> list[dict]:
    """Gazetteer lookup first (gives real coordinates); unknown place names are kept without coordinates."""
    out: list[dict] = []
    hits = find_places(folded)
    # Specific places (city) before broad ones (state); within a precision keep text order.
    hits.sort(key=lambda h: (0 if h[0].precision == "city" else 1, h[2]))
    for place, alias, _pos in hits:
        out.append({
            "name": place.name, "state": place.state, "lat": place.lat, "lon": place.lon,
            "precision": place.precision, "matched_text": alias, "confidence": 0.9 if place.precision == "city" else 0.6,
            "resolved": True,
        })
    known = {fold(o["name"]) for o in out} | {fold(o["matched_text"]) for o in out}
    for m in _UNRESOLVED_RE.finditer(original):
        cand = m.group(1).strip()
        first = cand.split()[0]
        if first in _UNRESOLVED_STOP or fold(cand) in known:
            continue
        if any(fold(cand) in k or k in fold(cand) for k in known):
            continue
        out.append({"name": cand, "state": None, "lat": None, "lon": None, "precision": "unresolved",
                    "matched_text": cand, "confidence": 0.3, "resolved": False})
        known.add(fold(cand))
        if len(out) >= 6:
            break
    return out
