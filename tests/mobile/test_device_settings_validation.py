import time

import allure
import pytest

from config import settings
from flows.mobile_flows import enable_developer_options_via_build_number_taps


@allure.feature("Device Settings")
@allure.story("Developer Options / USB Debugging state on-device")
@pytest.mark.mobile
def test_developer_options_enabled_on_device(settings_page):
    """Standalone mobile check: confirms Developer Options is enabled on a
    connected device, independent of any web push. Skips automatically
    (via the `mobile_driver` fixture) when no device/Appium server is
    configured — see mobile/driver_factory.py and mobile/capabilities/."""
    assert settings_page.is_developer_options_enabled()


# @pytest.mark.mobile
# def test_usb_debugging_enabled_on_device(settings_page):
#     assert settings_page.is_usb_debugging_enabled()


# @allure.feature("Device Settings")
# @allure.story("Unlock Developer Options via Build Number taps")
# @pytest.mark.mobile
# def test_enable_developer_options_via_build_number_taps(settings_page):
#     """On a device where Developer Options is hidden, taps Build Number in
#     About phone to unlock it, then confirms the Developer options screen
#     (and its USB Debugging row) is reachable."""
#     enable_developer_options_via_build_number_taps(settings_page)

@pytest.mark.mobile
def test_scout_is_installed(scout_page):
    """Baseline check before anything else: Scout is actually installed on
    the connected device. Extend this file with real screen assertions once
    Scout's locators are captured (see mobile/pages/X530/scout/scout_page.py)."""
    assert scout_page.is_installed(), "Scout (com.sonim.scout) is not installed on the connected device."


@pytest.mark.mobile
def test_scout_app_launches(scout_page):
    policy_name = settings.test_data.web_test_policy_name

    scout_page.open_scout()
    scout_page.device_sync()
    time.sleep(3)

    scout_page.navigate_to_scout_menu("support")
    time.sleep(1)
    scout_page.policy_name_check(policy_name)