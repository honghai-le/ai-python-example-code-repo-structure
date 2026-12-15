from __future__ import annotations

from pathlib import Path

import pytest

from src.configs import PROJECT_ROOT, DataConfig, OutputConfig, TrainConfig

SAMPLE_DATA = PROJECT_ROOT / "data" / "raw" / "support_tickets.csv"


@pytest.fixture
def sample_data() -> Path:
    return SAMPLE_DATA


@pytest.fixture
def config(tmp_path: Path) -> TrainConfig:
    """The real sample dataset, with outputs written to a temporary folder."""
    return TrainConfig(
        experiment_name="test-experiment",
        seed=7,
        data=DataConfig(path=SAMPLE_DATA),
        output=OutputConfig(dir=tmp_path / "artifacts"),
    )
