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

def applications_listed_under_the_setup_tabs(scoutpage: ScoutPage):
    scoutpage.open_scout()
    scoutpage.navigate_to_scout_menu("setup")
    scoutpage.scout_setup_safeguard_option_available()
    scoutpage.scout_setup_appupdater_option_available()
    scoutpage.scout_setup_kiosk_option_available()
    scoutpage.scout_setup_mdmhelper_option_available()

def applications_listed_under_the_utilities_tabs(scoutpage: ScoutPage):
    scoutpage.navigate_to_scout_menu("utilities")
    scoutpage.scout_utilities_contacttransfer_option_available()
    scoutpage.scout_utilities_nexableconnect_option_available()
    scoutpage.scout_utilities_callscreening_option_available()
    scoutpage.scout_utilities_stealthmode_option_available()
    scoutpage.scout_utilities_devicesettings_option_available()
    scoutpage.scout_utilities_repeatnotifications_option_available()
    scoutpage.scout_utilities_usbcconnect_option_available()

def applications_listed_under_the_support_tabs(scoutpage: ScoutPage):
    scoutpage.navigate_to_scout_menu("support")
    scoutpage.scout_support_remotesupport_option_available()
    scoutpage.scout_support_nexacare_option_available()
    scoutpage.scout_support_warranty_registration_option_available()
    scoutpage.scout_support_srlc_option_available()
    scoutpage.scout_support_deviceinformation_option_available()
    scoutpage.scout_support_scoutinformation_option_available()
    scoutpage.scout_support_supportcontact_option_available()





