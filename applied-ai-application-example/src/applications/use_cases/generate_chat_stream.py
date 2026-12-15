from __future__ import annotations

from collections.abc import AsyncIterator

from src.applications.dtos import GenerateChatRequest
from src.applications.errors import ApplicationError, InvalidInputError, ModelProviderError
from src.applications.ports import ChatMessage, ChatModelRequest, ChatModelStreamPort
from src.domains.prompts import DEFAULT_DEVELOPER_PROMPT


class GenerateChatStreamUseCase:
    """Stream chat responses chunk-by-chunk."""

    def __init__(
        self,
        chat_model: ChatModelStreamPort,
        developer_prompt: str = DEFAULT_DEVELOPER_PROMPT,
    ) -> None:
        self._chat_model = chat_model
        self._developer_prompt = developer_prompt

    async def execute(self, request: GenerateChatRequest) -> AsyncIterator[str]:
        message = request.message.strip()
        if not message:
            raise InvalidInputError("Message must not be empty.")

        history = tuple(ChatMessage(role=m.role, content=m.content) for m in request.messages)

        try:
            async for chunk in self._chat_model.generate_stream(
                ChatModelRequest(
                    developer_prompt=self._developer_prompt,
                    user_message=message,
                    messages=history,
                )
            ):
                yield chunk
        except ApplicationError:
            raise
        except Exception as exc:  # pragma: no cover - defensive boundary protection
            raise ModelProviderError("Chat model stream failed.", cause=exc) from exc
