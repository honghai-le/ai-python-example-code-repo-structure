"""Re-evaluate a trained run on its held-out test split.

The run's own config.yaml is reloaded, so the split is exactly the one used in training.

Run from the project root:
    python -m scripts.evaluate                       # latest run of the default experiment
    python -m scripts.evaluate --run-dir artifacts/intent-classifier/20260101-120000
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from src.configs import load_config
from src.data import load_dataset, split_dataset
from src.evaluation import compute_metrics
from src.inference import Predictor
from src.training import CONFIG_FILE, latest_run_dir


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", default="configs/intent_classifier.yaml", help="Used to find the latest run.")
    parser.add_argument("--run-dir", type=Path, help="Run folder to evaluate. Defaults to the latest run.")
    args = parser.parse_args()

    if args.run_dir is None:
        config = load_config(args.config)
        args.run_dir = latest_run_dir(config.output.dir, config.experiment_name)

    run_config = load_config(args.run_dir / CONFIG_FILE)
    dataset = load_dataset(run_config.data.path, run_config.data.text_column, run_config.data.label_column)
    _, test_set = split_dataset(dataset, run_config.data.test_size, run_config.seed)

    predictions = Predictor.from_run_dir(args.run_dir).predict(test_set.texts)
    metrics = compute_metrics(test_set.labels, [p.label for p in predictions])
    print(json.dumps({"run_dir": str(args.run_dir), **metrics}, indent=2))


if __name__ == "__main__":
    main()
