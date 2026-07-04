"""Shared API response envelope.

Every endpoint in Atlas returns responses shaped like:

    {
        "success": true,
        "data": {...},
        "error": null,
        "meta": {}
    }

or, on failure:

    {
        "success": false,
        "data": null,
        "error": {"code": "...", "message": "...", "details": {}},
        "meta": {}
    }

Use `ok()` and `fail()` to build these consistently instead of
constructing the envelope by hand.
"""

from typing import Any, Generic, TypeVar

from pydantic import BaseModel, Field

DataT = TypeVar("DataT")


class ErrorDetail(BaseModel):
    """Structured error information returned when `success` is false."""

    code: str = Field(..., description="Machine-readable error code, e.g. NOT_FOUND.")
    message: str = Field(..., description="Human-readable error message.")
    details: dict[str, Any] = Field(
        default_factory=dict,
        description="Optional structured details about the error.",
    )


class APIResponse(BaseModel, Generic[DataT]):
    """The standard response envelope used by every Atlas API endpoint."""

    success: bool
    data: DataT | None = None
    error: ErrorDetail | None = None
    meta: dict[str, Any] = Field(default_factory=dict)


def ok(data: Any = None, meta: dict[str, Any] | None = None) -> dict[str, Any]:
    """Build a successful response envelope as a plain dict."""
    return {
        "success": True,
        "data": data,
        "error": None,
        "meta": meta or {},
    }


def fail(
    code: str,
    message: str,
    details: dict[str, Any] | None = None,
    meta: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build a failure response envelope as a plain dict."""
    return {
        "success": False,
        "data": None,
        "error": {
            "code": code,
            "message": message,
            "details": details or {},
        },
        "meta": meta or {},
    }
