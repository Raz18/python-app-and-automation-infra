from collections.abc import Callable, Iterator
from functools import cache

import allure
import pytest
from pluggy import Result

from api.auth_client import AuthClient
from api.health_client import HealthClient
from api.models import Role, TokenResponse
from api.user_factory import RegisteredUser, UserFactory
from api.users_client import UsersClient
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


type HttpClientFactory = Callable[[str | None], HttpClient]


@pytest.fixture(scope="session")
def new_http_client(settings: Settings) -> Iterator[HttpClientFactory]:
    """Open a client with its own cookies, signed in when given an access token."""
    clients: list[HttpClient] = []

    def create(token: str | None = None) -> HttpClient:
        clients.append(HttpClient(settings.base_url, settings.timeout_seconds, token))
        return clients[-1]

    yield create
    for client in clients:
        client.close()


@pytest.fixture
def auth_client(new_http_client: HttpClientFactory) -> AuthClient:
    return AuthClient(new_http_client(None))


@pytest.fixture(scope="session")
def sign_in(new_http_client: HttpClientFactory) -> Callable[[str, str], HttpClient]:
    def create(username: str, password: str) -> HttpClient:
        response = AuthClient(new_http_client(None)).login(username, password)
        tokens = TokenResponse.model_validate(response.raise_for_status().json())
        return new_http_client(tokens.access_token)

    return create


@pytest.fixture(scope="session")
def user_factory(
    settings: Settings,
    new_http_client: HttpClientFactory,
    sign_in: Callable[[str, str], HttpClient],
) -> UserFactory:
    admin = sign_in(settings.admin_username, settings.admin_password)
    return UserFactory(AuthClient(new_http_client(None)), UsersClient(admin))


# Session fixtures live once per xdist worker, so each worker signs in once per role
# with a user of its own.
@pytest.fixture(scope="session")
def role_user(user_factory: UserFactory) -> Callable[[Role], RegisteredUser]:
    return cache(user_factory.create)


@pytest.fixture(scope="session")
def users_client_as(
    role_user: Callable[[Role], RegisteredUser], sign_in: Callable[[str, str], HttpClient]
) -> Callable[[Role], UsersClient]:
    @cache
    def create(role: Role) -> UsersClient:
        user = role_user(role)
        return UsersClient(sign_in(user.username, user.password))

    return create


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
