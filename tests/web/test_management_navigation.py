import allure
import pytest


@allure.feature("Management")
@allure.story("Navigation")
@pytest.mark.smoke
@pytest.mark.web
def test_management_to_devices_navigation(logged_in_page, dashboard_page, management_page, devices_page):
    dashboard_page.open_management()
    management_page.verify_loaded()
    management_page.open_feature_phone()
    devices_page.verify_loaded()
