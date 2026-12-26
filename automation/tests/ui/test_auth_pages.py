import pytest
from playwright.sync_api import BrowserContext, expect

from api.user_factory import NewUser, UserFactory
from ui.pages.login_page import LoginPage
from ui.pages.register_page import RegisterPage

pytestmark = [pytest.mark.regression, pytest.mark.auth]


@pytest.mark.smoke
def test_new_user_registers_and_signs_in(
    register_page: RegisterPage, login_page: LoginPage
) -> None:
    new = NewUser()

    register_page.open()
    register_page.form.submit(new.username, new.password)
    expect(login_page.registered_notice).to_be_visible()

    login_page.form.submit(new.username, new.password)
    expect(login_page.navbar.user).to_have_text(f"{new.username} (viewer)")


@pytest.mark.negative
def test_registering_a_taken_username_shows_an_error(
    register_page: RegisterPage, user_factory: UserFactory
) -> None:
    user = user_factory.create()

    register_page.open()
    register_page.form.submit(user.username, user.password)

    expect(register_page.form.error).to_have_text("This username is taken.")


@pytest.mark.negative
def test_wrong_password_shows_an_error(login_page: LoginPage, user_factory: UserFactory) -> None:
    user = user_factory.create()

    login_page.open()
    login_page.form.submit(user.username, "wrong-password")

    expect(login_page.form.error).to_have_text("Wrong username or password.")
    expect(login_page.navbar.login_link).to_be_visible()


def test_signing_out_ends_the_session(login_page: LoginPage, user_factory: UserFactory) -> None:
    user = user_factory.create()
    login_page.open()
    login_page.form.submit(user.username, user.password)

    login_page.navbar.logout_button.click()
    expect(login_page.navbar.login_link).to_be_visible()

    login_page.open()
    expect(login_page.navbar.login_link).to_be_visible()


def test_user_stays_signed_in_when_the_access_token_is_gone(
    context: BrowserContext, login_page: LoginPage, user_factory: UserFactory
) -> None:
    user = user_factory.create()
    login_page.open()
    login_page.form.submit(user.username, user.password)
    expect(login_page.navbar.logout_button).to_be_visible()

    # The browser drops the access token cookie when it expires; the refresh token remains.
    context.clear_cookies(name="access_token")
    login_page.open()

    expect(login_page.navbar.user).to_have_text(f"{user.username} (viewer)")
