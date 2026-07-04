"""Version info endpoint."""

from fastapi import APIRouter
from pydantic import BaseModel

from apps.api.core.config import get_settings
from apps.api.schemas.responses import ok

router = APIRouter(tags=["version"])


class VersionData(BaseModel):
    """Payload returned by the version endpoint."""

    name: str
    version: str
    environment: str


@router.get("/version", summary="Application version info")
async def version() -> dict:
    """Return the application name, version, and environment."""
    settings = get_settings()
    data = VersionData(
        name=settings.app_name,
        version=settings.app_version,
        environment=settings.app_env,
    )
    return ok(data=data.model_dump())
