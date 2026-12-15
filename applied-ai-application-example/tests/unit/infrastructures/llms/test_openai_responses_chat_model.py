from __future__ import annotations

from types import SimpleNamespace

import pytest

from src.applications.errors import ModelProviderError, ProviderConfigurationError
from src.applications.ports import ChatModelRequest
from src.infrastructures.llms import openai_responses_chat_model as module


class FakeResponsesAPI:
    def __init__(self, *, response: object | None = None, error: Exception | None = None) -> None:
        self._response = response
        self._error = error
        self.calls: list[dict[str, object]] = []

    async def create(self, **kwargs: object) -> object:
        self.calls.append(kwargs)
        if self._error is not None:
            raise self._error
        return self._response


class FakeOpenAIClient:
    def __init__(self, responses_api: FakeResponsesAPI) -> None:
        self.responses = responses_api


async def test_generate_maps_request_to_openai_responses_api() -> None:
    responses_api = FakeResponsesAPI(response=SimpleNamespace(output_text="Hello from OpenAI", model="gpt-5-mini"))
    client = FakeOpenAIClient(responses_api)
    adapter = module.OpenAIResponsesChatModel(
        api_key="test-key",
        model="gpt-5-mini",
        timeout_seconds=30.0,
        client=client,
    )

    response = await adapter.generate(
        ChatModelRequest(
            developer_prompt="You are concise.",
            user_message="Say hello.",
        )
    )

    assert response.answer == "Hello from OpenAI"
    assert response.model == "gpt-5-mini"
    assert responses_api.calls == [
        {
            "model": "gpt-5-mini",
            "instructions": "You are concise.",
            "input": "Say hello.",
        }
    ]


async def test_generate_wraps_api_errors(monkeypatch: pytest.MonkeyPatch) -> None:
    class FakeAPIError(Exception):
        pass

    monkeypatch.setattr(module.openai, "APIError", FakeAPIError)
    responses_api = FakeResponsesAPI(error=FakeAPIError("boom"))
    client = FakeOpenAIClient(responses_api)
    adapter = module.OpenAIResponsesChatModel(
        api_key="test-key",
        model="gpt-5-mini",
        timeout_seconds=30.0,
        client=client,
    )

    with pytest.raises(ModelProviderError, match="OpenAI request failed."):
        await adapter.generate(
            ChatModelRequest(
                developer_prompt="You are concise.",
                user_message="Say hello.",
            )
        )


async def test_generate_requires_text_output() -> None:
    responses_api = FakeResponsesAPI(response=SimpleNamespace(output_text="", model="gpt-5-mini"))
    client = FakeOpenAIClient(responses_api)
    adapter = module.OpenAIResponsesChatModel(
        api_key="test-key",
        model="gpt-5-mini",
        timeout_seconds=30.0,
        client=client,
    )

    with pytest.raises(ModelProviderError, match="OpenAI response did not include text output."):
        await adapter.generate(
            ChatModelRequest(
                developer_prompt="You are concise.",
                user_message="Say hello.",
            )
        )


def test_constructor_requires_api_key_when_client_is_not_injected() -> None:
    with pytest.raises(ProviderConfigurationError, match="OPENAI_API_KEY is not configured."):
        module.OpenAIResponsesChatModel(
            api_key=None,
            model="gpt-5-mini",
            timeout_seconds=30.0,
        )
