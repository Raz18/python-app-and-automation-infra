from playwright.sync_api import Page


class Navbar:
    def __init__(self, page: Page) -> None:
        self.user = page.get_by_test_id("app-navbar-user")
        self.users_link = page.get_by_test_id("app-navbar-users")
        self.login_link = page.get_by_test_id("app-navbar-login")
        self.logout_button = page.get_by_test_id("app-navbar-logout")
