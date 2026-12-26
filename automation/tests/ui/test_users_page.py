from collections.abc import Callable

import pytest
from playwright.sync_api import expect

from api.models import Role
from api.user_factory import UserFactory
from ui.pages.users_page import UsersPage

pytestmark = [pytest.mark.regression, pytest.mark.users]


def test_admin_changes_a_role(
    browse_as: Callable[[Role], None], users_page: UsersPage, user_factory: UserFactory
) -> None:
    user = user_factory.create()
    browse_as(Role.admin)
    users_page.open()

    users_page.change_role(user.username, Role.analyst)

    expect(users_page.role_of(user.username)).to_have_text("analyst")
    users_page.open()
    expect(users_page.role_of(user.username)).to_have_text("analyst")


def test_admin_deactivates_a_user(
    browse_as: Callable[[Role], None], users_page: UsersPage, user_factory: UserFactory
) -> None:
    user = user_factory.create()
    browse_as(Role.admin)
    users_page.open()

    users_page.deactivate(user.username)

    expect(users_page.status_of(user.username)).to_have_text("deactivated")


@pytest.mark.negative
@pytest.mark.parametrize("role", [Role.analyst, Role.viewer])
def test_other_roles_cannot_open_user_management(
    browse_as: Callable[[Role], None], users_page: UsersPage, role: Role
) -> None:
    browse_as(role)

    users_page.open()

    expect(users_page.denied).to_be_visible()
    expect(users_page.table).to_be_hidden()
    expect(users_page.navbar.users_link).to_be_hidden()
