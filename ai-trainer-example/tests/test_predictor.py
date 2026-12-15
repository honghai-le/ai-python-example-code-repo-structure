from __future__ import annotations

from src.configs import TrainConfig
from src.inference import Predictor
from src.training import train


def test_predictor_labels_new_text(config: TrainConfig) -> None:
    predictor = Predictor.from_run_dir(train(config).run_dir)

    predictions = predictor.predict(
        [
            "I was charged twice on my card",
            "Where is my parcel, it has not arrived",
            "I forgot my password",
            "The app crashes with an error",
        ]
    )

    assert [p.label for p in predictions] == ["billing", "shipping", "account", "technical"]
    assert all(0.0 < p.confidence <= 1.0 for p in predictions)
    assert sorted(predictor.labels) == ["account", "billing", "shipping", "technical"]
