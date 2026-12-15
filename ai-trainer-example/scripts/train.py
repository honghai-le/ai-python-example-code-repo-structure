"""Train a model from a YAML config.

Run from the project root:
    python -m scripts.train --config configs/intent_classifier.yaml
"""

from __future__ import annotations

import argparse
import json
import logging

from src.configs import load_config
from src.training import train


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", default="configs/intent_classifier.yaml", help="Path to a training config.")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    result = train(load_config(args.config))

    summary = {key: result.metrics[key] for key in ("accuracy", "macro_f1", "support")}
    print(json.dumps({"run_dir": str(result.run_dir), **summary}, indent=2))


if __name__ == "__main__":
    main()
