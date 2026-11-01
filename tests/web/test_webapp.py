import allure
import pytest
import time

from config import settings
from flows.web_flows import create_and_open_security_component, navigate_to_feature_phone_devices, create_policy_and_assign_security_component, navigate_devices_dashboard_search_serial_number


# @allure.feature("Authentication")
# @allure.story("Login")
# # @pytest.mark.smoke
# @pytest.mark.web
# def test_login_reaches_dashboard(page, login_page, dashboard_page):
#     login_page.open(settings.web.base_url)
#     login_page.login(settings.web.username, settings.web.password)
#     dashboard_page.verify_loaded()


# @allure.feature("Management")
# @allure.story("Navigation")
# # @pytest.mark.smoke
# @pytest.mark.web
# def test_management_to_devices_navigation(logged_in_page):
#     navigate_to_feature_phone_devices(logged_in_page)


# @allure.feature("Policy Components")
# @allure.story("Security Component — Developer Options & USB Debugging")
# # @pytest.mark.regression
# @pytest.mark.web
# def test_create_security_component_with_usb_debugging(logged_in_page):
#     component_name = "Automation-test-1"

#     navigate_to_feature_phone_devices(logged_in_page)
#     policy_components_page = create_and_open_security_component(logged_in_page, component_name)
#     policy_components_page.enable_usb_debugging()


# @allure.feature("Policies")
# @allure.story("Create Policy")
# # @pytest.mark.regression
# @pytest.mark.web
# def test_create_policy(logged_in_page, policies_page):
#     policy_name = "Automation-Policy-1"

#     devices_page = navigate_to_feature_phone_devices(logged_in_page)

#     devices_page.open_policies()
#     policies_page.verify_loaded()
#     policies_page.create_policy(policy_name)


@allure.feature("Policy Components")
@allure.story("Security Component — Developer Options & USB Debugging")
# @pytest.mark.regression
@pytest.mark.web
def test_check_policy_version_matches(logged_in_page):
        component_name = settings.test_data.web_test_component_name
        policy_name = settings.test_data.web_test_policy_name
        device_serial_number = settings.udid

        with allure.step("Policy sync happened from web portal"):
                navigate_to_feature_phone_devices(logged_in_page)
                # create_and_open_security_component(logged_in_page, component_name)
                policy_components_page = create_and_open_security_component(logged_in_page, component_name)
                policy_components_page.enable_usb_debugging()

                create_policy_and_assign_security_component(logged_in_page, policy_name, component_name)
                time.sleep(5)
                navigate_devices_dashboard_search_serial_number(logged_in_page, device_serial_number, policy_name)



# def test_policy_sync_check(logged_in_page, settings_page):
#     component_name = settings.test_data.e2e_test_component_name
#     policy_name = settings.test_data.e2e_test_policy_name
#     device_serial_number = settings.udid

#     with allure.step("Policy sync happened from web portal"):
#         navigate_devices_dashboard_search_serial_number(settings_page, device_serial_number)