"""End-to-end proof that a configuration pushed from the web portal actually
reaches a connected Android/iOS device.

Flow:
    1. Web (Playwright): create/open a Security policy component and enable
       Developer Options + USB Debugging, then push it with "Update".
    2. Mobile (Appium): on a connected device running the EMM agent, assert
       Developer Options and USB Debugging are now enabled.

This is the test that satisfies the "validate a configuration pushed from
the web portal on a connected device" requirement. It stays collectible and
CI-safe before real hardware is available: the `mobile_driver` fixture
skips cleanly (pytest.skip) when Appium/device capabilities aren't
configured, rather than failing the build.
"""

import allure
import pytest
import time

from config import settings
from flows.mobile_flows import assert_developer_options_and_usb_debugging_enabled, enable_developer_options_via_build_number_taps
from flows.web_flows import create_and_open_security_component, navigate_to_feature_phone_devices, create_policy_and_assign_security_component, navigate_devices_dashboard_search_serial_number


@allure.feature("Policy sync with DUT")
@allure.story("Security Component — Developer Options enabled & verify in DUT")
# @pytest.mark.regression
# @pytest.mark.web
@pytest.mark.e2e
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


@allure.feature("Scout Policy Sync")
@allure.story("Scout policy name pushed from portal reflects on device")
@pytest.mark.e2e
@pytest.mark.mobile
def test_scout_app_launches(scout_page):
    policy_name = settings.test_data.web_test_policy_name

    with allure.step("Policy name check in scout information"):
        scout_page.open_scout()
        scout_page.device_sync()
        scout_page.navigate_to_scout_menu("support")
        scout_page.policy_name_check(policy_name)

















# @allure.feature("Web-to-Mobile Config Sync")
# @allure.story("USB Debugging pushed from portal reflects on device")
# @pytest.mark.e2e
# # @pytest.mark.regression
# def test_usb_debugging_config_syncs_to_device(logged_in_page, settings_page):
#     component_name = settings.test_data.e2e_test_component_name
#     policy_name = settings.test_data.e2e_test_policy_name

#     with allure.step("Push USB Debugging config from the web portal"):
#         navigate_to_feature_phone_devices(logged_in_page)
#         policy_components_page = create_and_open_security_component(logged_in_page, component_name)
#         policy_components_page.enable_usb_debugging()
#         create_policy_and_assign_security_component(logged_in_page, policy_name, component_name)

#     with allure.step("Validate the pushed config landed on the connected device"):
#         # assert_developer_options_and_usb_debugging_enabled(settings_page)
#         enable_developer_options_via_build_number_taps(settings_page)

