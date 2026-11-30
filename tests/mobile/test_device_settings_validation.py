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



@pytest.mark.mobile
def test_scout_app_launches(scout_page):
    policy_name = settings.test_data.web_test_policy_name

    scout_page.open_scout()
    scout_page.device_sync()
    scout_page.navigate_to_scout_menu("support")
    scout_page.policy_name_check(policy_name)

@pytest.mark.mobile
def test_ensure_user_should_able_to_access_sonim_scout_application_from_main_menu(scout_page):
    """
    Test Steps:
            1.Go to device's main menu.
            2.Open Sonim SCOUT and observe.
    Expected Results:
            1.Sonim SCOUT application should launch successfully and following tabs should be present:
            Setup
            Utilities 
            Support
            2. All the tabs should be accessible.
    """
    # with allure.step("Ensure_user_should_able_to_access_sonim_scout_application_from_main_menu"):
    scout_page.open_scout()
    scout_page.navigate_to_scout_menu("setup")
    scout_page.navigate_to_scout_menu("utilities")
    scout_page.navigate_to_scout_menu("support")