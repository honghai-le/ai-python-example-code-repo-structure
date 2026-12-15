from __future__ import annotations

from fastapi import Request

from src.applications.use_cases import GenerateChatResponseUseCase, GenerateChatStreamUseCase


def get_generate_chat_response_use_case(request: Request) -> GenerateChatResponseUseCase:
    return GenerateChatResponseUseCase(
        chat_model=request.app.state.chat_model,
        developer_prompt=request.app.state.developer_prompt,
    )


def get_generate_chat_stream_use_case(request: Request) -> GenerateChatStreamUseCase:
    return GenerateChatStreamUseCase(
        chat_model=request.app.state.chat_model,
        developer_prompt=request.app.state.developer_prompt,
    )
