from collections.abc import Iterator

import allure
import pytest
from pluggy import Result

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


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item) -> Iterator[None]:
    outcome: Result[pytest.TestReport] = yield
    report = outcome.get_result()
    page = getattr(item, "funcargs", {}).get("page")
    if report.when == "call" and report.failed and page:
        allure.attach(page.screenshot(full_page=True), "screenshot", allure.attachment_type.PNG)


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    for item in items:
        layer = item.path.relative_to(config.rootpath).parts[1]
        if layer in ("api", "ui"):
            item.add_marker(layer)
