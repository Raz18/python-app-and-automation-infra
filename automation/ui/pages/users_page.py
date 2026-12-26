from playwright.sync_api import Locator, Page

from ui.components.navbar import Navbar


class UsersPage:
    def __init__(self, page: Page) -> None:
        self._page = page
        self.navbar = Navbar(page)
        self.table = page.get_by_test_id("users-table")
        self.denied = page.get_by_test_id("users-denied")

    def open(self) -> None:
        self._page.goto("/users")

    def role_of(self, username: str) -> Locator:
        return self._row(username).get_by_test_id("users-role")

    def status_of(self, username: str) -> Locator:
        return self._row(username).get_by_test_id("users-status")

    def change_role(self, username: str, role: str) -> None:
        self.role_of(username).get_by_role("combobox").click()
        self._page.get_by_test_id(f"users-role-{role}").click()

    def deactivate(self, username: str) -> None:
        self._row(username).get_by_test_id("users-deactivate").click()
        self._page.get_by_test_id("users-deactivate-confirm").click()

    def _row(self, username: str) -> Locator:
        return self._page.get_by_test_id(f"users-row-{username}")
