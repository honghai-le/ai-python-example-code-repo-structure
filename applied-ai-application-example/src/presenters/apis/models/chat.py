from __future__ import annotations

from pydantic import BaseModel, Field


class ChatMessageBody(BaseModel):
    role: str = Field(..., description="Message role: 'user' or 'assistant'.")
    content: str = Field(..., description="Message content.")


class ChatRequestBody(BaseModel):
    message: str = Field(..., description="User message to send to the chat model.")
    messages: list[ChatMessageBody] = Field(
        default_factory=list,
        description="Optional conversation history preceding the current message.",
    )


class ChatResponseBody(BaseModel):
    answer: str
    model: str
    request_id: str
