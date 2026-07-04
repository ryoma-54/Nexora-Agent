"""Health check endpoint."""

from fastapi import APIRouter
from pydantic import BaseModel

from apps.api.core.config import get_settings
from apps.api.schemas.responses import ok

router = APIRouter(tags=["health"])


class HealthData(BaseModel):
    """Payload returned by the health endpoint."""

    status: str
    app_name: str
    environment: str


@router.get("/health", summary="Health check")
async def health() -> dict:
    """Return basic liveness information about the running application."""
    settings = get_settings()
    data = HealthData(
        status="ok",
        app_name=settings.app_name,
        environment=settings.app_env,
    )
    return ok(data=data.model_dump())
