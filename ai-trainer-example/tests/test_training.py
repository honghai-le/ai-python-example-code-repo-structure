from __future__ import annotations

import json

from src.configs import TrainConfig, load_config
from src.training import CONFIG_FILE, METRICS_FILE, MODEL_FILE, latest_run_dir, train


def test_train_saves_model_metrics_and_config(config: TrainConfig) -> None:
    result = train(config)

    assert (result.run_dir / MODEL_FILE).is_file()
    assert json.loads((result.run_dir / METRICS_FILE).read_text(encoding="utf-8")) == result.metrics
    assert load_config(result.run_dir / CONFIG_FILE) == config


def test_train_learns_the_sample_task(config: TrainConfig) -> None:
    metrics = train(config).metrics

    assert metrics["support"] == 20
    assert metrics["labels"] == ["account", "billing", "shipping", "technical"]
    assert metrics["accuracy"] >= 0.7


def test_each_run_gets_its_own_folder(config: TrainConfig) -> None:
    first = train(config).run_dir
    second = train(config).run_dir

    assert first != second
    assert latest_run_dir(config.output.dir, config.experiment_name) == second
