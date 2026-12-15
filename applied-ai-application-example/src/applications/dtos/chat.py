from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ChatMessageDTO:
    role: str
    content: str


@dataclass(frozen=True)
class GenerateChatRequest:
    message: str
    messages: tuple[ChatMessageDTO, ...] = ()


@dataclass(frozen=True)
class GenerateChatResponse:
    answer: str
    model: str
