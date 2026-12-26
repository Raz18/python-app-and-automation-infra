from collections.abc import Callable
from functools import cache

import pytest
from playwright.sync_api import BrowserContext, Page, Playwright, StorageState

from api.models import Role
from api.user_factory import RegisteredUser
from ui.pages.home_page import HomePage
from ui.pages.login_page import LoginPage
from ui.pages.register_page import RegisterPage
from ui.pages.users_page import UsersPage


@pytest.fixture
def home_page(page: Page) -> HomePage:
    return HomePage(page)


@pytest.fixture
def login_page(page: Page) -> LoginPage:
    return LoginPage(page)


@pytest.fixture
def register_page(page: Page) -> RegisterPage:
    return RegisterPage(page)


@pytest.fixture
def users_page(page: Page) -> UsersPage:
    return UsersPage(page)


@pytest.fixture(scope="session")
def role_storage_state(
    playwright: Playwright, base_url: str, role_user: Callable[[Role], RegisteredUser]
) -> Callable[[Role], StorageState]:
    @cache
    def create(role: Role) -> StorageState:
        user = role_user(role)
        api = playwright.request.new_context(base_url=base_url)
        response = api.post(
            "/api/v1/auth/login", data={"username": user.username, "password": user.password}
        )
        assert response.ok, response.text()
        state = api.storage_state()
        api.dispose()
        return state

    return create


@pytest.fixture
def browse_as(
    context: BrowserContext, role_storage_state: Callable[[Role], StorageState]
) -> Callable[[Role], None]:
    """Sign the test's browser in without going through the login page."""

    def add_cookies(role: Role) -> None:
        context.add_cookies(role_storage_state(role)["cookies"])  # type: ignore[arg-type]

    return add_cookies
