from pathlib import Path

from logplatform import create_app
from logplatform.config import Settings


def test_health_is_ok_when_database_is_reachable() -> None:
    app = create_app(Settings(database_url="sqlite://"))

    response = app.test_client().get("/api/v1/health")

    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"
    assert response.get_json()["database"] == "up"


def test_health_is_degraded_when_database_is_unreachable(tmp_path: Path) -> None:
    unreachable = f"sqlite:///{tmp_path / 'missing-directory' / 'db.sqlite'}"
    app = create_app(Settings(database_url=unreachable))

    response = app.test_client().get("/api/v1/health")

    assert response.status_code == 503
    assert response.get_json()["status"] == "degraded"
    assert response.get_json()["database"] == "down"


def test_openapi_spec_describes_the_health_endpoint() -> None:
    app = create_app(Settings(database_url="sqlite://"))

    spec = app.test_client().get("/openapi/openapi.json").get_json()

    assert "/api/v1/health" in spec["paths"]
    assert "HealthResponse" in spec["components"]["schemas"]
