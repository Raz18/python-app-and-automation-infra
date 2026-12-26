from collections.abc import Callable

import httpx
import pytest

from api.auth_client import AuthClient
from api.models import Role, UserListResponse, UserResponse
from api.user_factory import RegisteredUser, UserFactory
from api.users_client import UsersClient
from core.http_client import HttpClient

pytestmark = [pytest.mark.regression, pytest.mark.users]

type Operation = Callable[[UsersClient, int], httpx.Response]

OPERATIONS = [
    pytest.param(lambda client, user_id: client.list_users(), id="list users"),
    pytest.param(lambda client, user_id: client.change_role(user_id, "analyst"), id="change role"),
    pytest.param(lambda client, user_id: client.deactivate(user_id), id="deactivate"),
]


@pytest.fixture
def admin(users_client_as: Callable[[Role], UsersClient]) -> UsersClient:
    return users_client_as(Role.admin)


def find_user(admin: UsersClient, user_id: int) -> UserResponse:
    users = UserListResponse.model_validate(admin.list_users().json()).users
    return next(user for user in users if user.id == user_id)


@pytest.mark.parametrize("operation", OPERATIONS)
@pytest.mark.parametrize(
    ("role", "expected_status"),
    [(Role.admin, 200), (Role.analyst, 403), (Role.viewer, 403)],
)
def test_only_admins_manage_users(
    operation: Operation,
    role: Role,
    expected_status: int,
    users_client_as: Callable[[Role], UsersClient],
    user_factory: UserFactory,
    admin: UsersClient,
) -> None:
    target = user_factory.create()

    response = operation(users_client_as(role), target.id)

    assert response.status_code == expected_status
    if expected_status == 403:
        user = find_user(admin, target.id)
        assert user.role == Role.viewer
        assert user.is_active


@pytest.mark.negative
@pytest.mark.parametrize("operation", OPERATIONS)
def test_managing_users_requires_signing_in(
    operation: Operation,
    new_http_client: Callable[[str | None], HttpClient],
    user_factory: UserFactory,
) -> None:
    anonymous = UsersClient(new_http_client(None))

    assert operation(anonymous, user_factory.create().id).status_code == 401


def test_role_change_applies_to_a_signed_in_user(
    admin: UsersClient,
    user_factory: UserFactory,
    sign_in: Callable[[str, str], HttpClient],
) -> None:
    user = user_factory.create()
    session = UsersClient(sign_in(user.username, user.password))
    assert session.list_users().status_code == 403

    response = admin.change_role(user.id, Role.admin)

    assert UserResponse.model_validate(response.json()).role == Role.admin
    assert session.list_users().status_code == 200


def test_deactivated_user_is_signed_out_and_cannot_return(
    admin: UsersClient,
    auth_client: AuthClient,
    user_factory: UserFactory,
) -> None:
    user = user_factory.create()
    auth_client.login(user.username, user.password)

    response = admin.deactivate(user.id)

    assert not UserResponse.model_validate(response.json()).is_active
    assert auth_client.me().status_code == 401
    assert auth_client.refresh().status_code == 401
    assert auth_client.login(user.username, user.password).status_code == 403


@pytest.mark.negative
def test_admin_cannot_change_their_own_user(
    admin: UsersClient, role_user: Callable[[Role], RegisteredUser]
) -> None:
    own_id = role_user(Role.admin).id

    assert admin.change_role(own_id, Role.viewer).status_code == 409
    assert admin.deactivate(own_id).status_code == 409


@pytest.mark.negative
def test_unknown_user_is_not_found(admin: UsersClient) -> None:
    unknown_id = 2**31 - 1

    assert admin.change_role(unknown_id, Role.viewer).status_code == 404
    assert admin.deactivate(unknown_id).status_code == 404


@pytest.mark.negative
def test_unknown_role_is_rejected(admin: UsersClient, user_factory: UserFactory) -> None:
    assert admin.change_role(user_factory.create().id, "owner").status_code == 422
