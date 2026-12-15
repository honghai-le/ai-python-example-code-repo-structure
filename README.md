# AI Python Example Code: Repo Structure

Example repository layouts for Python AI projects. Every example runs, has tests, and passes
linting and strict type checks. Copy the one that matches your project and adapt it.

| Example | Use it when you are... | Stack |
|---------|------------------------|-------|
| [`applied-ai-application-example/`](applied-ai-application-example) | **building a product on top of an existing model** (an LLM API, a hosted model): a service, a UI, and how to deploy them | FastAPI, OpenAI SDK, Server-Sent Events, static frontend, Docker, nginx |
| [`ai-trainer-example/`](ai-trainer-example) | **training or fine-tuning your own model**: data, experiments, evaluation, saved artifacts | scikit-learn, YAML configs, joblib |

The two often meet: the trainer produces a model, and an applied AI application serves it behind
an API.

## At a glance

```
.
├── applied-ai-application-example/   # Applied AI application: use a model in a product
│   ├── src/                          #   Backend service, Clean Architecture layers
│   ├── tests/
│   ├── frontend/                     #   UI, kept outside src/
│   ├── deployment/                   #   Dockerfiles, nginx, Compose, CI, kept outside src/
│   └── server.py
│
└── ai-trainer-example/               # Model training: produce a model
    ├── configs/                      #   One YAML file per experiment
    ├── data/raw/                     #   Input data, read-only
    ├── src/                          #   data, models, training, evaluation, inference
    ├── scripts/                      #   train / evaluate / predict entrypoints
    ├── notebooks/                    #   Exploration only
    ├── artifacts/                    #   Saved runs (git-ignored)
    └── tests/
```

Each example is self-contained, with its own `requirements.txt`, `pyproject.toml` and README. Open
the folder you need and follow its quick start.

## Principles shared by both examples

- **`src/` holds only importable Python code.** UI, deployment files, data and generated
  artifacts live beside it, not inside it.
- **Configuration comes from outside the code**: environment variables for the application, YAML
  experiment configs for the trainer.
- **Thin entrypoints, testable core.** `server.py` and `scripts/*.py` only wire things together.
  The logic lives in `src/` and is covered by tests.
- **Dependencies are pinned** in `requirements.txt`, with dev tools in `requirements-dev.txt`.
- **The same quality gate everywhere**: `ruff`, `mypy --strict` and `pytest`, run in
  [GitHub Actions](.github/workflows/ci.yml) for both examples.

## License

[MIT](LICENSE). Use, copy and adapt freely.
