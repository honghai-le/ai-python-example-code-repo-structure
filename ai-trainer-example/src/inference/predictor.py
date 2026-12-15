from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import joblib

from src.training.artifacts import MODEL_FILE


@dataclass(frozen=True)
class Prediction:
    text: str
    label: str
    confidence: float


class Predictor:
    """Loads a trained run and labels new text. This is the piece a serving app would import."""

    def __init__(self, model: Any) -> None:
        self._model = model

    @classmethod
    def from_run_dir(cls, run_dir: Path) -> Predictor:
        return cls(joblib.load(run_dir / MODEL_FILE))

    @property
    def labels(self) -> list[str]:
        return [str(label) for label in self._model.classes_]

    def predict(self, texts: Sequence[str]) -> list[Prediction]:
        probabilities = self._model.predict_proba(list(texts))
        labels = self.labels
        results: list[Prediction] = []
        for text, row in zip(texts, probabilities, strict=True):
            best = int(row.argmax())
            results.append(Prediction(text=text, label=labels[best], confidence=float(row[best])))
        return results
