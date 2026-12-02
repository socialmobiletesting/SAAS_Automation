import os
import time

import allure
import pytest

from config import settings
from flows.mobile_flows import enable_developer_options_via_build_number_taps


@allure.feature("Device Settings")
@allure.story("Developer Options / USB Debugging state on-device")
# @pytest.mark.mobile
def test_developer_options_enabled_on_device(settings_page):
    """Standalone mobile check: confirms Developer Options is enabled on a
    connected device, independent of any web push. Skips automatically
    (via the `mobile_driver` fixture) when no device/Appium server is
    configured — see mobile/driver_factory.py and mobile/capabilities/."""
    assert settings_page.is_developer_options_enabled()



# @pytest.mark.mobile
def test_scout_app_launches(scout_page):
    policy_name = settings.test_data.web_test_policy_name

    scout_page.open_scout()
    scout_page.device_sync()
    scout_page.navigate_to_scout_menu("support")
    scout_page.policy_name_check(policy_name)

# @pytest.mark.mobile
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

@pytest.mark.mobile
def test_verify_the_applications_listed_under_the_particulate_tabs(scout_page):
    
    """
    Test Steps:
            1. Launch the application and respective tabs.
    Expected Results:
            The apps should be listed as per the following tab-wise and No crash is observed
            Setup- Safe Guard, App Updater, Kiosk mode, MDM Helper
            Utilities- Contact Transfer, Sonim BLE Connect, Call Screening, Stealth mode, Device settings
            Support- Remote Support, Nexa Care, Warranty Registration, Device information, Scout Information, Support Contact
    """

    # with allure.step("verify_the_applications_listed_under_the_particulate_tabs"):
    scout_page.open_scout()
    scout_page.navigate_to_scout_menu("setup")
    scout_page.scout_setup_safeguard_option_available()
    scout_page.scout_setup_appupdater_option_available()
    scout_page.scout_setup_kiosk_option_available()
    scout_page.scout_setup_mdmhelper_option_available()

    scout_page.navigate_to_scout_menu("utilities")
    scout_page.scout_utilities_contacttransfer_option_available()
    scout_page.scout_utilities_nexableconnect_option_available()
    scout_page.scout_utilities_callscreening_option_available()
    scout_page.scout_utilities_stealthmode_option_available()
    scout_page.scout_utilities_devicesettings_option_available()
    scout_page.scout_utilities_repeatnotifications_option_available()
    scout_page.scout_utilities_usbcconnect_option_available()

    scout_page.navigate_to_scout_menu("support")
    scout_page.scout_support_remotesupport_option_available()
    scout_page.scout_support_nexacare_option_available()
    scout_page.scout_support_warranty_registration_option_available()
    scout_page.scout_support_srlc_option_available()
    scout_page.scout_support_deviceinformation_option_available()
    scout_page.scout_support_scoutinformation_option_available()
    scout_page.scout_support_supportcontact_option_available()

@allure.feature("Policy sync with DUT")
@allure.story("Validate AppUpdater timestamp when no update is available")
@pytest.mark.e2e
def test_app_updater_no_update_refreshes_last_checked(scout_page):
    """
    Test Steps:
        1. Open Scout and navigate to Setup.
        2. Open App Updater.
        3. Save the last checked timestamp and tap Check for Updates.
        4. Wait for the check to complete.
        5. When no update is available, confirm the timestamp advanced.

    Expected Results:
        The refreshed last checked timestamp is later than the previous one.
    """
    with allure.step("Open App Updater and record the previous check time"):
        scout_page.open_scout()
        scout_page.navigate_to_scout_menu("setup")
        scout_page.open_scout_appupdater()
        previous_timestamp = scout_page.scout_appupdater_last_checked_time()
        print(f"Last update before check: {previous_timestamp:%Y-%m-%d %H:%M:%S}")

    with allure.step("Check for updates and wait for the refreshed timestamp"):
        scout_page.scout_appupdater_check_for_updates()
        refreshed_timestamp = scout_page.wait_for_scout_appupdater_check(previous_timestamp)

    if scout_page.scout_appupdater_update_available():
        print("An update is available; this test will not download or install it.")
        pytest.skip("Update-available flow is intentionally not automated.")

    assert refreshed_timestamp > previous_timestamp, (
        f"Expected refreshed timestamp {refreshed_timestamp} to be later than "
        f"previous timestamp {previous_timestamp}"
    )
    print("No update available.")
    print(f"Last update timestamp refreshed: {refreshed_timestamp:%Y-%m-%d %H:%M:%S}")


@allure.feature("Kiosk Mode")
@allure.story("Verify whether Kiosk mode is applied on the device")
@pytest.mark.mobile
def test_kiosk_mode_applied_on_device(scout_page):
    """Verify on-device whether Kiosk mode is applied using the Kiosk parent layout."""
    with allure.step("Check if Kiosk mode is applied on the device"):
        in_kiosk = scout_page.is_kiosk_applied()
        print("Device is in Kiosk mode." if in_kiosk else "Device is not in Kiosk mode.")

    assert in_kiosk, "Device is not in Kiosk mode"


@allure.feature("Kiosk Mode")
@allure.story("Verify Kiosk mode is enabled and whitelisted apps are displayed on Homescreen")
@pytest.mark.mobile
def test_kiosk_whitelisted_apps_displayed_on_homescreen(scout_page):
    """Verify Kiosk mode is active and whitelisted apps appear on the homescreen."""
    expected_apps = list(settings.test_data.kiosk_whitelisted_apps)

    with allure.step(f"Verify Kiosk mode and whitelisted apps on homescreen: {expected_apps}"):
        scout_page.verify_kiosk_whitelisted_apps(expected_apps)
        print(f"Kiosk mode is enabled and whitelisted apps are displayed: {expected_apps}")


@allure.feature("Kiosk Mode")
@allure.story("Verify Kiosk notification icon is visible and opens notifications")
@pytest.mark.mobile
def test_kiosk_notification_opens_on_device(scout_page):
    """Verify Kiosk mode is enabled, notification icon is present, and tapping it opens notifications."""
    with allure.step("Check Kiosk mode, tap notification icon, and verify notifications open"):
        scout_page.open_and_verify_kiosk_notifications()
        print("Kiosk notification icon clicked and notification panel verified.")


@allure.feature("Kiosk Mode")
@allure.story("Verify Kiosk Schedule Settings applies at Start Time and exits at End Time")
@pytest.mark.mobile
def test_kiosk_schedule_start_and_end_time(scout_page):
    """Wait for the scheduled Start Time and End Time on the device clock and verify Kiosk enters and exits."""
    start_time = settings.test_data.kiosk_start_time
    end_time = settings.test_data.kiosk_end_time
    assert start_time and end_time, (
        "Set KIOSK_START_TIME and KIOSK_END_TIME (e.g. '15:35' and '15:37') before running this test."
    )

    expected_apps = list(settings.test_data.kiosk_whitelisted_apps) if os.getenv("KIOSK_WHITELISTED_APPS") else None

    with allure.step(f"Verify Kiosk schedule Start Time={start_time}, End Time={end_time}"):
        scout_page.verify_kiosk_schedule(start_time, end_time, expected_apps=expected_apps)
        print(f"Kiosk applied at {start_time} and exited at {end_time}.")


@allure.feature("Kiosk Mode")
@allure.story("User should be able to exit from Kiosk mode using PIN")
@pytest.mark.mobile
def test_exit_kiosk_mode_with_pin(scout_page):
    """Tap Exit Kiosk Mode, enter PIN 1234, submit, and confirm device exits Kiosk mode."""
    with allure.step("Exit Kiosk mode using PIN 1234 and verify Kiosk is exited"):
        scout_page.exit_kiosk_mode(pin="1234")
        print("Exited Kiosk mode successfully.")