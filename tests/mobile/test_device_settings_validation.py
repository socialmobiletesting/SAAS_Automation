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
    scout_page.scout_information_policy_version()
    scout_page.policy_name_check(policy_name)