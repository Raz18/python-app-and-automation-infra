from collections.abc import Iterator

import pytest

from api.health_client import HealthClient
from core.config import Settings
from core.http_client import HttpClient


@pytest.fixture(scope="session")
def settings() -> Settings:
    return Settings()


@pytest.fixture(scope="session")
def http_client(settings: Settings) -> Iterator[HttpClient]:
    client = HttpClient(settings.base_url, settings.timeout_seconds)
    yield client
    client.close()


@pytest.fixture(scope="session")
def health_client(http_client: HttpClient) -> HealthClient:
    return HealthClient(http_client)


# pytest-playwright reads this fixture to resolve relative URLs in page.goto().
@pytest.fixture(scope="session")
def base_url(settings: Settings) -> str:
    return settings.base_url
