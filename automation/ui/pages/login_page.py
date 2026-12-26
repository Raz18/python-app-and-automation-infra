from playwright.sync_api import Page

from ui.components.credentials_form import CredentialsForm
from ui.components.navbar import Navbar


class LoginPage:
    def __init__(self, page: Page) -> None:
        self._page = page
        self.navbar = Navbar(page)
        self.form = CredentialsForm(page, "login")
        self.registered_notice = page.get_by_test_id("login-registered")

    def open(self) -> None:
        self._page.goto("/login")
