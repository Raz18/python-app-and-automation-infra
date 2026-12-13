from playwright.sync_api import Page


class HomePage:
    def __init__(self, page: Page) -> None:
        self._page = page
        self.navbar_title = page.get_by_test_id("app-navbar-title")
        self.health_status = page.get_by_test_id("home-health-status")
        self.health_database = page.get_by_test_id("home-health-database")

    def open(self) -> None:
        self._page.goto("/")
