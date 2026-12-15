from __future__ import annotations

import pytest

from src.applications.dtos import GenerateChatRequest
from src.applications.errors import InvalidInputError, ModelProviderError
from src.applications.ports import ChatModelRequest, ChatModelResponse
from src.applications.use_cases import GenerateChatResponseUseCase
from src.domains.prompts import DEFAULT_DEVELOPER_PROMPT


class FakeChatModel:
    def __init__(
        self,
        *,
        response: ChatModelResponse | None = None,
        error: Exception | None = None,
    ) -> None:
        self._response = response or ChatModelResponse(answer="Hello", model="fake-model")
        self._error = error
        self.last_request: ChatModelRequest | None = None

    async def generate(self, request: ChatModelRequest) -> ChatModelResponse:
        self.last_request = request
        if self._error is not None:
            raise self._error
        return self._response


async def test_execute_returns_chat_response_and_trims_message() -> None:
    fake_chat_model = FakeChatModel()
    use_case = GenerateChatResponseUseCase(chat_model=fake_chat_model)

    response = await use_case.execute(GenerateChatRequest(message="  Hello template  "))

    assert response.answer == "Hello"
    assert response.model == "fake-model"
    assert fake_chat_model.last_request == ChatModelRequest(
        developer_prompt=DEFAULT_DEVELOPER_PROMPT,
        user_message="Hello template",
    )


async def test_execute_rejects_blank_messages() -> None:
    use_case = GenerateChatResponseUseCase(chat_model=FakeChatModel())

    with pytest.raises(InvalidInputError, match="Message must not be empty."):
        await use_case.execute(GenerateChatRequest(message="   "))


async def test_execute_wraps_unexpected_provider_errors() -> None:
    use_case = GenerateChatResponseUseCase(chat_model=FakeChatModel(error=RuntimeError("boom")))

    with pytest.raises(ModelProviderError, match="Chat model request failed."):
        await use_case.execute(GenerateChatRequest(message="hello"))
