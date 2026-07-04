"""Top-level API router.

Aggregates all versioned route modules into a single router that gets
mounted onto the FastAPI app in `apps/api/main.py`. New route modules
(agents, tasks, tools, etc.) should be added here in later batches.
"""

from fastapi import APIRouter

from apps.api.api.routes import health, version

api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(version.router)
