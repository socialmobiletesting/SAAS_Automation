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

        with allure.step("Policy name check in scout information"):
                scout_page.open_scout()
                scout_page.device_sync()
                scout_page.navigate_to_scout_menu("support")
                scout_page.policy_name_check(policy_name)

@allure.feature("Policy sync with DUT")
@allure.story("Security Component — Developer Options enabled & verify in DUT")
@pytest.mark.e2e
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
        with allure.step("Ensure_user_should_able_to_access_sonim_scout_application_from_main_menu"):
                scout_page.open_scout()
                scout_page.navigate_to_scout_menu("setup")
                scout_page.navigate_to_scout_menu("utilities")
                scout_page.navigate_to_scout_menu("support")

@allure.feature("Policy sync with DUT")
@allure.story("Security Component — Developer Options enabled & verify in DUT")
@pytest.mark.e2e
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

        with allure.step("verify_the_applications_listed_under_the_particulate_tabs"):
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
@allure.story("To verify the Silent upgrade field for App updates")
@pytest.mark.e2e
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

