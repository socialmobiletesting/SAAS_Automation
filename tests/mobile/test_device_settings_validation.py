import allure
import pytest


@allure.feature("Device Settings")
@allure.story("Developer Options / USB Debugging state on-device")
@pytest.mark.mobile
def test_developer_options_enabled_on_device(device_settings_page):
    """Standalone mobile check: confirms Developer Options is enabled on a
    connected device, independent of any web push. Skips automatically
    (via the `mobile_driver` fixture) when no device/Appium server is
    configured — see mobile/driver_factory.py and mobile/capabilities/."""
    assert device_settings_page.is_developer_options_enabled()


@pytest.mark.mobile
def test_usb_debugging_enabled_on_device(device_settings_page):
    assert device_settings_page.is_usb_debugging_enabled()
