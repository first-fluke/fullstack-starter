import pytest
from litestar.testing import TestClient

from src.lib.config import settings
from src.lib.database import engine


def test_health_check(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] in ["healthy", "degraded", "unhealthy"]
    assert "version" in data
    assert "services" in data
    assert "database" in data["services"]


def test_liveness_check(client: TestClient) -> None:
    response = client.get("/health/live")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_readiness_check(client: TestClient) -> None:
    response = client.get("/health/ready")
    # May return 200 or 503 depending on DB state
    assert response.status_code in [200, 503]


def test_health_does_not_reveal_connection_errors(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    def _refuse(*_args: object, **_kwargs: object) -> None:
        raise ConnectionError("password authentication failed for db.internal")

    monkeypatch.setattr(engine.sync_engine, "connect", _refuse)
    monkeypatch.setattr(settings, "REDIS_URL", "redis://redis.internal:1")
    response = client.get("/health")

    assert response.json()["status"] == "unhealthy"
    services = response.json()["services"]
    assert services["database"]["error"] == "unavailable"
    assert services["redis"]["error"] == "unavailable"
    assert "internal" not in response.text
