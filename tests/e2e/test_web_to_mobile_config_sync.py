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


@allure.feature("Web-to-Mobile Config Sync")
@allure.story("USB Debugging pushed from portal reflects on device")
@pytest.mark.e2e
@pytest.mark.mobile
@pytest.mark.regression
def test_usb_debugging_config_syncs_to_device(
    logged_in_page,
    dashboard_page,
    management_page,
    devices_page,
    policy_components_page,
    device_settings_page,
):
    component_name = "Automation-E2E-Sync-1"

    with allure.step("Push USB Debugging config from the web portal"):
        dashboard_page.open_management()
        management_page.verify_loaded()
        management_page.open_feature_phone()
        devices_page.verify_loaded()

        devices_page.open_policy_components()
        policy_components_page.verify_loaded()

        policy_components_page.create_security_component(component_name)
        policy_components_page.open_component_for_configuration(component_name)
        policy_components_page.enable_usb_debugging()

    with allure.step("Validate the pushed config landed on the connected device"):
        assert device_settings_page.is_developer_options_enabled(), (
            "Developer Options was enabled via the web portal but is not reflected on-device."
        )
        assert device_settings_page.is_usb_debugging_enabled(), (
            "USB Debugging was enabled via the web portal but is not reflected on-device."
        )
