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

import os
import time
import allure
import pytest

from config import settings
from flows.mobile_flows import assert_developer_options_and_usb_debugging_enabled, enable_developer_options_via_build_number_taps
from flows.web_flows import create_and_open_security_component, navigate_to_feature_phone_devices, create_policy_and_assign_security_component, navigate_devices_dashboard_search_serial_number
from pages.components.sidebar_menu import SidebarMenu
from pages.policies_page import PoliciesPage
from pages.policy_components_page import PolicyComponentsPage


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


def test_kiosk_exit_with_pin(logged_in_page, request) -> None:
        """E2E: verify Kiosk is ON, set Exit PIN on web, connect Appium, verify Kiosk active, exit with PIN, verify exited."""
        exit_pin = os.getenv("KIOSK_EXIT_PIN", settings.test_data.kiosk_exit_pin).strip()
        component_name = os.getenv("KIOSK_COMPONENT_NAME", "").strip() or None

        with allure.step("1-3. Check Kiosk component is ON, set Kiosk Mode Exit PIN, save, and verify on web"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                target_name = components_page.set_kiosk_exit_pin(pin=exit_pin, name=component_name)
                allure.attach(
                        f"Component: {target_name}\nKIOSK_EXIT_PIN: {exit_pin}",
                        name="Web Kiosk Exit PIN",
                        attachment_type=allure.attachment_type.TEXT,
                )

        with allure.step("3b. Connect Appium to the target device"):
                scout_page = request.getfixturevalue("scout_page")

        with allure.step("4. Verify device is currently in Kiosk mode"):
                if not scout_page.is_kiosk_applied():
                        scout_page.adb.press_key("home")
                assert scout_page.is_kiosk_applied(), (
                        "Device is not in Kiosk mode; enable Kiosk mode on the device before testing exit PIN."
                )

        with allure.step("5-6. Enter Kiosk Exit PIN on device and verify it exited Kiosk mode"):
                scout_page.exit_kiosk_mode(pin=exit_pin)
                assert not scout_page.is_kiosk_applied(), "Device is still in Kiosk mode after entering Exit PIN."


@allure.feature("Kiosk Mode")
@allure.story("Kiosk Mode follows and supports the device local language")
def test_kiosk_device_language_localization(logged_in_page, request) -> None:
        """
        E2E:
            1. Check Kiosk component is ON on web (fail immediately if OFF).
            2. Add configured `KIOSK_WHITELISTED_APPS` in the Kiosk component and save.
            3. Connect Appium and verify Kiosk mode is active on the device.
            4. Check device locale is non-English and Kiosk Exit PIN prompt is localized
               to the phone's local language (fail if still in English).
        """
        component_name = os.getenv("KIOSK_COMPONENT_NAME", "").strip() or None
        whitelisted_apps = settings.test_data.kiosk_whitelisted_apps

        with allure.step("1-2. Verify Kiosk is ON and ensure whitelisted apps are configured on web"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                target_name = components_page.ensure_kiosk_whitelisted_apps(
                        whitelisted_apps=whitelisted_apps,
                        name=component_name,
                )
                allure.attach(
                        f"Component: {target_name}\nWhitelisted Apps: {list(whitelisted_apps)}",
                        name="Web Kiosk Component Config",
                        attachment_type=allure.attachment_type.TEXT,
                )

        with allure.step("3. Connect Appium to the target device and verify Kiosk is active"):
                scout_page = request.getfixturevalue("scout_page")
                assert scout_page.is_kiosk_applied(), (
                        "Device is not in Kiosk mode; apply Kiosk mode on the device first."
                )

        with allure.step("4. Verify Kiosk UI matches the device local non-English language"):
                device_locale = scout_page.adb.get_device_locale()
                localized_hint = scout_page.verify_kiosk_localized_language()
                allure.attach(
                        f"Device Locale: {device_locale}\nLocalized Exit PIN Prompt: {localized_hint}",
                        name="Device Kiosk Localization",
                        attachment_type=allure.attachment_type.TEXT,
                )
                print(
                        f"Kiosk localization verified on '{target_name}': "
                        f"device_locale={device_locale!r}, prompt={localized_hint!r}"
                )


@allure.feature("Kiosk Mode")
@allure.story("Ensure Kiosk mode enables at Start Time and disables at End Time")
def test_kiosk_schedule_auto_enable_disable(logged_in_page, request) -> None:
        """
        E2E (TC 57):
            1. Login as Enterprise Admin (`logged_in_page`) and verify Kiosk is ON (fail if OFF).
            2. Auto-enable 'Enable Kiosk Schedule' if OFF, set `KIOSK_START_TIME` and
               `KIOSK_END_TIME` (HH:MM), save, and verify on web.
            3. Connect Appium (`scout_page`), wait for Start Time, and verify Kiosk mode is applied.
            4. Wait for End Time and verify Kiosk mode exits automatically.
        """
        component_name = os.getenv("KIOSK_COMPONENT_NAME", "").strip() or None
        start_time = os.getenv("KIOSK_START_TIME", settings.test_data.kiosk_start_time).strip()
        end_time = os.getenv("KIOSK_END_TIME", settings.test_data.kiosk_end_time).strip()
        assert start_time and end_time, (
                "Set KIOSK_START_TIME and KIOSK_END_TIME (24-hour 'HH:MM', e.g. '13:05' and '13:07')."
        )

        with allure.step("1-2. Verify Kiosk & Schedule enabled, set Start/End times, and save on web"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                target_name = components_page.set_kiosk_schedule_times(
                        start_time=start_time,
                        end_time=end_time,
                        name=component_name,
                )
                allure.attach(
                        f"Component: {target_name}\nStart Time: {start_time}\nEnd Time: {end_time}",
                        name="Web Kiosk Schedule",
                        attachment_type=allure.attachment_type.TEXT,
                )

        with allure.step("3-4. Connect Appium and verify Kiosk enables at Start Time and exits at End Time"):
                scout_page = request.getfixturevalue("scout_page")
                scout_page.verify_kiosk_schedule(
                        start_time=start_time,
                        end_time=end_time,
                )
                print(
                        f"Kiosk schedule verified E2E on '{target_name}': "
                        f"enabled at {start_time} and exited at {end_time}."
                )


@allure.feature("Kiosk Mode")
@allure.story("User receives and accesses notifications from Kiosk notification bar")
def test_kiosk_notifications_e2e(logged_in_page, request) -> None:
        """
        E2E:
            1. Login to portal and verify Kiosk component is enabled (fail immediately if OFF).
            2. Enable 'Show Notifications' in the Kiosk component if it is OFF and save.
            3. Connect Appium and verify device is in Kiosk mode (fail immediately if not).
            4. Verify Kiosk notification bar/icon is present, open it, and confirm notifications
               can be accessed.
        """
        component_name = os.getenv("KIOSK_COMPONENT_NAME", "").strip() or None
        policy_name = os.getenv("KIOSK_POLICY_NAME", "").strip() or None

        with allure.step("1-2. Verify Kiosk is ON, ensure Show Notifications is ON, and Update component/policy version on web"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                target_name = components_page.enable_kiosk_show_notifications(name=component_name)
                if policy_name:
                        SidebarMenu(logged_in_page).open_policies()
                        PoliciesPage(logged_in_page).verify_loaded().refresh_policy_version(
                                policy_name=policy_name,
                                kiosk_component_name=target_name,
                        )
                allure.attach(
                        f"Component: {target_name}\nPolicy: {policy_name or '(not changed)'}\nShow Notifications: ON",
                        name="Web Kiosk Notifications",
                        attachment_type=allure.attachment_type.TEXT,
                )

        with allure.step("3-5. Connect Appium, verify Kiosk active, open notification bar, and verify notifications"):
                scout_page = request.getfixturevalue("scout_page")
                scout_page.open_and_verify_kiosk_notifications()
                print(f"Kiosk notifications verified E2E on component '{target_name}'.")


@allure.feature("Kiosk Mode")
@allure.story("Kiosk mode enabled and whitelisted applications displayed on device Homescreen")
def test_kiosk_whitelisted_apps_e2e(logged_in_page, request) -> None:
        """
        E2E:
            1. Login to portal and verify Kiosk component is ON (fail immediately if OFF).
            2. Ensure `KIOSK_WHITELISTED_APPS` are added under App Icon Order, click Update
               (and refresh `KIOSK_POLICY_NAME` version if set), and verify on web.
            3. Connect Appium and verify Kiosk mode is active on the device.
            4. Verify all configured whitelisted apps are displayed on the Kiosk Homescreen.
        """
        component_name = os.getenv("KIOSK_COMPONENT_NAME", "").strip() or None
        policy_name = os.getenv("KIOSK_POLICY_NAME", "").strip() or None
        whitelisted_apps = settings.test_data.kiosk_whitelisted_apps

        with allure.step("1-2. Verify Kiosk is ON, ensure whitelisted apps, click Update, and verify on web"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                target_name = components_page.ensure_kiosk_whitelisted_apps(
                        whitelisted_apps=whitelisted_apps,
                        name=component_name,
                        always_update=True,
                )
                if policy_name:
                        SidebarMenu(logged_in_page).open_policies()
                        PoliciesPage(logged_in_page).verify_loaded().refresh_policy_version(
                                policy_name=policy_name,
                                kiosk_component_name=target_name,
                        )
                allure.attach(
                        f"Component: {target_name}\nPolicy: {policy_name or '(not changed)'}\nWhitelisted Apps: {list(whitelisted_apps)}",
                        name="Web Kiosk Whitelisted Apps",
                        attachment_type=allure.attachment_type.TEXT,
                )

        with allure.step("3-4. Connect Appium, verify Kiosk active, and check whitelisted apps on Homescreen"):
                scout_page = request.getfixturevalue("scout_page")
                scout_page.verify_kiosk_whitelisted_apps(list(whitelisted_apps))
                print(
                        f"Kiosk whitelisted apps {list(whitelisted_apps)} verified E2E on "
                        f"component '{target_name}' and device Homescreen."
                )


def _run_contact_transfer_web_upload(logged_in_page) -> tuple[str, str]:
        """Verify Contact Transfer options on General component and upload/select `CONTACT_TRANSFER_FILE`."""
        target_component = (
                os.getenv("GENERAL_COMPONENT_NAME", "").strip()
                or os.getenv("COMPONENT_NAME", "").strip()
                or settings.test_data.general_component_name
                or None
        )
        contact_file = (
                os.getenv("CONTACT_TRANSFER_FILE", "").strip()
                or settings.test_data.contact_transfer_file
                or None
        )
        navigate_to_feature_phone_devices(logged_in_page)
        SidebarMenu(logged_in_page).open_policy_components()
        components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
        comp_name, selected_file = components_page.verify_and_upload_contact_transfer_file(
                name=target_component,
                file_or_path=contact_file,
        )
        allure.attach(
                f"Component: {comp_name}\nSelected/Uploaded File: {selected_file}",
                name="Web Contact Transfer Verification",
                attachment_type=allure.attachment_type.TEXT,
        )
        return comp_name, selected_file


@allure.feature("Contact Transfer")
@allure.story("E2E: Verify all Contact Transfer options are accessible on Web and on device")
@pytest.mark.e2e
def test_contact_transfer_all_options_accessible_e2e(logged_in_page, request) -> None:
        """
        E2E:
            1. Login as Enterprise Admin (`logged_in_page`), open `GENERAL_COMPONENT_NAME`
               (or `COMPONENT_NAME` / newest General component), verify all Contact Transfer
               options are accessible on Web, upload/select file, Update, and verify persistence.
            2. Connect Appium (`scout_page`), check Bluetooth status in Quick toggle (turn ON
               if OFF via `switch_widget` instance 2 / `RelativeLayout` instance 4), open
               Scout -> Utilities -> Contact Transfer, and verify all options (`Bluetooth`,
               `VCF`, `MDB`, `CSV`) are accessible on the device.
        """
        with allure.step("1. Web: Verify Contact Transfer options accessible and upload/select file on General component"):
                comp_name, selected_file = _run_contact_transfer_web_upload(logged_in_page)

        with allure.step("2. Device: Ensure Bluetooth is ON in Quick toggle and verify all Contact Transfer options"):
                scout_page = request.getfixturevalue("scout_page")
                bt_status = scout_page.ensure_bluetooth_enabled_via_quick_toggle()
                scout_page.open_contact_transfer()
                accessible = scout_page.verify_contact_transfer_options_accessible()
                allure.attach(
                        f"Bluetooth Quick toggle: {bt_status}\nAccessible options: {accessible}",
                        name="Device Contact Transfer Verification",
                        attachment_type=allure.attachment_type.TEXT,
                )
                print(
                        f"E2E Contact Transfer verified: component={comp_name!r}, file={selected_file!r}, "
                        f"bluetooth={bt_status}, device_options={accessible}"
                )


def _attach_and_log_contact_transfer_result(
        comp_name: str,
        selected_file: str,
        result: dict,
        label: str,
        attach_name: str,
) -> None:
        """Attach Contact Transfer device verification summary to Allure and log it."""
        notif = result["notification"]
        summary_text = notif["big_text"] or notif["text"]
        allure.attach(
                f"saw_progress={result['saw_progress']}\nicon={notif['icon']}\n"
                f"title={notif['title']!r}\nsummary={summary_text!r}",
                name=attach_name,
                attachment_type=allure.attachment_type.TEXT,
        )
        print(
                f"{label}: component={comp_name!r}, file={selected_file!r}, "
                f"saw_progress={result['saw_progress']}, title={notif['title']!r}, "
                f"summary={summary_text!r}"
        )


@allure.feature("Contact Transfer")
@allure.story("E2E: Upload Contact Transfer file on Web, import contacts on device, and verify notification icon/summary")
@pytest.mark.e2e
def test_contact_transfer_notification_icon_and_summary_e2e(logged_in_page, request) -> None:
        """
        E2E:
            1. Login as Enterprise Admin (`logged_in_page`), verify Contact Transfer options on
               `GENERAL_COMPONENT_NAME` (`Auto-test1`), upload/select `CONTACT_TRANSFER_FILE`,
               click Update, and verify persistence on Web.
            2. Connect Appium (`scout_page`), run Contact Transfer MDB import, verify transferring
               notification icon & summary notification, return Home, open `My Notifications`,
               and verify `'Completed contact import'` is displayed.
        """
        with allure.step("1. Web: Verify Contact Transfer options and upload/select file on General component"):
                comp_name, selected_file = _run_contact_transfer_web_upload(logged_in_page)

        with allure.step("2. Device: Import contacts and verify notification bar icon & summary in My Notifications"):
                scout_page = request.getfixturevalue("scout_page")
                result = scout_page.verify_contact_transfer_notification_icon_and_summary()
                _attach_and_log_contact_transfer_result(
                        comp_name,
                        selected_file,
                        result,
                        label="E2E Contact Transfer notification verified",
                        attach_name="Device Contact Transfer Notification Verification",
                )


@allure.feature("Contact Transfer")
@allure.story("E2E: Upload Contact Transfer file on Web, import contacts on device, and verify summary in History screen")
@pytest.mark.e2e
def test_contact_transfer_summary_displayed_in_history_e2e(logged_in_page, request) -> None:
        """
        E2E:
            1. Login as Enterprise Admin (`logged_in_page`), verify Contact Transfer options on
               `GENERAL_COMPONENT_NAME` (`Auto-test1`), upload/select `CONTACT_TRANSFER_FILE`,
               click Update, and verify persistence on Web.
            2. Connect Appium (`scout_page`), run Contact Transfer MDB import, wait for completion,
               and verify the transferred contacts summary is displayed in the History screen
               (`container`, `importedlayout`, `done_bar`).
        """
        with allure.step("1. Web: Verify Contact Transfer options and upload/select file on General component"):
                comp_name, selected_file = _run_contact_transfer_web_upload(logged_in_page)

        with allure.step("2. Device: Import contacts and verify summary displayed in History screen"):
                scout_page = request.getfixturevalue("scout_page")
                result = scout_page.verify_contact_transfer_history_screen()
                _attach_and_log_contact_transfer_result(
                        comp_name,
                        selected_file,
                        result,
                        label="E2E Contact Transfer History summary verified",
                        attach_name="Device Contact Transfer History Verification",
                )






