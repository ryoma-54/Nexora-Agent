"""Tests for the /health and /version endpoints."""

from fastapi.testclient import TestClient

from apps.api.main import app

client = TestClient(app)


def test_health_returns_ok_envelope() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    body = response.json()

    assert body["success"] is True
    assert body["error"] is None
    assert body["data"]["status"] == "ok"
    assert "app_name" in body["data"]
    assert "environment" in body["data"]


def test_version_returns_ok_envelope() -> None:
    response = client.get("/version")

    assert response.status_code == 200
    body = response.json()

    assert body["success"] is True
    assert body["error"] is None
    assert body["data"]["name"]
    assert body["data"]["version"]
    assert body["data"]["environment"]


def test_unknown_route_returns_standard_error_envelope() -> None:
    response = client.get("/this-route-does-not-exist")

    assert response.status_code == 404
    body = response.json()

    assert body["success"] is False
    assert body["data"] is None
    assert body["error"]["code"] == "NOT_FOUND"
