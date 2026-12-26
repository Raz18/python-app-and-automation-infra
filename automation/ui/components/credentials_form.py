from playwright.sync_api import Page


class CredentialsForm:
    def __init__(self, page: Page, name: str) -> None:
        self.username = page.get_by_test_id(f"{name}-username")
        self.password = page.get_by_test_id(f"{name}-password")
        self.error = page.get_by_test_id(f"{name}-error")
        self._submit = page.get_by_test_id(f"{name}-submit")

    def submit(self, username: str, password: str) -> None:
        self.username.fill(username)
        self.password.fill(password)
        self._submit.click()
