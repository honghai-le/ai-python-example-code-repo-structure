from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class DataConfig:
    path: Path
    text_column: str = "text"
    label_column: str = "label"
    test_size: float = 0.25


@dataclass(frozen=True)
class ModelConfig:
    max_features: int = 5000
    ngram_range: tuple[int, int] = (1, 2)
    C: float = 1.0  # inverse regularisation strength, same name as in scikit-learn
    max_iter: int = 1000


@dataclass(frozen=True)
class OutputConfig:
    dir: Path = PROJECT_ROOT / "artifacts"


@dataclass(frozen=True)
class TrainConfig:
    experiment_name: str
    data: DataConfig
    seed: int = 42
    model: ModelConfig = field(default_factory=ModelConfig)
    output: OutputConfig = field(default_factory=OutputConfig)

    @classmethod
    def from_dict(cls, raw: dict[str, Any], base_dir: Path = PROJECT_ROOT) -> TrainConfig:
        data = dict(raw["data"])
        data["path"] = _resolve(data["path"], base_dir)

        model = dict(raw.get("model", {}))
        if "ngram_range" in model:
            low, high = model["ngram_range"]
            model["ngram_range"] = (int(low), int(high))

        output = dict(raw.get("output", {}))
        if "dir" in output:
            output["dir"] = _resolve(output["dir"], base_dir)

        return cls(
            experiment_name=raw["experiment_name"],
            seed=int(raw.get("seed", 42)),
            data=DataConfig(**data),
            model=ModelConfig(**model),
            output=OutputConfig(**output),
        )

    def to_dict(self) -> dict[str, Any]:
        """Plain-YAML form, saved next to every trained model for reproducibility."""
        return {
            "experiment_name": self.experiment_name,
            "seed": self.seed,
            "data": {
                "path": str(self.data.path),
                "text_column": self.data.text_column,
                "label_column": self.data.label_column,
                "test_size": self.data.test_size,
            },
            "model": {
                "max_features": self.model.max_features,
                "ngram_range": list(self.model.ngram_range),
                "C": self.model.C,
                "max_iter": self.model.max_iter,
            },
            "output": {"dir": str(self.output.dir)},
        }


def load_config(path: str | Path) -> TrainConfig:
    with Path(path).open(encoding="utf-8") as file:
        raw = yaml.safe_load(file)
    if not isinstance(raw, dict):
        raise ValueError(f"Config file {path} must contain a YAML mapping.")
    return TrainConfig.from_dict(raw)


def save_config(config: TrainConfig, path: Path) -> None:
    with path.open("w", encoding="utf-8") as file:
        yaml.safe_dump(config.to_dict(), file, sort_keys=False)


def _resolve(value: str | Path, base_dir: Path) -> Path:
    path = Path(value)
    return path if path.is_absolute() else (base_dir / path).resolve()
