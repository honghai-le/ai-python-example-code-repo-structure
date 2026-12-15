from __future__ import annotations

from src.applications.dtos import GenerateChatRequest, GenerateChatResponse
from src.applications.errors import ApplicationError, InvalidInputError, ModelProviderError
from src.applications.ports import ChatMessage, ChatModelPort, ChatModelRequest
from src.domains.prompts import DEFAULT_DEVELOPER_PROMPT


class GenerateChatResponseUseCase:
    """Application orchestration for the reference chat flow."""

    def __init__(
        self,
        chat_model: ChatModelPort,
        developer_prompt: str = DEFAULT_DEVELOPER_PROMPT,
    ) -> None:
        self._chat_model = chat_model
        self._developer_prompt = developer_prompt

    async def execute(self, request: GenerateChatRequest) -> GenerateChatResponse:
        message = request.message.strip()
        if not message:
            raise InvalidInputError("Message must not be empty.")

        try:
            history = tuple(ChatMessage(role=m.role, content=m.content) for m in request.messages)
            model_response = await self._chat_model.generate(
                ChatModelRequest(
                    developer_prompt=self._developer_prompt,
                    user_message=message,
                    messages=history,
                )
            )
        except ApplicationError:
            raise
        except Exception as exc:  # pragma: no cover - defensive boundary protection
            raise ModelProviderError("Chat model request failed.", cause=exc) from exc

        return GenerateChatResponse(
            answer=model_response.answer,
            model=model_response.model,
        )
