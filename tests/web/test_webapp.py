import allure
import pytest
import time

from config import settings
from flows.mobile_flows import assert_developer_options_and_usb_debugging_enabled, enable_developer_options_via_build_number_taps, applications_listed_under_the_setup_tabs, applications_listed_under_the_utilities_tabs, applications_listed_under_the_support_tabs
from flows.web_flows import create_and_open_security_component, navigate_to_feature_phone_devices, create_policy_and_assign_security_component, navigate_devices_dashboard_search_serial_number


# @pytest.mark.regression
@pytest.mark.web
def test_check_policy_version_matches(logged_in_page, scout_page):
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

        # with allure.step("Policy name check in scout information"):
        #         scout_page.open_scout()
        #         scout_page.device_sync()
        #         scout_page.navigate_to_scout_menu("support")
        #         scout_page.policy_name_check(policy_name)
            

@pytest.mark.web
def test_to_verify_the_silent_upgrade_field_for_app_updates(scout_page):
        """
        Test Steps:
                1.In the XP3/XP5S device,Go to SCOUT >>APP updater ->Click on App Updates -"Check for Updates" and install/upgrade it

        Expected Results:
                1.The App should upgrade silently in the device
        """

        with allure.step("push package from server"):
                pass

        with allure.step("The App should upgrade silently in the device"):
                scout_page.open_scout()
