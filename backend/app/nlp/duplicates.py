"""Exact and near-duplicate detection.

* Exact duplicates: SHA-256 of the normalised text (URLs, @mentions, RT prefix,
  punctuation and case removed).
* Near duplicates: Jaccard similarity of word 2-gram shingles (Latin text) or
  character 4-gram shingles (Hindi/Punjabi, where word spacing is less reliable).

Limits: duplicates are only detected within the same script; a Hindi post and its
English translation are NOT treated as duplicates.
"""
from __future__ import annotations

import re

from .textutils import normalize_for_duplicates, text_hash


def _shingles(norm: str) -> set[str]:
    words = norm.split()
    if len(words) >= 4 and all(w.isascii() for w in words):
        return {" ".join(words[i:i + 2]) for i in range(len(words) - 1)}
    compact = norm.replace(" ", "")
    if len(compact) < 5:
        return {compact} if compact else set()
    return {compact[i:i + 4] for i in range(len(compact) - 3)}


def jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def similarity(norm_a: str, norm_b: str) -> float:
    if norm_a == norm_b:
        return 1.0
    return jaccard(_shingles(norm_a), _shingles(norm_b))


def _numbers(norm: str) -> frozenset[str]:
    return frozenset(re.findall(r"\d+", norm))


def find_duplicate(norm: str, candidates: list[tuple], threshold: float,
                   places: frozenset[str] = frozenset()) -> tuple[int, float] | None:
    """candidates: (post_id, normalised_text, places).  Returns (post_id, similarity) of the best match >= threshold.

    Two guards stop *different incidents with similar wording* being merged:
    posts that name different places, or quote different numbers, are never duplicates.
    """
    if not norm:
        return None
    mine, my_nums = _shingles(norm), _numbers(norm)
    best: tuple[int, float] | None = None
    for pid, other, other_places in candidates:
        if places and other_places and places != other_places:
            continue
        if other == norm:
            return pid, 1.0
        other_nums = _numbers(other)
        if my_nums and other_nums and my_nums != other_nums:
            continue
        s = jaccard(mine, _shingles(other))
        if s >= threshold and (best is None or s > best[1]):
            best = (pid, s)
    return best


__all__ = ["normalize_for_duplicates", "text_hash", "similarity", "find_duplicate"]
