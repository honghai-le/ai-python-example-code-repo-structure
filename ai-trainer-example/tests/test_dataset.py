from __future__ import annotations

from collections import Counter
from pathlib import Path

import pytest

from src.data import load_dataset, split_dataset


def test_load_dataset_reads_every_labelled_row(sample_data: Path) -> None:
    dataset = load_dataset(sample_data)

    assert len(dataset) == 80
    assert Counter(dataset.labels) == {"billing": 20, "technical": 20, "account": 20, "shipping": 20}


def test_load_dataset_skips_blank_rows(tmp_path: Path) -> None:
    path = tmp_path / "data.csv"
    path.write_text("text,label\nhello,greeting\n,greeting\nbye,\n", encoding="utf-8")

    dataset = load_dataset(path)

    assert dataset.texts == ["hello"]
    assert dataset.labels == ["greeting"]


def test_load_dataset_rejects_missing_columns(tmp_path: Path) -> None:
    path = tmp_path / "data.csv"
    path.write_text("sentence,label\nhello,greeting\n", encoding="utf-8")

    with pytest.raises(ValueError, match="missing column"):
        load_dataset(path)


def test_split_is_stratified_and_reproducible(sample_data: Path) -> None:
    dataset = load_dataset(sample_data)

    train_a, test_a = split_dataset(dataset, test_size=0.25, seed=1)
    train_b, test_b = split_dataset(dataset, test_size=0.25, seed=1)

    assert (len(train_a), len(test_a)) == (60, 20)
    assert Counter(test_a.labels) == {"billing": 5, "technical": 5, "account": 5, "shipping": 5}
    assert test_a == test_b
    assert train_a == train_b
