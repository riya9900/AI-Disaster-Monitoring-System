"""Regression floors: fail if a future change makes the NLP clearly worse on the labelled set."""
from app.nlp.evaluation import run_evaluation

m = run_evaluation()


def test_dataset_covers_all_languages():
    assert set(m["dataset"]["languages"]) == {"en", "hi", "pa"} and m["dataset"]["posts"] >= 60


def test_quality_floors():
    assert m["language_detection"]["accuracy"] >= 0.95
    assert m["relevance"]["f1"] >= 0.9
    assert m["category"]["accuracy"] >= 0.8
    assert m["disaster_type"]["accuracy"] >= 0.85
    assert m["urgency"]["within_one_level"] >= 0.85
    assert m["location"]["f1"] >= 0.85 and m["needs"]["f1"] >= 0.85
    assert m["duplicates"]["precision"] == 1.0


def test_each_language_is_usable():
    for lang, v in m["per_language"].items():
        assert v["relevance_accuracy"] >= 0.9, lang
        assert v["category_accuracy"] >= 0.7, lang
