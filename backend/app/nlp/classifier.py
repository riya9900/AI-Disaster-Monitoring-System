"""Machine-learning post classifier.

Model: TF-IDF over character n-grams (2-5, word-bounded) + multinomial Logistic
Regression (scikit-learn).  Character n-grams are used because they work for
Hindi and Punjabi without a tokenizer and tolerate spelling variants and
typos.  The model is trained at start-up from reproducible template data
(see training_data.py) in about a second - no model files are shipped.

Classes: rescue_request, resource_offer, general_update, irrelevant.
"""
from __future__ import annotations

import threading

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

from .textutils import fold
from .training_data import LABELS, generate

MODEL_NAME = "tfidf-char(2-5)+logreg"


class PostClassifier:
    def __init__(self) -> None:
        self._pipe = None
        self._lock = threading.Lock()
        self.train_size = 0

    def train(self) -> None:
        rows = generate()
        texts = [fold(t) for t, _, _ in rows]
        labels = [l for _, l, _ in rows]
        pipe = make_pipeline(
            TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), min_df=2, sublinear_tf=True),
            LogisticRegression(max_iter=1000, C=8.0, class_weight="balanced"),
        )
        pipe.fit(texts, labels)
        self._pipe = pipe
        self.train_size = len(rows)

    def ensure_trained(self) -> None:
        if self._pipe is None:
            with self._lock:
                if self._pipe is None:
                    self.train()

    def predict_proba(self, text: str) -> dict[str, float]:
        self.ensure_trained()
        probs = self._pipe.predict_proba([fold(text)])[0]
        classes = list(self._pipe.classes_)
        return {c: float(p) for c, p in zip(classes, probs)}


classifier = PostClassifier()
__all__ = ["classifier", "LABELS", "MODEL_NAME"]
