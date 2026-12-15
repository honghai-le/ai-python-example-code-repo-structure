from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

from sklearn.model_selection import train_test_split


@dataclass(frozen=True)
class Dataset:
    texts: list[str]
    labels: list[str]

    def __len__(self) -> int:
        return len(self.texts)


def load_dataset(path: Path, text_column: str = "text", label_column: str = "label") -> Dataset:
    """Read a CSV with one text column and one label column; blank rows are skipped."""
    with path.open(encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        missing = {text_column, label_column} - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"{path} is missing column(s): {', '.join(sorted(missing))}")

        texts: list[str] = []
        labels: list[str] = []
        for row in reader:
            text = (row[text_column] or "").strip()
            label = (row[label_column] or "").strip()
            if text and label:
                texts.append(text)
                labels.append(label)

    if not texts:
        raise ValueError(f"{path} contains no labelled rows.")
    return Dataset(texts=texts, labels=labels)


def split_dataset(dataset: Dataset, test_size: float, seed: int) -> tuple[Dataset, Dataset]:
    """Stratified train/test split, so every label appears in both parts in the same proportion."""
    train_texts, test_texts, train_labels, test_labels = train_test_split(
        dataset.texts,
        dataset.labels,
        test_size=test_size,
        random_state=seed,
        stratify=dataset.labels,
    )
    return Dataset(list(train_texts), list(train_labels)), Dataset(list(test_texts), list(test_labels))
