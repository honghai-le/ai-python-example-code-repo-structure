# AI Trainer Example

An example of how to structure a **model training** project: data in, a trained and evaluated
model out, reproducible from one config file.

The task is small on purpose so the project runs on a laptop in seconds. It trains a
support-ticket **intent classifier** (`billing`, `technical`, `account`, `shipping`) with
scikit-learn (TF-IDF + logistic regression). The structure stays the same when you swap in a
bigger dataset or a deep-learning model.

To build a product feature on top of an existing model instead, see
[`../applied-ai-application-example`](../applied-ai-application-example).

## Project structure

```
ai-trainer-example/
├── configs/
│   └── intent_classifier.yaml   # Every knob for one experiment: data, model, seed, output
├── data/
│   └── raw/                      # Input data, never edited by code (sample CSV included)
├── src/                          # Importable, tested library code
│   ├── configs/                  #   Typed config objects + YAML load/save
│   ├── data/                     #   Load the dataset, stratified train/test split
│   ├── models/                   #   build_model(): the model architecture
│   ├── training/                 #   train(): fit, evaluate, save a run; run-folder layout
│   ├── evaluation/               #   Metrics (accuracy, macro F1, per label, confusion matrix)
│   └── inference/                #   Predictor: load a saved run and label new text
├── scripts/                      # Thin command-line entrypoints over src/
│   ├── train.py
│   ├── evaluate.py
│   └── predict.py
├── notebooks/                    # Exploration only; nothing imports from here
├── artifacts/                    # Training outputs (git-ignored)
│   └── <experiment>/<run-id>/
│       ├── model.joblib
│       ├── metrics.json
│       └── config.yaml           #   Snapshot of the config used for this run
├── tests/
├── pyproject.toml                # ruff + mypy configuration
├── pytest.ini
├── requirements.txt
└── requirements-dev.txt
```

### Rules the layout follows

- **Config, not code, describes an experiment.** To try a new idea, copy the YAML file and change
  values. The training code stays the same.
- **Every run is saved with its config.** `artifacts/<experiment>/<run-id>/config.yaml` records
  exactly what produced `model.joblib` and `metrics.json`, and runs never overwrite each other.
- **Seeds and a stratified split make runs reproducible.** `scripts.evaluate` reloads a run's
  config and gets the same test split and the same metrics.
- **`src/` is a library, `scripts/` are thin.** Scripts parse arguments and call `src/`, so the
  same code is used from tests, notebooks, or a serving app (`src/inference/Predictor`).
- **Each stage is swappable.** Replace `build_model()` with another architecture, or
  `load_dataset()` with another source, without touching the rest.
- **Raw data is read-only, and generated files stay out of git.** `artifacts/` is ignored. Track
  large datasets and models with a tool such as DVC or a model registry, not git.

## Quick start

Requires Python 3.11+. Run every command from this folder.

```bash
cd ai-trainer-example
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
```

Train, then evaluate and try the model:

```bash
python -m scripts.train --config configs/intent_classifier.yaml
python -m scripts.evaluate         # latest run; or --run-dir artifacts/intent-classifier/<run-id>
python -m scripts.predict "I was charged twice this month" "Where is my parcel?"
```

Example output:

```
billing    0.51  I was charged twice this month
shipping   0.82  Where is my parcel?
```

## Using your own data

1. Put a CSV with a text column and a label column in `data/raw/`.
2. Copy `configs/intent_classifier.yaml`, then set `experiment_name`, `data.path`, and the column names.
3. Run `python -m scripts.train --config configs/<your-config>.yaml`.

## Testing, linting and type checking

```bash
pytest
ruff check .
ruff format --check .
mypy src scripts tests
```

The tests train on the bundled sample data and write to a temporary folder.
