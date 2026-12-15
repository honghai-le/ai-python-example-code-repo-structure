# Applied AI Application Example

An example of how to structure an **applied AI application**: a product feature built on top of an
existing model (here, an LLM behind the OpenAI API). The project does not train a model. It wraps
one behind a clean, testable service, puts a user interface in front of it, and ships both with
Docker.

It contains three parts:

| Part | Folder | What it is |
|------|--------|------------|
| Backend | `src/` | Async FastAPI service, organised with Clean Architecture (ports and adapters) |
| Frontend | `frontend/` | A dependency-free chat page (HTML, CSS, JS) that calls the backend |
| Deployment | `deployment/` | Dockerfiles, nginx config, Docker Compose, and an example CI pipeline |

To train or fine-tune a model, see [`../ai-trainer-example`](../ai-trainer-example) instead.

## Project structure

```
applied-ai-application-example/
├── src/                          # Backend (Python package)
│   ├── domains/                  #   Business rules and prompt defaults; no external dependencies
│   ├── applications/             #   DTOs, ports (interfaces), use cases, errors; no framework imports
│   ├── infrastructures/          #   Adapters for external systems (OpenAI SDK, databases, ...)
│   ├── presenters/               #   Delivery layer: FastAPI routes, request/response models, middleware
│   └── configs/                  #   Settings loaded from environment variables
├── tests/
│   ├── unit/                     # Use cases and adapters, with fakes instead of real providers
│   └── api/                      # HTTP-level tests through FastAPI's TestClient
├── frontend/                     # Static chat UI, no build step
│   ├── index.html
│   ├── app.js                    #   Calls /api/v1/chat and /api/v1/chat/stream (SSE)
│   ├── config.js                 #   API base URL (replaced inside the Docker image)
│   └── styles.css
├── deployment/
│   ├── docker/
│   │   ├── backend.Dockerfile    # Image for src/ + server.py
│   │   ├── frontend.Dockerfile   # nginx image serving frontend/
│   │   └── nginx.conf            # Serves the UI and proxies /api to the backend
│   ├── docker-compose.yml        # Runs backend + frontend together
│   └── ci/
│       └── gitlab-ci.example.yml # Example per-environment deploy pipeline
├── server.py                     # ASGI entrypoint: `uvicorn server:app`
├── .env.example                  # Every setting the backend reads
├── pyproject.toml                # ruff + mypy configuration
├── pytest.ini
├── requirements.txt              # Runtime dependencies
└── requirements-dev.txt          # Test, lint and type-check tools
```

`src/` holds only the Python service. The UI and the deployment files sit beside it, not inside
it, so each part can change, be reviewed and be deployed on its own.

### Backend layers

```
presenters  -->  applications  -->  domains
                      ^
infrastructures ------┘
```

Dependencies point inwards. The application core (`domains/`, `applications/`) imports neither
FastAPI nor the OpenAI SDK, so you can swap the model provider or the web framework without
touching business logic.

| Pattern | Implementation |
|---------|----------------|
| Port (interface) | `ChatModelPort` / `ChatModelStreamPort`, as Python `Protocol`s |
| Adapter | `OpenAIResponsesChatModel` implements both ports |
| Use case | `GenerateChatResponseUseCase` / `GenerateChatStreamUseCase` |
| Dependency injection | FastAPI `lifespan` creates singletons on `app.state`; `Depends()` injects them into routes |
| Error boundary | `ApplicationError` hierarchy mapped to HTTP status codes in exception handlers |

### Features

- Async from the routes down to the adapters
- Streaming responses over Server-Sent Events (`POST /api/v1/chat/stream`)
- Multi-turn conversations through an optional `messages` history
- `X-Request-ID` propagated through every response and error payload
- CORS configured from the environment
- ruff, strict mypy and pytest set up

## Quick start (local)

Requires Python 3.11+.

```bash
cd applied-ai-application-example
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt

cp .env.example .env               # then set OPENAI_API_KEY in .env
```

Run the backend:

```bash
uvicorn server:app --reload        # http://127.0.0.1:8000/docs
```

Serve the frontend from a second terminal:

```bash
python -m http.server 5173 --directory frontend   # open http://127.0.0.1:5173
```

`frontend/config.js` points the UI at `http://127.0.0.1:8000/api/v1`. CORS allows all origins by
default (`CORS_ALLOWED_ORIGINS`).

## Quick start (Docker)

```bash
cd applied-ai-application-example
cp .env.example .env               # set OPENAI_API_KEY
docker compose -f deployment/docker-compose.yml up --build
```

- Frontend: http://127.0.0.1:8080 (nginx, proxies `/api` to the backend)
- Backend: http://127.0.0.1:8000/docs

## API

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Service name and environment |
| POST | `/api/v1/chat` | Full answer as JSON |
| POST | `/api/v1/chat/stream` | Answer streamed as Server-Sent Events |

```bash
curl http://127.0.0.1:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Now explain it to a five-year-old.",
    "messages": [
      {"role": "user", "content": "Explain hexagonal architecture in one sentence."},
      {"role": "assistant", "content": "It keeps core logic independent from external systems via ports and adapters."}
    ]
  }'
```

```bash
curl -N http://127.0.0.1:8000/api/v1/chat/stream \
  -H "Content-Type: application/json" \
  -d '{"message": "Write a haiku about clean code."}'
```

## Configuration

All settings come from environment variables; see `.env.example`.

| Variable | Default | Description |
|----------|---------|-------------|
| `APP_NAME` | Applied AI Application Example | Human-readable app name |
| `ENVIRONMENT` | development | development / qa / staging / production |
| `ROOT_PATH` | (empty) | ASGI root path behind a reverse proxy |
| `API_PREFIX` | /api/v1 | Prefix for versioned API routes |
| `LOG_LEVEL` | INFO | Python log level |
| `CORS_ALLOWED_ORIGINS` | ["*"] | JSON list of allowed origins |
| `OPENAI_API_KEY` | (none) | Required for the chat endpoints |
| `OPENAI_MODEL` | gpt-5-mini | OpenAI model used by the adapter |
| `OPENAI_TIMEOUT_SECONDS` | 30.0 | Request timeout |

## Testing, linting and type checking

```bash
pytest
ruff check src tests
ruff format --check src tests
mypy src
```

The tests use fakes, so they need no API key and make no network calls.

## Extending the example

**Add another LLM provider**

1. Write an adapter in `src/infrastructures/llms/` that satisfies `ChatModelPort` (and `ChatModelStreamPort` for streaming).
2. Add its settings (for example `ANTHROPIC_API_KEY`) to `src/configs/settings.py` and `.env.example`.
3. Wire it in the `lifespan` in `src/presenters/apis/app.py` by setting `app.state.chat_model`.

**Add a new capability** (for example document summarisation or RAG)

1. Define DTOs in `src/applications/dtos/`.
2. Define a port in `src/applications/ports/` for each external system it needs.
3. Write the use case in `src/applications/use_cases/`.
4. Implement the adapters in `src/infrastructures/`.
5. Add a route in `src/presenters/apis/routes/` and wire its dependency.
6. Call the new endpoint from `frontend/app.js` if it needs a UI.
