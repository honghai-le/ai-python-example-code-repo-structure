"""Where a training run writes its outputs.

Each run gets its own folder so runs never overwrite each other:

    artifacts/<experiment_name>/<YYYYmmdd-HHMMSS>/
        model.joblib    the fitted pipeline
        metrics.json    evaluation on the held-out test split
        config.yaml     the exact config used, to reproduce the run
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

MODEL_FILE = "model.joblib"
METRICS_FILE = "metrics.json"
CONFIG_FILE = "config.yaml"


def create_run_dir(output_dir: Path, experiment_name: str) -> Path:
    experiment_dir = output_dir / experiment_name
    run_id = datetime.now().strftime("%Y%m%d-%H%M%S")
    run_dir = experiment_dir / run_id
    suffix = 1
    while run_dir.exists():  # two runs in the same second
        run_dir = experiment_dir / f"{run_id}-{suffix}"
        suffix += 1
    run_dir.mkdir(parents=True)
    return run_dir


def latest_run_dir(output_dir: Path, experiment_name: str) -> Path:
    experiment_dir = output_dir / experiment_name
    runs = sorted(p for p in experiment_dir.glob("*") if (p / MODEL_FILE).is_file()) if experiment_dir.is_dir() else []
    if not runs:
        raise FileNotFoundError(f"No trained run found in {experiment_dir}. Run `python -m scripts.train` first.")
    return runs[-1]
