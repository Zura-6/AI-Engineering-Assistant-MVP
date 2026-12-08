"""FastAPI application entry point."""

from contextlib import asynccontextmanager
from typing import AsyncGenerator
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import agent, chat, documents, health, research, search
from app.core.config import get_settings
from app.core.logging import get_logger, setup_logging
from app.core.middleware import RateLimitMiddleware, RequestContextMiddleware
from app.database.connection import init_db

settings = get_settings()
setup_logging(settings.log_level)
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None, None]:
    """Initialize storage directories and SQLite database tables on startup."""
    settings.ensure_directories()
    init_db()
    logger.info("Starting %s (%s)", settings.app_name, settings.app_env)
    yield
    logger.info("Shutting down %s", settings.app_name)


def create_app() -> FastAPI:
    """Construct and configure the FastAPI application."""
    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        description="Local AI Engineering Assistant with RAG, ChromaDB, and Ollama",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(RequestContextMiddleware)
    app.add_middleware(
        RateLimitMiddleware,
        max_requests=120,
        window_seconds=60,
        enabled=(settings.app_env != "test"),
    )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(
        _request: Request, exc: Exception
    ) -> JSONResponse:
        logger.exception("Unhandled server error: %s", exc)
        return JSONResponse(
            status_code=500,
            content={"detail": "An unexpected internal error occurred."},
        )

    app.include_router(health.router)
    app.include_router(documents.router)
    app.include_router(search.router)
    app.include_router(chat.router)
    app.include_router(research.router)
    app.include_router(agent.router)

    # Versioned /api/v1 aliases preserving backward compatibility with /api/*
    for router in (documents.router, search.router, chat.router, research.router, agent.router):
        app.include_router(router, prefix="/v1")

    return app


app = create_app()
