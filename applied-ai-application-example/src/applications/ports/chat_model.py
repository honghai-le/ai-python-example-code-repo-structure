from __future__ import annotations

from collections.abc import AsyncIterator
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class ChatMessage:
    role: str
    content: str


@dataclass(frozen=True)
class ChatModelRequest:
    developer_prompt: str
    user_message: str
    messages: tuple[ChatMessage, ...] = ()


@dataclass(frozen=True)
class ChatModelResponse:
    answer: str
    model: str


class ChatModelPort(Protocol):
    async def generate(self, request: ChatModelRequest) -> ChatModelResponse:
        """Generate a chat response from the configured model."""


class ChatModelStreamPort(Protocol):
    def generate_stream(self, request: ChatModelRequest) -> AsyncIterator[str]:
        """Yield text chunks from the configured model (implement as an async generator)."""
