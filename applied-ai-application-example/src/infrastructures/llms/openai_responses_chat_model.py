from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Any, cast

import openai
from openai import AsyncOpenAI
from openai.types.responses import ResponseInputParam

from src.applications.errors import ModelProviderError, ProviderConfigurationError
from src.applications.ports import ChatModelPort, ChatModelRequest, ChatModelResponse


class OpenAIResponsesChatModel(ChatModelPort):
    """OpenAI Responses API adapter behind the application port."""

    def __init__(
        self,
        *,
        api_key: str | None,
        model: str,
        timeout_seconds: float,
        client: Any | None = None,
    ) -> None:
        if client is None and not api_key:
            raise ProviderConfigurationError("OPENAI_API_KEY is not configured.")

        self._model = model
        self._client = client or AsyncOpenAI(api_key=api_key, timeout=timeout_seconds)

    def _build_input(self, request: ChatModelRequest) -> str | ResponseInputParam:
        if not request.messages:
            return request.user_message
        conversation: list[dict[str, str]] = [{"role": m.role, "content": m.content} for m in request.messages]
        conversation.append({"role": "user", "content": request.user_message})
        return cast(ResponseInputParam, conversation)

    async def generate(self, request: ChatModelRequest) -> ChatModelResponse:
        try:
            response = await self._client.responses.create(
                model=self._model,
                instructions=request.developer_prompt,
                input=self._build_input(request),
            )
        except openai.APIError as exc:
            raise ModelProviderError("OpenAI request failed.", cause=exc) from exc
        except Exception as exc:  # pragma: no cover - unexpected SDK/runtime failures
            raise ModelProviderError("OpenAI request failed.", cause=exc) from exc

        answer = (getattr(response, "output_text", "") or "").strip()
        if not answer:
            raise ModelProviderError("OpenAI response did not include text output.")

        model = getattr(response, "model", self._model) or self._model
        return ChatModelResponse(answer=answer, model=model)

    async def generate_stream(self, request: ChatModelRequest) -> AsyncIterator[str]:
        try:
            stream = await self._client.responses.create(
                model=self._model,
                instructions=request.developer_prompt,
                input=self._build_input(request),
                stream=True,
            )
            async for event in stream:
                if hasattr(event, "delta") and event.delta:
                    yield event.delta
        except openai.APIError as exc:
            raise ModelProviderError("OpenAI stream failed.", cause=exc) from exc
        except Exception as exc:  # pragma: no cover - unexpected SDK/runtime failures
            raise ModelProviderError("OpenAI stream failed.", cause=exc) from exc
