from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from sse_starlette.sse import EventSourceResponse

from src.applications.dtos import ChatMessageDTO, GenerateChatRequest
from src.applications.use_cases import GenerateChatResponseUseCase, GenerateChatStreamUseCase
from src.presenters.apis.dependencies import (
    get_generate_chat_response_use_case,
    get_generate_chat_stream_use_case,
    get_request_id,
)
from src.presenters.apis.models import ChatRequestBody, ChatResponseBody

router = APIRouter(prefix="/chat", tags=["chat"])


def _to_app_request(payload: ChatRequestBody) -> GenerateChatRequest:
    history = tuple(ChatMessageDTO(role=m.role, content=m.content) for m in payload.messages)
    return GenerateChatRequest(message=payload.message, messages=history)


@router.post("", response_model=ChatResponseBody)
async def generate_chat_response(
    payload: ChatRequestBody,
    request: Request,
    use_case: GenerateChatResponseUseCase = Depends(get_generate_chat_response_use_case),
) -> ChatResponseBody:
    response = await use_case.execute(_to_app_request(payload))
    return ChatResponseBody(
        answer=response.answer,
        model=response.model,
        request_id=get_request_id(request),
    )


@router.post("/stream")
async def stream_chat_response(
    payload: ChatRequestBody,
    use_case: GenerateChatStreamUseCase = Depends(get_generate_chat_stream_use_case),
) -> EventSourceResponse:
    return EventSourceResponse(use_case.execute(_to_app_request(payload)))
