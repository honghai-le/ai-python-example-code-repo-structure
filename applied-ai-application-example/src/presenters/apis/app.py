from __future__ import annotations

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.configs.settings import get_settings
from src.domains.prompts import DEFAULT_DEVELOPER_PROMPT
from src.infrastructures.llms import OpenAIResponsesChatModel
from src.presenters.apis.exception_handlers import register_exception_handlers
from src.presenters.apis.middlewares import request_id_middleware
from src.presenters.apis.routes import chat_router, health_router


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    if settings.OPENAI_API_KEY:
        chat_model = OpenAIResponsesChatModel(
            api_key=settings.OPENAI_API_KEY,
            model=settings.OPENAI_MODEL,
            timeout_seconds=settings.OPENAI_TIMEOUT_SECONDS,
        )
        app.state.chat_model = chat_model
    app.state.developer_prompt = DEFAULT_DEVELOPER_PROMPT
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    logging.basicConfig(level=settings.LOG_LEVEL.upper())

    app = FastAPI(
        title=settings.APP_NAME,
        root_path=settings.ROOT_PATH,
        lifespan=lifespan,
    )

    app.middleware("http")(request_id_middleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["*"],
    )

    register_exception_handlers(app)
    app.include_router(health_router)
    app.include_router(chat_router, prefix=settings.API_PREFIX)

    return app
