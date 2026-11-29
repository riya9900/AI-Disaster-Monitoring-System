"""Evaluation of the NLP pipeline against the hand-labelled set in data/eval_set.json.

All numbers are computed at run time; nothing is hard-coded.  Metrics:

* language detection   - accuracy
* relevance filtering  - accuracy, precision, recall, F1 (positive = relevant)
* category             - accuracy, macro-F1, confusion matrix (relevant posts only)
* disaster type        - accuracy (relevant posts)
* urgency              - accuracy and "within one level" accuracy (relevant posts)
* location extraction  - micro precision / recall / F1 on place names, plus primary-location accuracy
* need extraction      - micro precision / recall / F1 on resource types
* affected count       - accuracy on the explicitly stated number
* casualty mention     - accuracy
* duplicate detection  - precision / recall / F1 on labelled pairs
* latency              - mean / median / p95 per post in milliseconds

Caveat (also shown in the UI): the lexicons were refined while looking at this set,
so it behaves like a development set.  Treat the scores as optimistic.
"""
from __future__ import annotations

import json
import statistics
from pathlib import Path

from .duplicates import find_duplicate
from .pipeline import analyze
from .textutils import normalize_for_duplicates

EVAL_PATH = Path(__file__).resolve().parent.parent / "data" / "eval_set.json"
CATS = ["rescue_request", "resource_offer", "general_update"]
URG = ["low", "medium", "high", "critical"]


def _prf(tp: int, fp: int, fn: int) -> dict:
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return {"precision": round(p, 4), "recall": round(r, 4), "f1": round(f, 4), "tp": tp, "fp": fp, "fn": fn}


def _acc(ok: int, n: int) -> float:
    return round(ok / n, 4) if n else 0.0


def load_eval_set() -> dict:
    return json.loads(EVAL_PATH.read_text(encoding="utf-8"))


def run_evaluation(duplicate_threshold: float = 0.55) -> dict:
    data = load_eval_set()
    posts = data["posts"]
    lat: list[float] = []
    lang_ok = 0
    rel_tp = rel_fp = rel_fn = rel_tn = 0
    cat_ok = type_ok = urg_ok = urg_near = n_rel_gold = n_both = 0
    conf = {g: {p: 0 for p in CATS} for g in CATS}
    loc_tp = loc_fp = loc_fn = 0
    primary_ok = primary_n = 0
    need_tp = need_fp = need_fn = 0
    aff_ok = aff_n = 0
    cas_ok = cas_n = 0
    errors: list[dict] = []
    per_lang: dict[str, dict] = {}

    for row in posts:
        a = analyze(row["text"])
        lat.append(a.latency_ms)
        lang = row["lang"]
        pl = per_lang.setdefault(lang, {"n": 0, "category_ok": 0, "category_n": 0, "relevance_ok": 0})
        pl["n"] += 1
        lang_ok += a.language == lang

        gold_rel, pred_rel = row["relevant"], a.is_relevant
        pl["relevance_ok"] += gold_rel == pred_rel
        if gold_rel and pred_rel:
            rel_tp += 1
        elif not gold_rel and pred_rel:
            rel_fp += 1
            errors.append({"id": row["id"], "kind": "relevance", "gold": "irrelevant", "pred": a.category, "text": row["text"]})
        elif gold_rel and not pred_rel:
            rel_fn += 1
            errors.append({"id": row["id"], "kind": "relevance", "gold": row["category"], "pred": "irrelevant", "text": row["text"]})
        else:
            rel_tn += 1

        if not gold_rel:
            continue
        n_rel_gold += 1
        if not pred_rel:
            # a missed relevant post counts as an error in every downstream metric
            loc_fn += len(row["locations"])
            need_fn += len(row["needs"])
            pl["category_n"] += 1
            if row["affected"] is not None:
                aff_n += 1
            cas_n += 1
            cas_ok += (not row["casualty"])
            continue
        n_both += 1
        pl["category_n"] += 1
        if a.category == row["category"]:
            cat_ok += 1
            pl["category_ok"] += 1
        else:
            errors.append({"id": row["id"], "kind": "category", "gold": row["category"], "pred": a.category, "text": row["text"]})
        conf[row["category"]][a.category if a.category in CATS else "general_update"] += 1
        if a.disaster_type == row["disaster_type"]:
            type_ok += 1
        else:
            errors.append({"id": row["id"], "kind": "disaster_type", "gold": row["disaster_type"], "pred": a.disaster_type, "text": row["text"]})
        if a.urgency == row["urgency"]:
            urg_ok += 1
        else:
            errors.append({"id": row["id"], "kind": "urgency", "gold": row["urgency"], "pred": a.urgency, "text": row["text"]})
        urg_near += abs(URG.index(a.urgency) - URG.index(row["urgency"])) <= 1

        gl, pls = set(row["locations"]), {l["name"] for l in a.locations}
        loc_tp += len(gl & pls); loc_fp += len(pls - gl); loc_fn += len(gl - pls)
        if gl:
            primary_n += 1
            primary_ok += bool(a.primary_location and a.primary_location["name"] in gl)
        gn, pn = set(row["needs"]), {n["type"] for n in a.needs}
        need_tp += len(gn & pn); need_fp += len(pn - gn); need_fn += len(gn - pn)
        if row["affected"] is not None:
            aff_n += 1
            aff_ok += a.affected_count == row["affected"]
        cas_n += 1
        cas_ok += a.casualty_mentioned == row["casualty"]

    # macro F1 over the three categories (relevant posts that were also predicted relevant)
    f1s = []
    for c in CATS:
        tp = conf[c][c]
        fp = sum(conf[g][c] for g in CATS if g != c)
        fn = sum(conf[c][p] for p in CATS if p != c)
        f1s.append(_prf(tp, fp, fn)["f1"])

    # duplicates
    d_tp = d_fp = d_fn = d_tn = 0
    for pair in data["duplicate_pairs"]:
        na, nb = normalize_for_duplicates(pair["a"]), normalize_for_duplicates(pair["b"])
        pa = frozenset(l["name"] for l in analyze(pair["a"]).locations)
        pb = frozenset(l["name"] for l in analyze(pair["b"]).locations)
        pred = find_duplicate(nb, [(1, na, pa)], duplicate_threshold, pb) is not None
        gold = pair["is_duplicate"]
        d_tp += pred and gold; d_fp += pred and not gold; d_fn += (not pred) and gold; d_tn += (not pred) and (not gold)

    lat_sorted = sorted(lat)
    p95 = lat_sorted[min(len(lat_sorted) - 1, int(0.95 * len(lat_sorted)))]
    rel = _prf(rel_tp, rel_fp, rel_fn)
    rel["accuracy"] = _acc(rel_tp + rel_tn, len(posts))

    return {
        "dataset": {"posts": len(posts), "relevant_posts": n_rel_gold, "duplicate_pairs": len(data["duplicate_pairs"]),
                    "languages": {k: v["n"] for k, v in per_lang.items()}, "note": "hand-labelled; also used while refining lexicons (development set)"},
        "language_detection": {"accuracy": _acc(lang_ok, len(posts))},
        "relevance": rel,
        "category": {"accuracy": _acc(cat_ok, n_rel_gold), "macro_f1": round(sum(f1s) / len(f1s), 4), "confusion": conf,
                     "labels": CATS, "evaluated": n_rel_gold},
        "disaster_type": {"accuracy": _acc(type_ok, n_rel_gold)},
        "urgency": {"accuracy": _acc(urg_ok, n_rel_gold), "within_one_level": _acc(urg_near, n_rel_gold)},
        "location": {**_prf(loc_tp, loc_fp, loc_fn), "primary_accuracy": _acc(primary_ok, primary_n)},
        "needs": _prf(need_tp, need_fp, need_fn),
        "affected_count": {"accuracy": _acc(aff_ok, aff_n), "evaluated": aff_n},
        "casualty_mention": {"accuracy": _acc(cas_ok, cas_n)},
        "duplicates": {**_prf(d_tp, d_fp, d_fn), "threshold": duplicate_threshold, "tn": d_tn},
        "per_language": {k: {"n": v["n"], "category_accuracy": _acc(v["category_ok"], v["category_n"]),
                             "relevance_accuracy": _acc(v["relevance_ok"], v["n"])} for k, v in per_lang.items()},
        "latency_ms": {"mean": round(statistics.mean(lat), 2), "median": round(statistics.median(lat), 2), "p95": round(p95, 2)},
        "errors": errors[:60],
    }
