"""Language detection for English, Hindi and Punjabi.

Method: Unicode *script* counting.  Devanagari -> Hindi, Gurmukhi -> Punjabi,
Latin -> English (or romanised Hindi when several Hinglish marker words occur).
This is deterministic, fast and needs no model download.  Its limit: Hindi vs
Marathi/Nepali (also Devanagari) cannot be told apart, and romanised Punjabi is
not supported.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from .lexicons import ROMAN_HINDI_MARKERS

_DEV = re.compile(r"[ऀ-ॿ]")
_GUR = re.compile(r"[਀-੿]")
_LAT = re.compile(r"[A-Za-z]")
_WORD = re.compile(r"[a-z]+")
SUPPORTED = ("en", "hi", "pa")


@dataclass
class LanguageResult:
    code: str  # en | hi | pa | unknown
    confidence: float
    script: str  # Latin | Devanagari | Gurmukhi | none
    romanized: bool = False


def detect_language(text: str) -> LanguageResult:
    dev, gur, lat = len(_DEV.findall(text)), len(_GUR.findall(text)), len(_LAT.findall(text))
    total = dev + gur + lat
    if total == 0:
        return LanguageResult("unknown", 0.0, "none")

    shares = {"Devanagari": dev / total, "Gurmukhi": gur / total, "Latin": lat / total}
    script = max(shares, key=shares.get)
    share = shares[script]

    if script == "Devanagari":
        return LanguageResult("hi", round(min(0.99, 0.5 + share / 2), 2), script)
    if script == "Gurmukhi":
        return LanguageResult("pa", round(min(0.99, 0.5 + share / 2), 2), script)

    # Latin script: English unless there are clear Hinglish markers.
    words = _WORD.findall(text.lower())
    if words:
        hits = sum(1 for w in words if w in ROMAN_HINDI_MARKERS)
        ratio = hits / len(words)
        if hits >= 3 and ratio >= 0.2:
            return LanguageResult("hi", round(min(0.9, 0.5 + ratio), 2), script, romanized=True)
    return LanguageResult("en", round(min(0.99, 0.5 + share / 2), 2), script)
