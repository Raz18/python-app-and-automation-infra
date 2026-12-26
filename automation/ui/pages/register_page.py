from playwright.sync_api import Page

from ui.components.credentials_form import CredentialsForm


class RegisterPage:
    def __init__(self, page: Page) -> None:
        self._page = page
        self.form = CredentialsForm(page, "register")

    def open(self) -> None:
        self._page.goto("/register")
