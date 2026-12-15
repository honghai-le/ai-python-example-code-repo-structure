from __future__ import annotations

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from src.configs import ModelConfig


def build_model(config: ModelConfig, seed: int) -> Pipeline:
    """TF-IDF features followed by a logistic-regression classifier.

    Swap this function for another architecture (an SVM, a fine-tuned transformer, ...)
    without touching the data, training or evaluation code.
    """
    return Pipeline(
        steps=[
            (
                "tfidf",
                TfidfVectorizer(
                    lowercase=True,
                    max_features=config.max_features,
                    ngram_range=config.ngram_range,
                    sublinear_tf=True,
                ),
            ),
            (
                "classifier",
                LogisticRegression(C=config.C, max_iter=config.max_iter, random_state=seed),
            ),
        ]
    )
