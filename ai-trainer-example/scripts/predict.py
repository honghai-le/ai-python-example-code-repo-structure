"""Label new text with a trained run.

Run from the project root:
    python -m scripts.predict "I was charged twice this month" "Where is my parcel?"
"""

from __future__ import annotations

import argparse
from pathlib import Path

from src.configs import load_config
from src.inference import Predictor
from src.training import latest_run_dir


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("texts", nargs="+", help="One or more texts to classify.")
    parser.add_argument("--config", default="configs/intent_classifier.yaml", help="Used to find the latest run.")
    parser.add_argument("--run-dir", type=Path, help="Run folder to load. Defaults to the latest run.")
    args = parser.parse_args()

    if args.run_dir is None:
        config = load_config(args.config)
        args.run_dir = latest_run_dir(config.output.dir, config.experiment_name)

    for prediction in Predictor.from_run_dir(args.run_dir).predict(args.texts):
        print(f"{prediction.label:<10} {prediction.confidence:.2f}  {prediction.text}")


if __name__ == "__main__":
    main()
