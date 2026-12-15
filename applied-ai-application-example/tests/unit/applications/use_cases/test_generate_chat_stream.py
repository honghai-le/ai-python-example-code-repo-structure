from __future__ import annotations

from collections.abc import AsyncIterator

import pytest

from src.applications.dtos import GenerateChatRequest
from src.applications.errors import InvalidInputError
from src.applications.ports import ChatModelRequest
from src.applications.use_cases import GenerateChatStreamUseCase
from src.domains.prompts import DEFAULT_DEVELOPER_PROMPT


class FakeStreamChatModel:
    def __init__(self, *, chunks: list[str] | None = None) -> None:
        self._chunks = chunks or ["Hello", " ", "world"]
        self.last_request: ChatModelRequest | None = None

    async def generate_stream(self, request: ChatModelRequest) -> AsyncIterator[str]:
        self.last_request = request
        for chunk in self._chunks:
            yield chunk


async def test_execute_yields_chunks() -> None:
    fake = FakeStreamChatModel(chunks=["A", "B", "C"])
    use_case = GenerateChatStreamUseCase(chat_model=fake)

    result = [chunk async for chunk in use_case.execute(GenerateChatRequest(message="hi"))]

    assert result == ["A", "B", "C"]
    assert fake.last_request is not None
    assert fake.last_request.developer_prompt == DEFAULT_DEVELOPER_PROMPT
    assert fake.last_request.user_message == "hi"


async def test_execute_rejects_blank_messages() -> None:
    use_case = GenerateChatStreamUseCase(chat_model=FakeStreamChatModel())

    with pytest.raises(InvalidInputError, match="Message must not be empty."):
        async for _ in use_case.execute(GenerateChatRequest(message="   ")):
            pass
