from __future__ import annotations

import json
import logging
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import joblib
import numpy as np

from src.configs import TrainConfig, save_config
from src.data import load_dataset, split_dataset
from src.evaluation import compute_metrics
from src.models import build_model
from src.training.artifacts import CONFIG_FILE, METRICS_FILE, MODEL_FILE, create_run_dir

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class TrainingResult:
    run_dir: Path
    metrics: dict[str, Any]


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)


def train(config: TrainConfig) -> TrainingResult:
    """Load data, fit the model, evaluate it on the test split and save the run."""
    set_seed(config.seed)

    dataset = load_dataset(config.data.path, config.data.text_column, config.data.label_column)
    train_set, test_set = split_dataset(dataset, config.data.test_size, config.seed)
    logger.info("Loaded %d examples: %d train / %d test", len(dataset), len(train_set), len(test_set))

    model = build_model(config.model, config.seed)
    model.fit(train_set.texts, train_set.labels)

    predictions = [str(label) for label in model.predict(test_set.texts)]
    metrics = compute_metrics(test_set.labels, predictions)
    logger.info("Test accuracy=%.3f macro_f1=%.3f", metrics["accuracy"], metrics["macro_f1"])

    run_dir = create_run_dir(config.output.dir, config.experiment_name)
    joblib.dump(model, run_dir / MODEL_FILE)
    (run_dir / METRICS_FILE).write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    save_config(config, run_dir / CONFIG_FILE)
    logger.info("Saved run to %s", run_dir)

    return TrainingResult(run_dir=run_dir, metrics=metrics)
