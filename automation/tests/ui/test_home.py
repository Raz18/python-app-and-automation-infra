import pytest
from playwright.sync_api import expect

from ui.pages.home_page import HomePage

pytestmark = [pytest.mark.smoke, pytest.mark.health]


def test_home_shows_healthy_system(home_page: HomePage) -> None:
    home_page.open()

    expect(home_page.navbar_title).to_have_text("Security Log Management")
    expect(home_page.health_status).to_have_text("ok")
    expect(home_page.health_database).to_have_text("up")
