from collections.abc import Callable

import pytest

from api.auth_client import AuthClient
from api.models import ErrorResponse, Role, TokenResponse, UserResponse
from api.user_factory import NewUser, UserFactory
from core.config import Settings
from core.http_client import HttpClient

pytestmark = [pytest.mark.regression, pytest.mark.auth]


@pytest.mark.smoke
def test_registered_user_is_an_active_viewer(auth_client: AuthClient) -> None:
    new = NewUser()

    response = auth_client.register(new.username, new.password)

    assert response.status_code == 201
    user = UserResponse.model_validate(response.json())
    assert user.username == new.username
    assert user.role == Role.viewer
    assert user.is_active


@pytest.mark.negative
def test_username_is_unique_regardless_of_case(
    auth_client: AuthClient, user_factory: UserFactory
) -> None:
    user = user_factory.create()

    response = auth_client.register(user.username.upper(), user.password)

    assert response.status_code == 409


@pytest.mark.negative
@pytest.mark.parametrize(
    ("username", "password"),
    [
        pytest.param("ab", "correct-password", id="short username"),
        pytest.param("has space", "correct-password", id="space in username"),
        pytest.param("valid-name", "1234567", id="short password"),
    ],
)
def test_invalid_registration_is_rejected(
    auth_client: AuthClient, username: str, password: str
) -> None:
    assert auth_client.register(username, password).status_code == 422


@pytest.mark.negative
def test_registration_cannot_choose_a_role(auth_client: AuthClient) -> None:
    new = NewUser()

    response = auth_client.register(new.username, new.password, role="admin")

    assert response.status_code == 422
    assert auth_client.login(new.username, new.password).status_code == 401


@pytest.mark.smoke
def test_login_returns_tokens_and_sets_http_only_cookies(
    auth_client: AuthClient, user_factory: UserFactory
) -> None:
    user = user_factory.create()

    response = auth_client.login(user.username, user.password)

    assert response.status_code == 200
    tokens = TokenResponse.model_validate(response.json())
    assert response.cookies["access_token"] == tokens.access_token
    assert response.cookies["refresh_token"] == tokens.refresh_token
    for cookie in response.headers.get_list("set-cookie"):
        assert "HttpOnly" in cookie
        assert "SameSite=Strict" in cookie


def test_access_token_works_as_cookie_and_as_header(
    auth_client: AuthClient,
    user_factory: UserFactory,
    sign_in: Callable[[str, str], HttpClient],
) -> None:
    user = user_factory.create()
    auth_client.login(user.username, user.password)
    header_client = AuthClient(sign_in(user.username, user.password))

    for client in (auth_client, header_client):
        me = UserResponse.model_validate(client.me().json())
        assert me.id == user.id


@pytest.mark.negative
def test_login_does_not_reveal_whether_the_user_exists(
    auth_client: AuthClient, user_factory: UserFactory
) -> None:
    user = user_factory.create()

    wrong_password = auth_client.login(user.username, "wrong-password")
    unknown_user = auth_client.login(NewUser().username, user.password)

    assert wrong_password.status_code == unknown_user.status_code == 401
    messages = [
        ErrorResponse.model_validate(response.json()).message
        for response in (wrong_password, unknown_user)
    ]
    assert messages[0] == messages[1]


@pytest.mark.negative
def test_user_is_locked_after_repeated_wrong_passwords(
    auth_client: AuthClient, user_factory: UserFactory, settings: Settings
) -> None:
    user = user_factory.create()
    for _ in range(settings.max_failed_logins):
        assert auth_client.login(user.username, "wrong-password").status_code == 401

    response = auth_client.login(user.username, user.password)

    assert response.status_code == 429
    assert int(response.headers["Retry-After"]) > 0


def test_successful_login_resets_the_wrong_password_count(
    auth_client: AuthClient, user_factory: UserFactory, settings: Settings
) -> None:
    user = user_factory.create()

    for _ in range(2):
        for _ in range(settings.max_failed_logins - 1):
            auth_client.login(user.username, "wrong-password")
        assert auth_client.login(user.username, user.password).status_code == 200


def test_refresh_replaces_both_tokens(
    auth_client: AuthClient,
    user_factory: UserFactory,
    new_http_client: Callable[[str | None], HttpClient],
) -> None:
    user = user_factory.create()
    old = TokenResponse.model_validate(auth_client.login(user.username, user.password).json())

    response = auth_client.refresh()

    assert response.status_code == 200
    new = TokenResponse.model_validate(response.json())
    assert AuthClient(new_http_client(new.access_token)).me().status_code == 200
    assert AuthClient(new_http_client(old.access_token)).me().status_code == 401
    assert auth_client.refresh(old.refresh_token).status_code == 401


def test_logout_revokes_both_tokens(
    auth_client: AuthClient,
    user_factory: UserFactory,
    new_http_client: Callable[[str | None], HttpClient],
) -> None:
    user = user_factory.create()
    tokens = TokenResponse.model_validate(auth_client.login(user.username, user.password).json())

    response = auth_client.logout()

    assert response.status_code == 204
    assert auth_client.me().status_code == 401
    assert AuthClient(new_http_client(tokens.access_token)).me().status_code == 401
    assert auth_client.refresh(tokens.refresh_token).status_code == 401
