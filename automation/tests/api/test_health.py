import pytest

from api.health_client import HealthClient
from api.models import DependencyStatus, HealthResponse, ServiceStatus

pytestmark = [pytest.mark.smoke, pytest.mark.health]


def test_health_reports_ok(health_client: HealthClient) -> None:
    response = health_client.get_health()

    assert response.status_code == 200
    health = HealthResponse.model_validate(response.json())
    assert health.status == ServiceStatus.ok
    assert health.database == DependencyStatus.up
