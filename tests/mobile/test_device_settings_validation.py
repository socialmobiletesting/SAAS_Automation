import time
import allure
import pytest

from config import settings
from flows.mobile_flows import assert_developer_options_and_usb_debugging_enabled, enable_developer_options_via_build_number_taps, applications_listed_under_the_setup_tabs, applications_listed_under_the_utilities_tabs, applications_listed_under_the_support_tabs
from flows.web_flows import create_and_open_security_component, navigate_to_feature_phone_devices, create_policy_and_assign_security_component, navigate_devices_dashboard_search_serial_number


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
    applications_listed_under_the_setup_tabs()
    applications_listed_under_the_utilities_tabs()
    applications_listed_under_the_support_tabs()  


@pytest.mark.mobile
def test_to_verify_the_silent_upgrade_field_for_app_updates(scout_page):
        """
        Test Steps:
                1.In the XP3/XP5S device,Go to SCOUT >>APP updater ->Click on App Updates -"Check for Updates" and install/upgrade it

        Expected Results:
                1.The App should upgrade silently in the device
        """

        # with allure.step("push package from server"):
        #         pass

        with allure.step("The App should upgrade silently in the device"):
                scout_page.open_scout()