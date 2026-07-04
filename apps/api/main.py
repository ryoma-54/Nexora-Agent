"""Atlas API application entrypoint.

Run with:

    uvicorn apps.api.main:app --reload
"""

from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from apps.api.api.router import api_router
from apps.api.core.config import get_settings
from apps.api.core.errors import register_exception_handlers
from apps.api.core.logging import configure_logging, get_logger

configure_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Application startup/shutdown hooks."""
    settings = get_settings()
    logger.info(
        "Starting Atlas API",
        extra={"environment": settings.app_env, "version": settings.app_version},
    )
    yield
    logger.info("Shutting down Atlas API")


def create_app() -> FastAPI:
    """Application factory. Builds and configures the FastAPI app instance."""
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        debug=settings.app_debug,
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(app)
    app.include_router(api_router)

    return app


app = create_app()
