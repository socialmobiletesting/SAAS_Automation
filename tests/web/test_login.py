import allure
import pytest

from config import settings


@allure.feature("Authentication")
@allure.story("Login")
@pytest.mark.smoke
@pytest.mark.web
def test_login_reaches_dashboard(page, login_page, dashboard_page):
    login_page.open(settings.web.base_url)
    login_page.login(settings.web.username, settings.web.password)
    dashboard_page.verify_loaded()
