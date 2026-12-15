from __future__ import annotations

from collections.abc import AsyncIterator, Generator

import pytest
from fastapi.testclient import TestClient

from src.applications.dtos import GenerateChatRequest, GenerateChatResponse
from src.presenters.apis.app import create_app
from src.presenters.apis.dependencies import (
    get_generate_chat_response_use_case,
    get_generate_chat_stream_use_case,
)


class FakeGenerateChatResponseUseCase:
    def __init__(self) -> None:
        self.requests: list[GenerateChatRequest] = []

    async def execute(self, request: GenerateChatRequest) -> GenerateChatResponse:
        self.requests.append(request)
        return GenerateChatResponse(answer=f"Echo: {request.message}", model="fake-model")


class FakeGenerateChatStreamUseCase:
    async def execute(self, request: GenerateChatRequest) -> AsyncIterator[str]:
        for word in request.message.split():
            yield word


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    app = create_app()
    fake_use_case = FakeGenerateChatResponseUseCase()
    fake_stream_use_case = FakeGenerateChatStreamUseCase()
    app.dependency_overrides[get_generate_chat_response_use_case] = lambda: fake_use_case
    app.dependency_overrides[get_generate_chat_stream_use_case] = lambda: fake_stream_use_case

    with TestClient(app) as test_client:
        test_client.fake_use_case = fake_use_case  # type: ignore[attr-defined]
        yield test_client


def test_health_endpoint_returns_service_metadata(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "app_name": "Applied AI Application Example",
        "environment": "development",
    }


def test_chat_endpoint_returns_answer_and_request_id(client: TestClient) -> None:
    response = client.post(
        "/api/v1/chat",
        headers={"X-Request-ID": "req-123"},
        json={"message": "Hello"},
    )

    assert response.status_code == 200
    assert response.headers["X-Request-ID"] == "req-123"
    assert response.json() == {
        "answer": "Echo: Hello",
        "model": "fake-model",
        "request_id": "req-123",
    }
    assert client.fake_use_case.requests == [GenerateChatRequest(message="Hello")]  # type: ignore[attr-defined]


def test_chat_endpoint_returns_validation_error_for_bad_payload(client: TestClient) -> None:
    response = client.post("/api/v1/chat", json={})

    assert response.status_code == 422
    body = response.json()
    assert body["error"]["code"] == "request_validation_error"
    assert body["error"]["message"] == "Request validation failed."
    assert body["error"]["request_id"]


def test_stream_endpoint_returns_sse_events(client: TestClient) -> None:
    response = client.post(
        "/api/v1/chat/stream",
        json={"message": "Hello world"},
    )

    assert response.status_code == 200
    assert "text/event-stream" in response.headers["content-type"]
    assert "Hello" in response.text
    assert "world" in response.text
