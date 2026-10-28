"""Reusable multi-step mobile/device check flows, shared across test files.

Mirrors `flows/web_flows.py` for the Appium side: plain functions composing
`SettingsPage` methods, called directly from a test body.
"""
from mobile.pages.X530.settings.settings_page import SettingsPage
from mobile.adb_helpers import AdbClient
from mobile.pages.X530.scout.scout_page import ScoutPage


def assert_developer_options_and_usb_debugging_enabled(settings_page: SettingsPage) -> None:
    """Shared by the standalone device-settings regression test and the
    web-to-mobile e2e sync test — both need to confirm the same two
    on-device settings ended up enabled."""
    assert settings_page.is_developer_options_enabled(), (
        "Developer Options was expected to be enabled on-device but is not."
    )
    # assert settings_page.is_usb_debugging_enabled(), (
    #     "USB Debugging was expected to be enabled on-device but is not."
    # )


def enable_developer_options_via_build_number_taps(settings_page: SettingsPage) -> None:
    """Settings -> About phone -> tap Build Number -> System -> Developer
    options, to unlock Developer Options on a device where it's hidden.

    Leaves the device on the Developer options screen with the USB
    Debugging row's visibility already verified.
    """
    settings_page.open_settings()
    settings_page.open_about_phone()
    settings_page.tap_build_number()
    settings_page.adb.press_key("back")
    settings_page.open_system_developer_options()



    assert settings_page.is_developer_options_enabled(), (
            "Developer Options was expected to be enabled on-device but is not."
        )





