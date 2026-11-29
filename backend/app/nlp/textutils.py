"""Text helpers shared by every NLP component.

Why this file exists
--------------------
Hindi (Devanagari) and Punjabi (Gurmukhi) are written with combining marks
(vowel signs, nukta, virama).  Python's ``\\w`` does not treat those marks as
word characters, so a naive ``\\bword\\b`` regex breaks on them.  We therefore
build our own "word boundary" that understands Indic scripts, and we fold
spelling variants (nukta, chandrabindu) so that ``फ़िरोज़पुर`` and ``फिरोजपुर``
are treated as the same word.
"""
from __future__ import annotations

import hashlib
import re
import unicodedata

# Characters that can be part of a word in Latin, Devanagari or Gurmukhi text.
WORD_CHARS = r"\wऀ-ॿ਀-੿"

_DIGIT_TABLE = {ord(c): str(i) for i, c in enumerate("०१२३४५६७८९")}
_DIGIT_TABLE.update({ord(c): str(i) for i, c in enumerate("੦੧੨੩੪੫੬੭੮੯")})

_URL_RE = re.compile(r"https?://\S+|www\.\S+", re.I)
_MENTION_RE = re.compile(r"@\w+")
_RT_RE = re.compile(r"^\s*(rt|RT)\s*:?\s*")
_SPACE_RE = re.compile(r"\s+")


def fold(text: str) -> str:
    """Lower-case and fold spelling variants so lexicon matching is robust.

    * strips the nukta in Devanagari (U+093C) and Gurmukhi (U+0A3C)
    * maps chandrabindu (ँ) to anusvara (ं)
    * converts Devanagari / Gurmukhi digits to ASCII digits
    """
    text = unicodedata.normalize("NFD", text)
    text = text.replace("़", "").replace("਼", "")
    text = text.replace("ँ", "ं")
    text = unicodedata.normalize("NFC", text)
    return text.translate(_DIGIT_TABLE).lower()


def normalize_for_duplicates(text: str) -> str:
    """Aggressive normalisation used only for duplicate detection."""
    text = _URL_RE.sub(" ", text)
    text = _RT_RE.sub("", text)
    text = _MENTION_RE.sub(" ", text)
    text = text.replace("#", " ")
    text = fold(text)
    text = re.sub(rf"[^{WORD_CHARS}\s]", " ", text)
    return _SPACE_RE.sub(" ", text).strip()


def text_hash(normalized: str) -> str:
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


class TermSet:
    """A set of lexicon terms compiled into one regex.

    * a term ending in ``*`` may be followed by more letters (prefix match)
    * otherwise the term must stand alone as a whole word
    * spaces inside a term match any run of whitespace
    """

    def __init__(self, terms: list[str]):
        self.terms = terms
        parts = []
        for raw in terms:
            prefix = raw.endswith("*")
            term = fold(raw.rstrip("*")).strip()
            if not term:
                continue
            pat = r"\s+".join(re.escape(p) for p in term.split())
            parts.append(pat if prefix else pat + rf"(?![{WORD_CHARS}])")
        # longest terms first so the most specific phrase wins
        parts.sort(key=len, reverse=True)
        self._re = re.compile(rf"(?<![{WORD_CHARS}])(?:" + "|".join(parts) + ")") if parts else None

    def find(self, folded_text: str) -> list[re.Match]:
        return list(self._re.finditer(folded_text)) if self._re else []

    def hits(self, folded_text: str) -> list[str]:
        return [m.group(0) for m in self.find(folded_text)]

    def count(self, folded_text: str) -> int:
        return len(self.find(folded_text))
