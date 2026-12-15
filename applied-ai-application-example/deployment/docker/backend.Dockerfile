# Backend image: the FastAPI service in src/.
# Build context is the project root (applied-ai-application-example/):
#   docker build -f deployment/docker/backend.Dockerfile -t applied-ai-backend .
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN addgroup --system --gid 1001 app && \
    adduser --system --uid 1001 --ingroup app --home /home/app app

WORKDIR /app

COPY requirements.txt ./requirements.txt
RUN pip install --no-cache-dir --timeout=200 -r requirements.txt

# Copy only what the service needs at runtime: no tests, frontend or deployment files.
COPY --chown=app:app server.py ./server.py
COPY --chown=app:app src ./src

USER app
EXPOSE 8000

CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8000"]
