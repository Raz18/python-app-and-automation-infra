from api.health_client import HealthClient


def test_health_reports_ok(health_client: HealthClient) -> None:
    response = health_client.get_health()

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["database"] == "up"
