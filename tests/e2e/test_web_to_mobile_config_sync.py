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
from datetime import timedelta
import allure
import pytest

from config import settings
from mobile.adb_helpers import AdbClient, get_connected_device_id
from flows.mobile_flows import assert_developer_options_and_usb_debugging_enabled, enable_developer_options_via_build_number_taps
from flows.web_flows import create_and_open_security_component, navigate_to_feature_phone_devices, create_policy_and_assign_security_component, navigate_devices_dashboard_search_serial_number, open_policy_applications_for_edit
from pages.components.sidebar_menu import SidebarMenu
from pages.policies_page import PoliciesPage
from pages.components.policy_components_page import PolicyComponentsPage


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


def _sync_kiosk_policy_with_device(
        logged_in_page,
        request,
        *,
        target_name: str,
        policy_name: str,
        sync_timeout_s: int,
        poll_interval_s: int,
        attachment_text: str,
        attachment_name: str,
) -> tuple[object, str, str, str]:
        """Update Policy on Web, verify Kiosk component attachment, and wait for SCOUT version sync."""
        SidebarMenu(logged_in_page).open_policies()
        policies_page = PoliciesPage(logged_in_page).verify_loaded()
        policies_page.refresh_policy_version(
                policy_name=policy_name,
                kiosk_component_name=target_name,
        )
        policies_page.verify_kiosk_component_attached(policy_name, target_name)
        SidebarMenu(logged_in_page).open_policies()
        policies_page = PoliciesPage(logged_in_page).verify_loaded()
        web_version = policies_page.get_policy_version(policy_name)
        allure.attach(
                f"Component: {target_name}\nPolicy: {policy_name}\nWeb Version: {web_version}\n{attachment_text}",
                name=attachment_name,
                attachment_type=allure.attachment_type.TEXT,
        )

        with allure.step("3. Device: Wait up to 3 min (poll 10s) for SCOUT Information Policy Name & Version match"):
                scout_page = request.getfixturevalue("scout_page")
                synced_name, synced_version = scout_page.wait_and_verify_policy_version_synced(
                        expected_policy_name=policy_name,
                        expected_policy_version=web_version,
                        timeout_s=sync_timeout_s,
                        poll_interval_s=poll_interval_s,
                )
        return scout_page, web_version, synced_name, synced_version


def _sync_policy_and_exit_kiosk_e2e(
        logged_in_page,
        request,
        *,
        target_name: str,
        policy_name: str,
        exit_pin: str,
        sync_timeout_s: int,
        poll_interval_s: int,
        pin_label: str,
) -> tuple[str, str, str, bool]:
        """Update Policy on Web, wait for SCOUT Information version sync, verify Kiosk, and exit with `exit_pin`."""
        scout_page, web_version, synced_name, synced_version = _sync_kiosk_policy_with_device(
                logged_in_page,
                request,
                target_name=target_name,
                policy_name=policy_name,
                sync_timeout_s=sync_timeout_s,
                poll_interval_s=poll_interval_s,
                attachment_text=f"{pin_label}: {exit_pin}",
                attachment_name="Web Kiosk Exit PIN & Policy Version",
        )

        with allure.step("4-5. Device: Verify Kiosk applied, enter Exit PIN, and verify Kiosk exited to main screen"):
                in_kiosk = scout_page.verify_kiosk_mode_applied_after_sync()
                scout_page.exit_kiosk_mode(pin=exit_pin)
                assert not scout_page.is_kiosk_applied(), "Device is still in Kiosk mode after entering Exit PIN."
                assert scout_page.is_main_home_screen_displayed(), (
                        "Device did not return to the main home screen after exiting Kiosk mode."
                )

        return web_version, synced_name, synced_version, in_kiosk


@allure.feature("Kiosk Mode")
@allure.story("TC-59 E2E: Check/set default Exit PIN (1234) on Web, sync Version on SCOUT Information, verify Kiosk applied, and exit with 1234 on device")
@pytest.mark.e2e
def test_kiosk_exit_with_pin(logged_in_page, request) -> None:
        """
        E2E (TC 59):
            1. Web: Login, open `KIOSK_COMPONENT_NAME` (e.g. `dev-kiosk-1`), check current Exit PIN,
               enable Kiosk if OFF, set default Exit PIN (`KIOSK_DEFAULT_PIN` / `KIOSK_EXIT_PIN`, default `'1234'`),
               save, and verify persistence.
            2. Web: Update `POLICY_NAME` (`dev` by default) and read Web Policy Version (`th:nth-child(3)`).
            3. Device: Poll `SCOUT Information` every 10s (up to 3 min) until Policy Name & Version match Web.
            4. Device: Verify Kiosk mode is applied on the device.
            5. Device: Exit Kiosk mode using default PIN (`1234`) and confirm Kiosk exited to main home screen.
        """
        exit_pin = (
                os.getenv("KIOSK_DEFAULT_PIN", "").strip()
                or os.getenv("KIOSK_EXIT_PIN", settings.test_data.kiosk_default_pin).strip()
                or "1234"
        )
        component_name = os.getenv("KIOSK_COMPONENT_NAME", "").strip() or None
        policy_name = (
                os.getenv("POLICY_NAME", "").strip()
                or os.getenv("KIOSK_POLICY_NAME", "").strip()
                or "dev"
        )
        sync_timeout_s = int(os.getenv("KIOSK_SYNC_TIMEOUT_S", "180"))
        poll_interval_s = int(os.getenv("KIOSK_SYNC_POLL_INTERVAL_S", "10"))

        with allure.step("1-2. Web: Check current Exit PIN, ensure Kiosk ON with default PIN (1234), and verify"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                target_name, old_pin, saved_pin = components_page.set_default_kiosk_exit_pin(
                        pin=exit_pin,
                        name=component_name,
                        enable_kiosk_if_off=True,
                        whitelisted_apps=settings.test_data.kiosk_whitelisted_apps,
                        disable_schedule_if_on=True,
                )
                if old_pin == saved_pin:
                        print(f"Web Kiosk Exit PIN on {target_name!r} was already default {saved_pin!r}.")
                else:
                        print(f"Web Kiosk Exit PIN on {target_name!r} updated to default: {old_pin!r} -> {saved_pin!r}")

        web_version, synced_name, synced_version, in_kiosk = _sync_policy_and_exit_kiosk_e2e(
                logged_in_page,
                request,
                target_name=target_name,
                policy_name=policy_name,
                exit_pin=saved_pin,
                sync_timeout_s=sync_timeout_s,
                poll_interval_s=poll_interval_s,
                pin_label="Default Exit PIN",
        )
        print(
                f"E2E Kiosk Default Exit PIN PASSED: component={target_name!r}, policy={synced_name!r}, "
                f"web_version={web_version!r}, device_version={synced_version!r}, "
                f"was_in_kiosk={in_kiosk}, pin_change={old_pin!r}->{saved_pin!r}"
        )


@allure.feature("Kiosk Mode")
@allure.story("TC-58 E2E: Enable Kiosk if OFF, change to a random Exit PIN on Web, sync Policy Version on SCOUT Information, verify Kiosk applied, and exit with that PIN on device")
@pytest.mark.e2e
def test_kiosk_exit_with_random_pin(logged_in_page, request) -> None:
        """
        E2E (TC 58):
            1. Web: Open `KIOSK_COMPONENT_NAME` (e.g. `dev-kiosk-1`), enable Kiosk if OFF,
               change Kiosk Exit PIN to a new random 4-digit PIN != current PIN, save, and verify.
            2. Web: Update `POLICY_NAME` (`dev` by default) and read Web Policy Version (`th:nth-child(3)`).
            3. Device: Poll `SCOUT Information` every 10s (up to 3 min) until Policy Name & Version match Web.
            4. Device: Verify Kiosk mode is applied on the device.
            5. Device: Enter the generated random Exit PIN and confirm Kiosk exited to main home screen.
        """
        component_name = os.getenv("KIOSK_COMPONENT_NAME", "").strip() or None
        policy_name = (
                os.getenv("POLICY_NAME", "").strip()
                or os.getenv("KIOSK_POLICY_NAME", "").strip()
                or "dev"
        )
        sync_timeout_s = int(os.getenv("KIOSK_SYNC_TIMEOUT_S", "180"))
        poll_interval_s = int(os.getenv("KIOSK_SYNC_POLL_INTERVAL_S", "10"))

        with allure.step("1-2. Web: Enable Kiosk if OFF, set random Exit PIN, update Policy, and read Policy Version"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                target_name, old_pin, new_pin = components_page.set_random_kiosk_exit_pin(
                        name=component_name,
                        enable_kiosk_if_off=True,
                        whitelisted_apps=settings.test_data.kiosk_whitelisted_apps,
                        disable_schedule_if_on=True,
                )
                print(
                        f"Web Kiosk Exit PIN changed randomly on {target_name!r}: {old_pin!r} -> {new_pin!r}"
                )

        web_version, synced_name, synced_version, in_kiosk = _sync_policy_and_exit_kiosk_e2e(
                logged_in_page,
                request,
                target_name=target_name,
                policy_name=policy_name,
                exit_pin=new_pin,
                sync_timeout_s=sync_timeout_s,
                poll_interval_s=poll_interval_s,
                pin_label="Random Exit PIN",
        )
        print(
                f"E2E Kiosk Random Exit PIN PASSED: component={target_name!r}, policy={synced_name!r}, "
                f"web_version={web_version!r}, device_version={synced_version!r}, "
                f"was_in_kiosk={in_kiosk}, pin_change={old_pin!r}->{new_pin!r}"
        )


@allure.feature("Kiosk Mode")
@allure.story("TC-60 E2E: Ensure Kiosk with Settings app, switch device language via Settings -> System -> Languages, and verify Kiosk UI is localized")
@pytest.mark.e2e
def test_kiosk_device_language_localization(logged_in_page, request) -> None:
        """
        E2E (TC 60):
            1. Web: Open `KIOSK_COMPONENT_NAME` (e.g. `dev-kiosk-1`), enable Kiosk if OFF, ensure
               `Settings` (and configured `KIOSK_WHITELISTED_APPS`) is whitelisted, and save.
            2. Web: Update `POLICY_NAME` (`dev` by default) and read Web Policy Version.
            3. Device: Wait for `SCOUT Information` Policy Name & Version match Web, then confirm Kiosk is active.
            4. Device: From Kiosk, open `Settings` -> `System` -> `Language & region` (RelativeLayout 0) ->
               `System Languages` (RelativeLayout 1) -> select 2nd language (non-English) -> OK -> return to Kiosk.
            5. Device: Verify device locale is non-English and all Exit Kiosk `RelativeLayout` texts are localized.
        """
        component_name = os.getenv("KIOSK_COMPONENT_NAME", "").strip() or None
        policy_name = (
                os.getenv("POLICY_NAME", "").strip()
                or os.getenv("KIOSK_POLICY_NAME", "").strip()
                or "dev"
        )
        pin = (
                os.getenv("KIOSK_EXIT_PIN", "").strip()
                or os.getenv("KIOSK_DEFAULT_PIN", settings.test_data.kiosk_default_pin).strip()
                or "1234"
        )
        whitelisted_apps = list(settings.test_data.kiosk_whitelisted_apps)
        if not any(app.strip().casefold() in {"settings", "com.android.settings"} for app in whitelisted_apps):
                whitelisted_apps.append("Settings")
        sync_timeout_s = int(os.getenv("KIOSK_SYNC_TIMEOUT_S", "180"))
        poll_interval_s = int(os.getenv("KIOSK_SYNC_POLL_INTERVAL_S", "10"))
        restore_english = os.getenv("KIOSK_RESTORE_ENGLISH", "").strip().lower() in {"1", "true", "yes"}

        with allure.step("1-2. Web: Ensure Kiosk is ON with Settings whitelisted, update Policy, and read Version"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                target_name = components_page.ensure_kiosk_whitelisted_apps(
                        whitelisted_apps=whitelisted_apps,
                        name=component_name,
                        enable_kiosk_if_off=True,
                        pin=pin,
                        disable_schedule_if_on=True,
                )
                SidebarMenu(logged_in_page).open_policies()
                policies_page = PoliciesPage(logged_in_page).verify_loaded()
                policies_page.refresh_policy_version(
                        policy_name=policy_name,
                        kiosk_component_name=target_name,
                )
                policies_page.verify_kiosk_component_attached(policy_name, target_name)
                SidebarMenu(logged_in_page).open_policies()
                policies_page = PoliciesPage(logged_in_page).verify_loaded()
                web_version = policies_page.get_policy_version(policy_name)
                allure.attach(
                        f"Component: {target_name}\nPolicy: {policy_name}\nWeb Version: {web_version}\n"
                        f"Whitelisted Apps: {whitelisted_apps}",
                        name="Web Kiosk Component Config",
                        attachment_type=allure.attachment_type.TEXT,
                )

        with allure.step("3. Device: Sync Policy Version on SCOUT Information and verify Kiosk is active"):
                scout_page = request.getfixturevalue("scout_page")
                synced_name, synced_version = scout_page.wait_and_verify_policy_version_synced(
                        expected_policy_name=policy_name,
                        expected_policy_version=web_version,
                        timeout_s=sync_timeout_s,
                        poll_interval_s=poll_interval_s,
                )
                in_kiosk = scout_page.verify_kiosk_mode_applied_after_sync()

        with allure.step("4-5. Device: Change language via Kiosk -> Settings -> System -> Languages and verify localized Kiosk"):
                try:
                        device_locale, localized_details = scout_page.set_non_english_language_from_kiosk_and_verify()
                finally:
                        if restore_english:
                                scout_page._select_system_language_from_kiosk(
                                        scout_page.settings_first_language_xpath,
                                        "English (restore)",
                                )
                allure.attach(
                        f"Device Locale: {device_locale}\nLocalized Exit Dialog: {localized_details}",
                        name="Device Kiosk Localization",
                        attachment_type=allure.attachment_type.TEXT,
                )
                print(
                        f"E2E Kiosk Localization PASSED: component={target_name!r}, policy={synced_name!r}, "
                        f"web_version={web_version!r}, device_version={synced_version!r}, "
                        f"was_in_kiosk={in_kiosk}, device_locale={device_locale!r}, details={localized_details!r}"
                )


@allure.feature("Kiosk Mode")
@allure.story("Ensure Kiosk mode enables at Start Time and disables at End Time")
@pytest.mark.e2e
def test_kiosk_schedule_auto_enable_disable(logged_in_page, request) -> None:
        """
        E2E (TC 57):
            1. Web: Open `KIOSK_COMPONENT_NAME` (e.g. `dev-kiosk-1`), enable Kiosk if OFF,
               enable 'Enable Kiosk Schedule' if OFF, and set `KIOSK_START_TIME` / `KIOSK_END_TIME`
               (auto-calculated from device clock if omitted, e.g. +3 min start / +5 min end).
            2. Web: Update `POLICY_NAME` (`dev` by default) and read Web Policy Version (`th:nth-child(3)`).
            3. Device: Poll `SCOUT Information` every 10s (up to 3 min) until Policy Name & Version match Web.
            4. Device: Wait for Start Time, confirm Kiosk enables, wait for End Time, and confirm Kiosk exits.
        """
        component_name = os.getenv("KIOSK_COMPONENT_NAME", "").strip() or None
        policy_name = (
                os.getenv("POLICY_NAME", "").strip()
                or os.getenv("KIOSK_POLICY_NAME", "").strip()
                or "dev"
        )
        pin = (
                os.getenv("KIOSK_EXIT_PIN", "").strip()
                or os.getenv("KIOSK_DEFAULT_PIN", settings.test_data.kiosk_default_pin).strip()
                or "1234"
        )
        start_time = os.getenv("KIOSK_START_TIME", settings.test_data.kiosk_start_time).strip()
        end_time = os.getenv("KIOSK_END_TIME", settings.test_data.kiosk_end_time).strip()
        if not start_time or not end_time:
                device_id = settings.udid or get_connected_device_id()
                device_now = AdbClient(device_id).get_device_time()
                start_dt = device_now.replace(second=0, microsecond=0) + timedelta(minutes=3)
                end_dt = start_dt + timedelta(minutes=2)
                start_time = start_dt.strftime("%H:%M")
                end_time = end_dt.strftime("%H:%M")
                print(
                        f"Auto-scheduled from device time ({device_now:%H:%M:%S}): "
                        f"Start={start_time}, End={end_time}"
                )
        else:
                print(f"Using configured Kiosk Schedule times: Start={start_time}, End={end_time}")

        sync_timeout_s = int(os.getenv("KIOSK_SYNC_TIMEOUT_S", "180"))
        poll_interval_s = int(os.getenv("KIOSK_SYNC_POLL_INTERVAL_S", "10"))

        with allure.step("1-2. Web: Enable Kiosk & Schedule if OFF, set Start/End times, update Policy, and read Version"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                target_name = components_page.set_kiosk_schedule_times(
                        start_time=start_time,
                        end_time=end_time,
                        name=component_name,
                        enable_kiosk_if_off=True,
                        pin=pin,
                        whitelisted_apps=settings.test_data.kiosk_whitelisted_apps,
                )
                SidebarMenu(logged_in_page).open_policies()
                policies_page = PoliciesPage(logged_in_page).verify_loaded()
                policies_page.refresh_policy_version(
                        policy_name=policy_name,
                        kiosk_component_name=target_name,
                )
                policies_page.verify_kiosk_component_attached(policy_name, target_name)
                SidebarMenu(logged_in_page).open_policies()
                policies_page = PoliciesPage(logged_in_page).verify_loaded()
                web_version = policies_page.get_policy_version(policy_name)
                allure.attach(
                        f"Component: {target_name}\nPolicy: {policy_name}\nWeb Version: {web_version}\n"
                        f"Start Time: {start_time}\nEnd Time: {end_time}",
                        name="Web Kiosk Schedule & Policy Version",
                        attachment_type=allure.attachment_type.TEXT,
                )

        with allure.step("3. Device: Wait up to 3 min (poll 10s) for SCOUT Information Policy Name & Version match"):
                scout_page = request.getfixturevalue("scout_page")
                synced_name, synced_version = scout_page.wait_and_verify_policy_version_synced(
                        expected_policy_name=policy_name,
                        expected_policy_version=web_version,
                        timeout_s=sync_timeout_s,
                        poll_interval_s=poll_interval_s,
                )

        with allure.step("4. Device: Wait for Start Time -> verify Kiosk enabled; wait for End Time -> verify Kiosk ended"):
                scout_page.verify_kiosk_schedule(
                        start_time=start_time,
                        end_time=end_time,
                        grace_s=60,
                )
                print(
                        f"E2E Kiosk Schedule PASSED: component={target_name!r}, policy={synced_name!r}, "
                        f"web_version={web_version!r}, device_version={synced_version!r}, "
                        f"start={start_time}, end={end_time}"
                )


@allure.feature("Kiosk Mode")
@allure.story("User receives and accesses notifications from Kiosk notification bar")
@pytest.mark.e2e
def test_kiosk_notifications_e2e(logged_in_page, request) -> None:
        """
        E2E:
            1. Web: Open `KIOSK_COMPONENT_NAME` (e.g. `check`), turn Enable Kiosk ON if OFF.
            2. Web: Ensure 'Show Notifications' under Kiosk View Design is ON, click Update, and verify.
            3. Web: Open `Policies` -> `POLICY_NAME` (default `'dev'`), attach/update the Kiosk
               component, verify attachment, and read Web Policy Version (`th:nth-child(3)`).
            4. Device: Open Sonim SCOUT -> Support -> `SCOUT Information` and poll every 10s up to
               3 minutes until `tvIotPolicyName` & `tvIotPolicyVersion` match Web.
            5. Device: Press Home and confirm device is in Kiosk mode.
            6. Device: Verify Kiosk notification icon is present, tap it, and confirm notification bar opens.
        """
        component_name = os.getenv("KIOSK_COMPONENT_NAME", "").strip() or None
        policy_name = (
                os.getenv("POLICY_NAME", "").strip()
                or os.getenv("KIOSK_POLICY_NAME", "").strip()
                or "dev"
        )
        pin = (
                os.getenv("KIOSK_EXIT_PIN", "").strip()
                or os.getenv("KIOSK_DEFAULT_PIN", settings.test_data.kiosk_default_pin).strip()
                or "1234"
        )
        sync_timeout_s = int(os.getenv("KIOSK_SYNC_TIMEOUT_S", "180"))
        poll_interval_s = int(os.getenv("KIOSK_SYNC_POLL_INTERVAL_S", "10"))

        with allure.step("1-3. Web: Ensure Kiosk & Show Notifications ON, update component & Policy, read Version"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                target_name = components_page.enable_kiosk_show_notifications(
                        name=component_name,
                        enable_kiosk_if_off=True,
                        pin=pin,
                        whitelisted_apps=settings.test_data.kiosk_whitelisted_apps,
                        disable_schedule_if_on=True,
                )
                SidebarMenu(logged_in_page).open_policies()
                policies_page = PoliciesPage(logged_in_page).verify_loaded()
                policies_page.refresh_policy_version(
                        policy_name=policy_name,
                        kiosk_component_name=target_name,
                )
                policies_page.verify_kiosk_component_attached(policy_name, target_name)
                SidebarMenu(logged_in_page).open_policies()
                policies_page = PoliciesPage(logged_in_page).verify_loaded()
                web_version = policies_page.get_policy_version(policy_name)
                allure.attach(
                        f"Component: {target_name}\nPolicy: {policy_name}\nWeb Version: {web_version}\nShow Notifications: ON",
                        name="Web Kiosk Notifications & Policy Version",
                        attachment_type=allure.attachment_type.TEXT,
                )

        with allure.step("4. Device: Wait up to 3 min (poll 10s) for SCOUT Information Policy Name & Version match"):
                scout_page = request.getfixturevalue("scout_page")
                synced_name, synced_version = scout_page.wait_and_verify_policy_version_synced(
                        expected_policy_name=policy_name,
                        expected_policy_version=web_version,
                        timeout_s=sync_timeout_s,
                        poll_interval_s=poll_interval_s,
                )

        with allure.step("5-6. Device: Verify Kiosk is active and Kiosk notification icon opens notifications"):
                in_kiosk = scout_page.verify_kiosk_mode_applied_after_sync()
                scout_page.open_and_verify_kiosk_notifications()
                print(
                        f"E2E Kiosk Notifications PASSED: component={target_name!r}, policy={synced_name!r}, "
                        f"web_version={web_version!r}, device_version={synced_version!r}, "
                        f"in_kiosk={in_kiosk}, notifications_opened=True"
                )


@allure.feature("Kiosk Mode")
@allure.story("Kiosk mode enabled and whitelisted applications displayed on device Homescreen")
@pytest.mark.e2e
def test_kiosk_whitelisted_apps_e2e(logged_in_page, request) -> None:
        """
        E2E:
            1. Web: Open `KIOSK_COMPONENT_NAME` (e.g. `check`), enable Kiosk if OFF, add any missing
               `KIOSK_WHITELISTED_APPS` (`com.sonim.scout,Settings`), click Update, and verify.
            2. Web: Open `Policies` -> `POLICY_NAME` (default `'dev'`), attach the Kiosk component,
               click Update, verify attachment, and read Web Policy Version (`th:nth-child(3)`).
            3. Device: Open Sonim SCOUT -> Support -> `SCOUT Information` and poll every 10s for up to
               3 minutes until `tvIotPolicyName` & `tvIotPolicyVersion` match Web.
            4. Device: Press Home, verify Kiosk mode is applied, and verify all whitelisted apps appear
               on the Kiosk Homescreen.
        """
        component_name = os.getenv("KIOSK_COMPONENT_NAME", "").strip() or None
        policy_name = (
                os.getenv("POLICY_NAME", "").strip()
                or os.getenv("KIOSK_POLICY_NAME", "").strip()
                or "dev"
        )
        whitelisted_apps = settings.test_data.kiosk_whitelisted_apps
        pin = (
                os.getenv("KIOSK_EXIT_PIN", "").strip()
                or os.getenv("KIOSK_DEFAULT_PIN", settings.test_data.kiosk_default_pin).strip()
                or "1234"
        )
        sync_timeout_s = int(os.getenv("KIOSK_SYNC_TIMEOUT_S", "180"))
        poll_interval_s = int(os.getenv("KIOSK_SYNC_POLL_INTERVAL_S", "10"))

        with allure.step("1-2. Web: Ensure Kiosk ON, add whitelisted apps, update Policy, and read Policy Version"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                target_name = components_page.ensure_kiosk_whitelisted_apps(
                        whitelisted_apps=whitelisted_apps,
                        name=component_name,
                        always_update=True,
                        enable_kiosk_if_off=True,
                        pin=pin,
                        disable_schedule_if_on=True,
                )
                SidebarMenu(logged_in_page).open_policies()
                policies_page = PoliciesPage(logged_in_page).verify_loaded()
                policies_page.refresh_policy_version(
                        policy_name=policy_name,
                        kiosk_component_name=target_name,
                )
                policies_page.verify_kiosk_component_attached(policy_name, target_name)
                SidebarMenu(logged_in_page).open_policies()
                policies_page = PoliciesPage(logged_in_page).verify_loaded()
                web_version = policies_page.get_policy_version(policy_name)
                allure.attach(
                        f"Component: {target_name}\nPolicy: {policy_name}\nWeb Version: {web_version}\n"
                        f"Whitelisted Apps: {list(whitelisted_apps)}",
                        name="Web Kiosk Whitelisted Apps & Policy Version",
                        attachment_type=allure.attachment_type.TEXT,
                )

        with allure.step("3. Device: Wait up to 3 min (poll 10s) for SCOUT Information Policy Name & Version match"):
                scout_page = request.getfixturevalue("scout_page")
                synced_name, synced_version = scout_page.wait_and_verify_policy_version_synced(
                        expected_policy_name=policy_name,
                        expected_policy_version=web_version,
                        timeout_s=sync_timeout_s,
                        poll_interval_s=poll_interval_s,
                )

        with allure.step("4. Device: Verify Kiosk mode is applied and all whitelisted apps appear on Homescreen"):
                in_kiosk = scout_page.verify_kiosk_mode_applied_after_sync()
                scout_page.verify_kiosk_whitelisted_apps(list(whitelisted_apps))
                print(
                        f"E2E Kiosk Whitelisted Apps PASSED: component={target_name!r}, policy={synced_name!r}, "
                        f"web_version={web_version!r}, device_version={synced_version!r}, "
                        f"in_kiosk={in_kiosk}, apps={list(whitelisted_apps)}"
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


def _run_contact_transfer_vcf_e2e(
        logged_in_page,
        request,
        default_filename: str,
        label: str,
        attach_name: str,
) -> None:
        """Shared E2E flow: upload `.vcf` on General component (Web), then import & verify contacts on device."""
        default_vcf = os.path.abspath(
                os.path.join(os.path.dirname(__file__), "..", "..", default_filename)
        )
        contact_file = (
                os.getenv("CONTACT_TRANSFER_FILE", "").strip()
                or settings.test_data.contact_transfer_file
                or default_vcf
        )
        if not os.getenv("CONTACT_TRANSFER_FILE", "").strip() and os.path.isfile(default_vcf):
                os.environ["CONTACT_TRANSFER_FILE"] = default_vcf

        with allure.step("1. Web: Verify Contact Transfer options and upload VCF file on General component"):
                comp_name, selected_file = _run_contact_transfer_web_upload(logged_in_page)

        with allure.step("2. Device: Import VCF contacts via Select All and verify all contacts transferred"):
                scout_page = request.getfixturevalue("scout_page")
                result = scout_page.verify_vcf_contacts_transferred_on_device(contact_file)
                _attach_and_log_contact_transfer_result(
                        comp_name,
                        selected_file,
                        result,
                        label=label,
                        attach_name=attach_name,
                )


@allure.feature("Contact Transfer")
@allure.story("E2E: Upload VCF on Web, import all VCF contacts on device, and verify contacts transferred")
@pytest.mark.e2e
def test_contact_transfer_vcf_e2e(logged_in_page, request) -> None:
        """
        E2E:
            1. Login as Enterprise Admin (`logged_in_page`), verify Contact Transfer options on
               `GENERAL_COMPONENT_NAME` (`Auto-test1`), upload/select `CONTACT_TRANSFER_FILE`
               (default `mvgos_aman_1 (2) 5.vcf`), click Update, and verify persistence on Web.
            2. Connect Appium (`scout_page`), ensure the `.vcf` file is in device Downloads, run
               Contact Transfer VCF Select All import, verify `Imported:X/X` and History summary,
               and confirm every contact/number from the `.vcf` exists in device Contacts.
        """
        _run_contact_transfer_vcf_e2e(
                logged_in_page,
                request,
                default_filename="mvgos_aman_1 (2) 5.vcf",
                label="E2E Contact Transfer VCF verified",
                attach_name="Device Contact Transfer VCF Verification",
        )


@allure.feature("Contact Transfer")
@allure.story("E2E: Upload duplicate contacts VCF on Web, handle duplicate prompt on device, and verify contacts transferred")
@pytest.mark.e2e
def test_contact_transfer_vcf_duplicate_e2e(logged_in_page, request) -> None:
        """
        E2E:
            1. Login as Enterprise Admin (`logged_in_page`), verify Contact Transfer options on
               `GENERAL_COMPONENT_NAME` (`Auto-test1`), upload/select `duplicate_contacts_test.vcf`,
               click Update, and verify persistence on Web.
            2. Connect Appium (`scout_page`), ensure `duplicate_contacts_test.vcf` is in device
               Downloads, handle Duplicate popup (`Delete` -> `Confirm Delete`), select all &
               import, verify `Imported:X/X` and History summary, and confirm every contact/number
               from `duplicate_contacts_test.vcf` exists in device Contacts.
        """
        _run_contact_transfer_vcf_e2e(
                logged_in_page,
                request,
                default_filename="duplicate_contacts_test.vcf",
                label="E2E Contact Transfer Duplicate VCF verified",
                attach_name="Device Contact Transfer Duplicate VCF Verification",
        )


@allure.feature("Contact Transfer")
@allure.story("Device E2E (No Web): Import all MDB contacts on device, verify summary, open Contacts from Home, and verify all transferred")
@pytest.mark.e2e
def test_contact_transfer_mdb_e2e(scout_page) -> None:
        """
        Device E2E (No Web — `.mdb` is not supported on the Web portal):
            1. Open Scout -> Utilities -> Contact Transfer -> access `Import via MDB contacts` (`MDB`)
               and navigate to storage folder (`Download`) to select `.mdb` (`ECSDatabase (2).mdb` or
               `CONTACT_TRANSFER_MDB_FILE`).
            2. Enable `Select All` checkbox, import selected contacts, and verify `Imported:X/X`
               notification and `com.sonim.scout.contact:id/importedlayout` History summary.
            3. Press Home, open the Contacts app, and verify all imported contacts are present on device.
        """
        mdb_filename = os.getenv("CONTACT_TRANSFER_MDB_FILE", "").strip() or "ECSDatabase (2).mdb"

        with allure.step("Import MDB contacts via Select All, verify summary, open Contacts from Home, and verify all contacts"):
                result = scout_page.verify_mdb_contacts_transferred_in_contacts_app(filename=mdb_filename)
                _attach_and_log_contact_transfer_result(
                        "device-only",
                        mdb_filename,
                        result,
                        label="E2E Contact Transfer MDB verified",
                        attach_name="Device Contact Transfer MDB Verification",
                )


@allure.feature("Contact Transfer")
@allure.story("TC-28 E2E: Import all CSV contacts on device, verify Contacts from Home, upload CSV on Web, and re-verify contacts on device")
@pytest.mark.e2e
def test_contact_transfer_csv_e2e(scout_page, request) -> None:
        """
        TC-28 E2E:
            1. Device: Launch Scout -> Utilities -> Contact Transfer -> access `Import via CSV contacts`,
               select `CONTACT_TRANSFER_FILE` (default `template_prov_contact_transfer.csv`) from Download,
               enable `Select All`, import all contacts, verify `com.sonim.scout.contact:id/importedlayout`,
               press Home, open Contacts app, and verify all CSV contacts transferred.
            2. Web: Login (`logged_in_page`), verify Contact Transfer options on `GENERAL_COMPONENT_NAME`
               (`Auto-test1`), upload/select `CONTACT_TRANSFER_FILE`, click Update, and confirm persistence.
            3. Device re-check: Re-verify all CSV contacts are still present in the device Contacts provider
               after the web portal step.
        """
        default_csv = os.path.abspath(
                os.path.join(os.path.dirname(__file__), "..", "..", "template_prov_contact_transfer.csv")
        )
        contact_file = (
                os.getenv("CONTACT_TRANSFER_FILE", "").strip()
                or settings.test_data.contact_transfer_file
                or default_csv
        )
        if not os.getenv("CONTACT_TRANSFER_FILE", "").strip() and os.path.isfile(default_csv):
                os.environ["CONTACT_TRANSFER_FILE"] = default_csv

        with allure.step("1. Device: Import CSV contacts via Select All, verify History layout, open Contacts from Home, and verify all"):
                result = scout_page.verify_csv_contacts_transferred_in_contacts_app(contact_file)
                expected_names, expected_numbers = result["expected_contacts"]

        with allure.step("2. Web: Verify Contact Transfer options and upload CSV file on General component"):
                logged_in_page = request.getfixturevalue("logged_in_page")
                comp_name, selected_file = _run_contact_transfer_web_upload(logged_in_page)

        with allure.step("3. Device re-check: Verify all CSV contacts remain present on device Contacts app"):
                recheck = scout_page.assert_expected_contacts_on_device(
                        expected_names, expected_numbers, os.path.basename(contact_file)
                )
                result["post_web_contacts_recheck"] = recheck
                _attach_and_log_contact_transfer_result(
                        comp_name,
                        selected_file,
                        result,
                        label="E2E Contact Transfer CSV verified",
                        attach_name="Device Contact Transfer CSV Verification",
                )


@allure.feature("Contact Transfer")
@allure.story("TC-29 E2E: Review/delete CSV duplicate contacts on device, verify Contacts from Home, reupload CSV/VCF on Web, and re-verify contacts")
@pytest.mark.e2e
def test_contact_transfer_csv_duplicate_review_delete_e2e(scout_page, request) -> None:
        """
        TC-29 E2E:
            1. Device: Launch Scout -> Utilities -> Contact Transfer -> CSV -> pick
               `template_prov_contact_transfer.csv` -> verify Duplicate contacts popup (`Delete`/`Review`)
               -> tap `Review` -> tap `Delete` -> Select All -> OK -> verify `Imported:X/X` (< raw CSV rows)
               and `com.sonim.scout.contact:id/importedlayout` -> press Home -> open Contacts app & verify
               all non-duplicate CSV contacts are present.
            2. Web: Login (`logged_in_page`) -> open `GENERAL_COMPONENT_NAME` (`Auto-test1`) -> sequentially
               upload & Update `CONTACT_TRANSFER_FILES` (default CSV + VCF) and verify persistence.
            3. Device re-check: Re-verify all expected CSV contacts remain present in device Contacts.
        """
        root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        default_csv = os.path.join(root_dir, "template_prov_contact_transfer.csv")
        default_vcf = os.path.join(root_dir, "duplicate_contacts_test.vcf")

        raw_files = os.getenv("CONTACT_TRANSFER_FILES", "").strip()
        if raw_files:
                file_paths = [p.strip().strip('"') for p in raw_files.replace(";", ",").split(",") if p.strip()]
        else:
                file_paths = list(settings.test_data.contact_transfer_files) or [default_csv, default_vcf]
        csv_file = next((p for p in file_paths if p.lower().endswith(".csv")), default_csv)

        with allure.step("1. Device: Review & delete CSV duplicate contacts, verify History layout & Contacts app"):
                result = scout_page.verify_csv_duplicate_review_delete_in_contacts_app(csv_file)
                expected_names, expected_numbers = result["expected_contacts"]

        with allure.step("2. Web: Sequentially upload Contact Transfer CSV & VCF files, Update, and verify persistence"):
                logged_in_page = request.getfixturevalue("logged_in_page")
                target_component = (
                        os.getenv("GENERAL_COMPONENT_NAME", "").strip()
                        or os.getenv("COMPONENT_NAME", "").strip()
                        or settings.test_data.general_component_name
                        or None
                )
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                comp_name, uploaded_files = components_page.upload_contact_transfer_files_and_update(
                        file_paths=file_paths,
                        name=target_component,
                )
                allure.attach(
                        f"Component: {comp_name}\nUploaded Files: {uploaded_files}",
                        name="Web Contact Transfer Reupload Verification",
                        attachment_type=allure.attachment_type.TEXT,
                )

        with allure.step("3. Device re-check: Verify all CSV contacts remain present on device Contacts app"):
                recheck = scout_page.assert_expected_contacts_on_device(
                        expected_names, expected_numbers, os.path.basename(csv_file)
                )
                result["post_web_contacts_recheck"] = recheck
                _attach_and_log_contact_transfer_result(
                        comp_name,
                        ",".join(uploaded_files),
                        result,
                        label="E2E Contact Transfer Duplicate CSV (TC-29) verified",
                        attach_name="Device Contact Transfer Duplicate CSV Verification",
                )


@allure.feature("SafeGuard")
@allure.story("TC-30 E2E: Verify all Safe Guard options on Web Security component and all 7 SafeGuard menu options on device")
@pytest.mark.e2e
def test_safeguard_all_options_e2e(logged_in_page, request) -> None:
        """
        TC-30 E2E:
            1. Web: Login as Enterprise Admin (`logged_in_page`), create a temporary Security component
               (`Automation-SafeGuard-Comp-<timestamp>`), enable Safe Guard by Default, verify every
               Safe Guard option (`PIN*`, `Application PIN Timeout`, `Allow User to Change ...`, and all 8
               Profile restriction checkboxes) is accessible, save & verify persistence, and delete the
               temporary component cleanly.
            2. Device: Connect Appium (`scout_page`), launch SafeGuard via Scout Setup tab, and verify all
               7 menu options (`Activation`, `Applications`, `Features`, `Change PIN`,
               `Application PIN Timeout`, `Version`, `Help`) are displayed.
        """
        suffix = int(time.time())
        security_component_name = f"Automation-SafeGuard-Comp-{suffix}"
        safeguard_pin = os.getenv("SAFEGUARD_PIN", settings.test_data.kiosk_default_pin).strip() or "1234"

        with allure.step("1. Web: Create Security component, verify all Safe Guard options, and clean up"):
                navigate_to_feature_phone_devices(logged_in_page)
                components_page = create_and_open_security_component(logged_in_page, security_component_name)
                try:
                        verified_web_options = components_page.verify_safeguard_options_accessible(
                                name=security_component_name,
                                pin=safeguard_pin,
                        )
                finally:
                        SidebarMenu(logged_in_page).open_policy_components()
                        PolicyComponentsPage(logged_in_page).verify_loaded().delete_component(security_component_name)
                allure.attach(
                        f"Component: {security_component_name}\nVerified Options: {verified_web_options}",
                        name="Web Safe Guard Options Verification",
                        attachment_type=allure.attachment_type.TEXT,
                )

        with allure.step("2. Device: Launch SafeGuard via Scout and verify all 7 menu options are displayed"):
                scout_page = request.getfixturevalue("scout_page")
                scout_page.open_safeguard()
                displayed_device_options = scout_page.verify_safeguard_options_displayed()
                allure.attach(
                        f"Displayed SafeGuard Options: {displayed_device_options}",
                        name="Device SafeGuard Options Verification",
                        attachment_type=allure.attachment_type.TEXT,
                )
                print(
                        f"E2E SafeGuard (TC-30) verified: web_options={len(verified_web_options)}, "
                        f"device_options={displayed_device_options}"
                )


@allure.feature("SafeGuard")
@allure.story("E2E: Verify KIOSK_WHITELISTED_APPS (NEXA SCOUT, Settings) on Web Policy Applications (Page Size 200) and on Device Launcher + SafeGuard")
@pytest.mark.e2e
def test_safeguard_applications_listed_e2e(logged_in_page, request) -> None:
        """
        E2E:
            1. Web: Login (`logged_in_page`), open `POLICY_NAME` (default `dev`) -> `Applications` ->
               `Edit Component`, expand `Applications (`, set Page Size to `200`, and verify
               `KIOSK_WHITELISTED_APPS` (`NEXA SCOUT,Settings`) are listed.
            2. Device: Connect Appium (`scout_page`), collect Launcher Menu & `Applications` folder
               plus `SafeGuard -> Applications` (activation ON + default PIN `1234`), and confirm the
               same apps exist on both sides.
        """
        target_policy = os.getenv("POLICY_NAME", "").strip() or "dev"
        app_component = os.getenv("APP_COMPONENT_NAME", "").strip() or None
        pin = (
                os.getenv("SAFEGUARD_PIN", "").strip()
                or os.getenv("SAFEGUARD_DEFAULT_PIN", settings.test_data.safeguard_default_pin).strip()
                or "1234"
        )
        raw_apps = os.getenv("KIOSK_WHITELISTED_APPS", "").strip()
        expected_apps = (
                [item.strip() for item in raw_apps.split(",") if item.strip()]
                if raw_apps
                else list(settings.test_data.kiosk_whitelisted_apps)
        )

        with allure.step(f"1. Web: Verify {expected_apps} in Policy '{target_policy}' Applications component (Page Size 200)"):
                components_page = open_policy_applications_for_edit(
                        logged_in_page,
                        policy_name=target_policy,
                        app_component=app_component,
                )

                comp_name, matched, total_rows = components_page.verify_applications_listed_with_page_size(
                        expected_apps=expected_apps,
                        page_size="200",
                )
                allure.attach(
                        f"Policy: {target_policy}\nComponent: {comp_name}\nRows: {total_rows}\nMatched: {matched}",
                        name="Web SafeGuard Applications Verification",
                        attachment_type=allure.attachment_type.TEXT,
                )

        with allure.step(f"2. Device: Verify {expected_apps} exist in both Launcher and SafeGuard Applications"):
                scout_page = request.getfixturevalue("scout_page")
                dev_result = scout_page.verify_launcher_apps_match_safeguard(pin=pin, required_apps=expected_apps)
                allure.attach(
                        f"Matched: {dev_result['matched_apps']}\nLauncher count: {len(dev_result['launcher_apps'])}\n"
                        f"SafeGuard count: {len(dev_result['safeguard_apps'])}",
                        name="Device SafeGuard Applications Verification",
                        attachment_type=allure.attachment_type.TEXT,
                )
                print(
                        f"E2E SafeGuard Applications verified: policy={target_policy!r}, component={comp_name!r}, "
                        f"web_rows={total_rows}, matched={dev_result['matched_apps']}"
                )


@allure.feature("SafeGuard")
@allure.story("TC-32 E2E: Check Safe Guard is OFF on Web Security component (fail if ON), then verify Settings/Scout & restricted Calculator open without PIN on device")
@pytest.mark.e2e
def test_safeguard_activation_off_no_pin_e2e(logged_in_page, request) -> None:
        """
        TC-32 E2E:
            1. Web: Login (`logged_in_page`), open target Security component (`SECURITY_COMPONENT_NAME` /
               `COMPONENT_NAME` / newest Security row), check `Enable Safe Guard by Default` — fail
               immediately if ON ("Safe Guard is ON — please turn it OFF"); if OFF, save & confirm.
            2. Device (Web Sync Check): Trigger Scout `Sync` and confirm `Settings` and `NEXA Scout`
               open without a SafeGuard PIN prompt (`verify_apps_open_without_pin_after_web_disable`).
            3. Device (TC-32 Activation OFF): Open SafeGuard, set a restricted app (`Calculator`) and
               enabled app (`Settings`), turn SafeGuard Activation OFF with PIN (`1234`), and confirm
               both restricted (`Calculator`) and enabled (`Settings`) apps open without PIN prompt.
        """
        target_component = (
                os.getenv("SECURITY_COMPONENT_NAME", "").strip()
                or os.getenv("COMPONENT_NAME", "").strip()
                or settings.test_data.security_component_name
                or None
        )
        pin = (
                os.getenv("SAFEGUARD_PIN", "").strip()
                or os.getenv("SAFEGUARD_DEFAULT_PIN", settings.test_data.safeguard_default_pin).strip()
                or "1234"
        )

        with allure.step("1. Web: Check Enable Safe Guard by Default is OFF on Security component and save"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                comp_name, was_on = components_page.disable_safeguard_default_and_save(name=target_component)
                allure.attach(
                        f"Component: {comp_name}\nwas_on={was_on}\nnow_enabled=False",
                        name="Web Safe Guard Disabled Verification",
                        attachment_type=allure.attachment_type.TEXT,
                )

        with allure.step("2. Device: Sync Scout and confirm Settings & NEXA Scout open without PIN"):
                scout_page = request.getfixturevalue("scout_page")
                opened_after_sync = scout_page.verify_apps_open_without_pin_after_web_disable()

        with allure.step("3. Device (TC-32): Turn SafeGuard Activation OFF and verify Calculator & Settings open without PIN"):
                scout_page.open_safeguard()
                verified_tc32 = scout_page.verify_no_pin_prompt_when_activation_off(
                        restricted_app=("Calculator", "com.android.calculator2"),
                        enabled_app=("Settings", "com.android.settings"),
                        pin=pin,
                )
                allure.attach(
                        f"Opened after Web disable: {opened_after_sync}\nTC-32 Activation OFF verified: {verified_tc32}",
                        name="Device SafeGuard Off No-PIN Verification",
                        attachment_type=allure.attachment_type.TEXT,
                )
                print(
                        f"E2E SafeGuard Activation OFF (TC-32) verified: component={comp_name!r}, "
                        f"was_on={was_on}, opened_after_sync={opened_after_sync}, tc32_apps={verified_tc32}"
                )


@allure.feature("Kiosk Mode")
@allure.story("E2E Kiosk Sync: Apply/check Kiosk on Web, wait up to 3 min for SCOUT Information policy/version match (poll 10s), and verify Kiosk on device")
@pytest.mark.e2e
def test_kiosk_mode_policy_version_sync_and_applied_e2e(logged_in_page, request) -> None:
        """
        E2E Kiosk Flow:
            1. Web: Open `KIOSK_COMPONENT_NAME` (e.g. `dev-kiosk-1`) in Policy Components, ensure
               Kiosk is enabled with PIN `1234` (without touching other settings or editing Policies).
               If `POLICY_NAME` is provided (e.g. `dev`), read its Web Version from the Policies table.
            2. Device: Open Sonim SCOUT -> Support (`com.sonim.scout:id/support`) ->
               `SCOUT Information`, read `tvIotPolicyName` and `tvIotPolicyVersion` (resolving Web
               policy version if `POLICY_NAME` was omitted), and poll every 10s for up to 3 minutes
               until device Policy Name & Version match Web.
            3. Device: Once synced, press Home and verify the device is in Kiosk mode.
        """
        kiosk_component_name = os.getenv("KIOSK_COMPONENT_NAME", "").strip() or None
        policy_name = os.getenv("POLICY_NAME", "").strip() or None
        pin = (
                os.getenv("KIOSK_EXIT_PIN", "").strip()
                or os.getenv("KIOSK_DEFAULT_PIN", settings.test_data.kiosk_default_pin).strip()
                or "1234"
        )
        sync_timeout_s = int(os.getenv("KIOSK_SYNC_TIMEOUT_S", "180"))
        poll_interval_s = int(os.getenv("KIOSK_SYNC_POLL_INTERVAL_S", "10"))
        whitelisted_apps = settings.test_data.kiosk_whitelisted_apps

        with allure.step("1. Web: Ensure Kiosk component is enabled with Exit PIN and read Web Policy version"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                if kiosk_component_name:
                        components_page.search_security_component_name(kiosk_component_name)
                        comp_row = logged_in_page.locator(f"//tr[.//td[@title='{kiosk_component_name}']]").first
                        try:
                                comp_row.wait_for(state="visible", timeout=3000)
                        except Exception:
                                components_page.create_kiosk_component(kiosk_component_name)
                        components_page.open_component_for_configuration(kiosk_component_name)
                        comp_name = kiosk_component_name
                else:
                        comp_name = components_page.open_first_kiosk_component()

                components_page.enable_kiosk_mode(
                        whitelisted_apps=whitelisted_apps,
                        pin=pin,
                        touch_other_settings=False,
                        disable_schedule_if_on=True,
                )

                web_version = None
                if policy_name:
                        SidebarMenu(logged_in_page).open_policies()
                        policies_page = PoliciesPage(logged_in_page).verify_loaded()
                        web_version = policies_page.get_policy_version(policy_name)

        with allure.step("2. Device: Check SCOUT Information Policy Name & Version and wait up to 3 min (poll 10s) to match Web"):
                scout_page = request.getfixturevalue("scout_page")
                if not policy_name or web_version is None:
                        dev_policy_name, _ = scout_page.read_scout_policy_info()
                        policy_name = policy_name or dev_policy_name
                        SidebarMenu(logged_in_page).open_policies()
                        policies_page = PoliciesPage(logged_in_page).verify_loaded()
                        web_version = policies_page.get_policy_version(policy_name)

                synced_name, synced_version = scout_page.wait_and_verify_policy_version_synced(
                        expected_policy_name=policy_name,
                        expected_policy_version=web_version,
                        timeout_s=sync_timeout_s,
                        poll_interval_s=poll_interval_s,
                )
                allure.attach(
                        f"Component: {comp_name}\nPolicy: {policy_name}\nWeb Version: {web_version}\n"
                        f"Device Policy: {synced_name}\nDevice Version: {synced_version}",
                        name="Web vs Device Policy Version Match",
                        attachment_type=allure.attachment_type.TEXT,
                )

        with allure.step("3. Device: Verify device is in Kiosk mode after Policy Name & Version match"):
                in_kiosk = scout_page.verify_kiosk_mode_applied_after_sync()
                print(
                        f"E2E Kiosk Mode Sync & Applied PASSED: component={comp_name!r}, "
                        f"policy={synced_name!r}, web_version={web_version!r}, "
                        f"device_version={synced_version!r}, in_kiosk={in_kiosk}"
                )


def _get_security_component_and_policy_args() -> tuple[str | None, str, int, int]:
        """Resolve target Security component, policy name, and sync timing args from environment."""
        target_component = (
                os.getenv("SECURITY_COMPONENT_NAME", "").strip()
                or os.getenv("COMPONENT_NAME", "").strip()
                or settings.test_data.security_component_name
                or None
        )
        policy_name = os.getenv("POLICY_NAME", "").strip() or "dev"
        sync_timeout_s = int(os.getenv("POLICY_SYNC_TIMEOUT_S", "180"))
        poll_interval_s = int(os.getenv("POLICY_SYNC_POLL_INTERVAL_S", "10"))
        return target_component, policy_name, sync_timeout_s, poll_interval_s


def _sync_security_policy_with_device(
        logged_in_page,
        request,
        *,
        comp_name: str,
        policy_name: str,
        sync_timeout_s: int,
        poll_interval_s: int,
):
        """Ensure `comp_name` is attached to `policy_name`, read Web Version, and wait for device sync."""
        with allure.step("2. Web: Ensure Security component is attached to Policy and read Policy Version"):
                SidebarMenu(logged_in_page).open_policies()
                policies_page = PoliciesPage(logged_in_page).verify_loaded()
                web_version = policies_page.ensure_security_component_attached(policy_name, comp_name)

        with allure.step("3. Device: Wait for SCOUT Information Policy Name & Version to match Web"):
                scout_page = request.getfixturevalue("scout_page")
                synced_name, synced_version = scout_page.wait_and_verify_policy_version_synced(
                        expected_policy_name=policy_name,
                        expected_policy_version=web_version,
                        timeout_s=sync_timeout_s,
                        poll_interval_s=poll_interval_s,
                )
        return scout_page, web_version, synced_name, synced_version


@allure.feature("Call Screening")
@allure.story("TC-71 E2E: Enable & verify Screen Incoming Calls options on Web, sync Policy Version, and verify Incoming Calls Setting accessible & working on device")
@pytest.mark.e2e
def test_call_screening_incoming_calls_tc71_e2e(logged_in_page, request) -> None:
        """
        E2E (TC 71):
            1. Web: Login, open `SECURITY_COMPONENT_NAME` (e.g. `dev-sec`), enable `Screen Incoming Calls`,
               verify all `Voicemail Settings Rules` and `Incoming Call Restrictions` options (including
               conditional upload controls), save via Update, and verify persistence.
            2. Web: Ensure the Security component is attached to `POLICY_NAME` (`dev` by default) and read
               Web Policy Version.
            3. Device: Poll `SCOUT Information` until device Policy Name & Version match Web.
            4. Device: Launch Sonim SCOUT -> Utilities -> Call Screening, ensure `Incoming Calls` is enabled,
               open `Incoming Calls` -> `Incoming Calls Setting` (verifying `Voicemail Settings` is also
               present), and verify all rule options (`Allow calls only from contacts`, `Block call list`,
               `Allow call list`) are visible, accessible, and selectable.
        """
        target_component, policy_name, sync_timeout_s, poll_interval_s = _get_security_component_and_policy_args()

        with allure.step("1. Web: Verify and save Screen Incoming Calls options on Security component"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                comp_name, web_details = components_page.verify_and_select_incoming_call_screening_options(
                        name=target_component
                )
                allure.attach(
                        f"Component: {comp_name}\nWeb Details: {web_details}",
                        name="Web Call Screening TC-71 Details",
                        attachment_type=allure.attachment_type.TEXT,
                )

        scout_page, web_version, synced_name, synced_version = _sync_security_policy_with_device(
                logged_in_page,
                request,
                comp_name=comp_name,
                policy_name=policy_name,
                sync_timeout_s=sync_timeout_s,
                poll_interval_s=poll_interval_s,
        )

        with allure.step("4. Device: Verify Incoming Calls Setting and all rule options are accessible and selectable"):
                tc71_result = scout_page.verify_call_screening_incoming_setting_accessible_tc71()
                rules_result = scout_page.verify_and_select_all_incoming_call_rules_on_device()
                allure.attach(
                        f"TC-71 Result: {tc71_result}\nSelectable Rules Result: {rules_result}",
                        name="Device Call Screening TC-71 Verification",
                        attachment_type=allure.attachment_type.TEXT,
                )
                print(
                        f"E2E Call Screening (TC-71) PASSED: component={comp_name!r}, policy={synced_name!r}, "
                        f"web_version={web_version!r}, device_version={synced_version!r}, "
                        f"web_options={web_details}, device_tc71={tc71_result}, device_rules={rules_result}"
                )


@allure.feature("Call Screening")
@allure.story("TC-72 E2E: Verify all 3 Incoming Call Restriction rules on Web, sync Policy Version, and select each rule on device")
@pytest.mark.e2e
def test_call_screening_incoming_rules_tc72_e2e(logged_in_page, request) -> None:
        """
        E2E (TC 72):
            1. Web: Login, open `SECURITY_COMPONENT_NAME` (e.g. `dev-sec`), expand `Call and Message Screening`
               -> `Screen Incoming Calls`, click `Incoming Call Restrictions`, and verify all 3 expected
               options (`Allow calls only from contacts`, `Block call list`, `Allow call list`) are offered.
            2. Web: Ensure the Security component is attached to `POLICY_NAME` (`dev` by default) and read
               Web Policy Version.
            3. Device: Poll `SCOUT Information` until device Policy Name & Version match Web.
            4. Device: Launch Sonim SCOUT -> Utilities -> Call Screening, open `Incoming Calls` ->
               `Incoming Calls Setting`, select all 3 rule options one by one confirming each becomes
               `checked=true` on reopen, then restore the initial rule cleanly.
        """
        target_component, policy_name, sync_timeout_s, poll_interval_s = _get_security_component_and_policy_args()

        with allure.step("1. Web: Verify Incoming Call Restrictions popup offers all three rule options"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                comp_name, web_options = components_page.verify_incoming_call_restriction_rule_options(
                        name=target_component
                )
                allure.attach(
                        f"Component: {comp_name}\nIncoming Call Restrictions Options: {web_options}",
                        name="Web Call Screening TC-72 Rules",
                        attachment_type=allure.attachment_type.TEXT,
                )

        scout_page, web_version, synced_name, synced_version = _sync_security_policy_with_device(
                logged_in_page,
                request,
                comp_name=comp_name,
                policy_name=policy_name,
                sync_timeout_s=sync_timeout_s,
                poll_interval_s=poll_interval_s,
        )

        with allure.step("4. Device: Select and verify all three Incoming Call restriction rules"):
                rules_result = scout_page.verify_and_select_all_incoming_call_rules_on_device()
                allure.attach(
                        f"Device Selectable Rules Result: {rules_result}",
                        name="Device Call Screening TC-72 Verification",
                        attachment_type=allure.attachment_type.TEXT,
                )
                print(
                        f"E2E Call Screening (TC-72) PASSED: component={comp_name!r}, policy={synced_name!r}, "
                        f"web_version={web_version!r}, device_version={synced_version!r}, "
                        f"web_rules={web_options}, device_rules={rules_result}"
                )


@allure.feature("Call Screening")
@allure.story("TC-73 E2E: Verify default Incoming Call Restriction is 'Allow calls only from contacts' on Web and on device")
@pytest.mark.e2e
def test_call_screening_default_incoming_rule_tc73_e2e(logged_in_page, request) -> None:
        """
        E2E (TC 73):
            1. Web: Login, create a temporary Security component, expand `Call and Message Screening`,
               turn ON `Screen Incoming Calls`, verify `Incoming Call Restrictions` defaults to
               `'Allow calls only from contacts'`, and delete the temporary Security component.
            2. Device: Connect Appium (`scout_page`), launch Sonim SCOUT -> Utilities -> Call Screening,
               ensure `Incoming Calls` is enabled, open `Incoming Calls` -> `Incoming Calls Setting`,
               verify all 3 rule options are present, and confirm `'Allow calls only from contacts'`
               is selected by default (`checked=true`).
        """
        suffix = int(time.time())
        security_component_name = f"Automation-CallScreening-Default-{suffix}"

        with allure.step("1. Web: Create temporary Security component and verify default Incoming Call Restrictions"):
                navigate_to_feature_phone_devices(logged_in_page)
                components_page = create_and_open_security_component(logged_in_page, security_component_name)
                try:
                        web_default_rule = components_page.verify_default_incoming_call_restriction()
                finally:
                        SidebarMenu(logged_in_page).open_policy_components()
                        PolicyComponentsPage(logged_in_page).verify_loaded().delete_component(security_component_name)
                allure.attach(
                        f"Temporary Component: {security_component_name}\nDefault Web Rule: {web_default_rule}",
                        name="Web Call Screening TC-73 Default Rule",
                        attachment_type=allure.attachment_type.TEXT,
                )

        with allure.step("2. Device: Verify 'Allow calls only from contacts' is selected by default in Call Screening"):
                scout_page = request.getfixturevalue("scout_page")
                device_result = scout_page.verify_call_screening_default_incoming_rule_tc73()
                allure.attach(
                        f"Device TC-73 Result: {device_result}",
                        name="Device Call Screening TC-73 Default Rule",
                        attachment_type=allure.attachment_type.TEXT,
                )
                print(
                        f"E2E Call Screening (TC-73) PASSED: web_default={web_default_rule!r}, "
                        f"device_default={device_result['default_rule']!r}, device_result={device_result}"
                )


@allure.feature("Call Screening")
@allure.story("TC-74 E2E: Configure 'Allow calls only from contacts' on Web, sync Policy Version, verify on device, wait for MT call, and confirm auto-reject")
@pytest.mark.e2e
def test_call_screening_incoming_allow_contacts_tc74_e2e(logged_in_page, request) -> None:
        """
        E2E (TC 74):
            1. Web: Login, open `SECURITY_COMPONENT_NAME` (e.g. `dev-sec`), enable `Screen Incoming Calls`,
               select `'Allow calls only from contacts'` under `Incoming Call Restrictions`, click Update,
               and verify persistence.
            2. Web: Ensure the Security component is attached to `POLICY_NAME` (`dev` by default) and read
               Web Policy Version.
            3. Device: Poll `SCOUT Information` until device Policy Name & Version match Web.
            4. Device: Verify Call Screening has `Incoming Calls` enabled and `'Allow calls only from contacts'`
               (`rb_rule1`) selected, then return Home.
            5. Device: Wait up to `CALL_WAIT_TIMEOUT_S` (default `120`s / 2 min, printing `"Waiting for call..."`
               every `5`s) for an incoming MT call from an unsaved number and assert it is automatically rejected.
        """
        target_component, policy_name, sync_timeout_s, poll_interval_s = _get_security_component_and_policy_args()
        call_wait_timeout_s = int(os.getenv("CALL_WAIT_TIMEOUT_S", "120"))
        call_prompt_interval_s = int(os.getenv("CALL_PROMPT_INTERVAL_S", "5"))

        with allure.step("1. Web: Enable Screen Incoming Calls with 'Allow calls only from contacts' and save"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                comp_name, web_rule = components_page.configure_incoming_call_allow_contacts_only(
                        name=target_component
                )
                allure.attach(
                        f"Component: {comp_name}\nIncoming Call Restrictions: {web_rule}",
                        name="Web Call Screening TC-74 Config",
                        attachment_type=allure.attachment_type.TEXT,
                )

        scout_page, web_version, synced_name, synced_version = _sync_security_policy_with_device(
                logged_in_page,
                request,
                comp_name=comp_name,
                policy_name=policy_name,
                sync_timeout_s=sync_timeout_s,
                poll_interval_s=poll_interval_s,
        )

        with allure.step("4. Device: Verify Incoming Calls ON and rb_rule1 ('Allow calls only from contacts') selected"):
                device_cfg = scout_page.configure_incoming_call_allow_contacts_tc74()

        with allure.step("5. Device: Wait for incoming MT call (5s interval message) and verify automatic rejection"):
                reject_result = scout_page.wait_for_incoming_call_auto_reject(
                        wait_timeout_s=call_wait_timeout_s,
                        prompt_interval_s=call_prompt_interval_s,
                )
                allure.attach(
                        f"Device Config: {device_cfg}\nAuto-Reject Result: {reject_result}",
                        name="Device Call Screening TC-74 Auto-Reject",
                        attachment_type=allure.attachment_type.TEXT,
                )
                print(
                        f"E2E Call Screening (TC-74) PASSED: component={comp_name!r}, policy={synced_name!r}, "
                        f"web_version={web_version!r}, device_version={synced_version!r}, "
                        f"web_rule={web_rule!r}, device_cfg={device_cfg}, reject_result={reject_result}"
                )


@allure.feature("Call Screening")
@allure.story("TC-75 E2E: Verify Screen Outgoing Calls toggle & Outgoing Call Restrictions on Web, sync Policy Version, and verify Outgoing Calls toggle & rules on device")
@pytest.mark.e2e
def test_call_screening_outgoing_calls_tc75_e2e(logged_in_page, request) -> None:
        """
        E2E (TC 75):
            1. Web: Login, open `SECURITY_COMPONENT_NAME` (e.g. `dev-sec`), expand
               `Call and Message Screening` -> `Screen Outgoing Calls`, verify toggling
               `Screen Outgoing Calls` OFF/ON hides/shows `Outgoing Call Restrictions` and verify all
               restriction options (`Allow calls only from contacts`, `Block call list`, `Allow call list`,
               plus conditional `Upload Outgoing Call List*`, `Select Files`, `Download sample template`)
               are accessible, then restore the initial Web switch state.
            2. Web: Ensure the Security component is attached to `POLICY_NAME` (`dev` by default) and read
               Web Policy Version.
            3. Device: Poll `SCOUT Information` until device Policy Name & Version match Web.
            4. Device: Launch Sonim SCOUT -> Utilities -> Call Screening, enable `Outgoing Calls`
               (handling first-time PermissionController role selection: 2nd radio option + `soft_right` 362),
               open `Outgoing Calls` -> `Outgoing Calls Setting`, verify all rule options
               (`Allow calls only to contacts`, `Block call list`, `Allow call list`) are available,
               toggle `Outgoing Calls` OFF (`checked=false`), and restore initial state.
        """
        target_component, policy_name, sync_timeout_s, poll_interval_s = _get_security_component_and_policy_args()

        with allure.step("1. Web: Verify Screen Outgoing Calls toggle and Outgoing Call Restrictions options"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                comp_name, web_details = components_page.verify_outgoing_calls_toggle_and_options(
                        name=target_component
                )
                allure.attach(
                        f"Component: {comp_name}\nWeb Outgoing Calls Details: {web_details}",
                        name="Web Call Screening TC-75 Details",
                        attachment_type=allure.attachment_type.TEXT,
                )

        scout_page, web_version, synced_name, synced_version = _sync_security_policy_with_device(
                logged_in_page,
                request,
                comp_name=comp_name,
                policy_name=policy_name,
                sync_timeout_s=sync_timeout_s,
                poll_interval_s=poll_interval_s,
        )

        with allure.step("4. Device: Verify Outgoing Calls enable/disable and Outgoing Calls Setting options"):
                device_result = scout_page.verify_call_screening_outgoing_calls_tc75()
                allure.attach(
                        f"Device TC-75 Result: {device_result}",
                        name="Device Call Screening TC-75 Verification",
                        attachment_type=allure.attachment_type.TEXT,
                )
                print(
                        f"E2E Call Screening (TC-75) PASSED: component={comp_name!r}, policy={synced_name!r}, "
                        f"web_version={web_version!r}, device_version={synced_version!r}, "
                        f"web_details={web_details}, device_result={device_result}"
                )


@allure.feature("Kiosk Mode")
@allure.story("TC-55 E2E: Disable Show Notifications ('Show None') on Web, sync Policy Version, verify notifications hidden in Kiosk while receiving SMS/MMS/Email, exit Kiosk, and verify notifications shown")
@pytest.mark.e2e
def test_kiosk_show_none_notifications_after_exit_tc55_e2e(logged_in_page, request) -> None:
        """
        E2E (TC 55):
            1. Web: Login, open `KIOSK_COMPONENT_NAME` (e.g. `dev-kiosk-1`), enable Kiosk if OFF,
               and ensure `Show Notifications` is disabled ('Show None') — unchecking & saving if ON,
               or leaving untouched if already OFF.
            2. Web: Ensure the Kiosk component is attached to `POLICY_NAME` (`dev` by default), push
               Policy update if needed, and read Web Policy Version.
            3. Device: Poll `SCOUT Information` until device Policy Name & Version match Web.
            4. Device: Verify Kiosk mode is applied and NO notification icon/option/shade is shown
               on the Kiosk homescreen ('Show None').
            5. Device: Wait `KIOSK_NOTIFICATION_WAIT_S` (default `45`s, printing every `5`s) before
               exiting Kiosk so SMS/MMS/Email can be sent while notifications stay hidden in Kiosk.
            6. Device: Exit Kiosk mode with PIN, open `My Notifications`, and verify the received
               notification(s) are displayed after exiting Kiosk mode.
        """
        component_name = os.getenv("KIOSK_COMPONENT_NAME", "").strip() or None
        policy_name = (
                os.getenv("POLICY_NAME", "").strip()
                or os.getenv("KIOSK_POLICY_NAME", "").strip()
                or "dev"
        )
        default_pin = (
                os.getenv("KIOSK_PIN", "").strip()
                or os.getenv("KIOSK_DEFAULT_PIN", settings.test_data.kiosk_default_pin).strip()
                or "1234"
        )
        sync_timeout_s = int(os.getenv("KIOSK_SYNC_TIMEOUT_S", "180"))
        poll_interval_s = int(os.getenv("KIOSK_SYNC_POLL_INTERVAL_S", "10"))
        notif_wait_s = int(os.getenv("KIOSK_NOTIFICATION_WAIT_S", "45"))
        notif_prompt_interval_s = int(os.getenv("KIOSK_NOTIFICATION_PROMPT_INTERVAL_S", "5"))
        expected_apps = (
                list(settings.test_data.kiosk_whitelisted_apps)
                if os.getenv("KIOSK_WHITELISTED_APPS")
                else None
        )

        with allure.step("1. Web: Disable Show Notifications ('Show None') if enabled on Kiosk component"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                target_name, web_changed = components_page.disable_kiosk_show_notifications(
                        name=component_name,
                        enable_kiosk_if_off=True,
                        pin=default_pin,
                        whitelisted_apps=settings.test_data.kiosk_whitelisted_apps,
                        disable_schedule_if_on=True,
                )
                exit_pin = (
                        os.getenv("KIOSK_PIN", "").strip()
                        or getattr(components_page, "last_kiosk_exit_pin", "").strip()
                        or default_pin
                )
                print(
                        f"Web Kiosk Show Notifications on {target_name!r}: "
                        f"{'turned OFF and saved' if web_changed else 'already OFF (left as-is)'}; "
                        f"exit_pin={exit_pin!r}"
                )

        scout_page, web_version, synced_name, synced_version = _sync_kiosk_policy_with_device(
                logged_in_page,
                request,
                target_name=target_name,
                policy_name=policy_name,
                sync_timeout_s=sync_timeout_s,
                poll_interval_s=poll_interval_s,
                attachment_text=f"Show Notifications Disabled (changed={web_changed})\nExit PIN: {exit_pin}",
                attachment_name="Web Kiosk Show None & Policy Version",
        )

        with allure.step("4-6. Device: Verify 'Show None' in Kiosk, wait for SMS/MMS/Email, exit Kiosk, and verify My Notifications"):
                device_result = scout_page.verify_kiosk_show_none_notifications_after_exit(
                        pin=exit_pin,
                        wait_timeout_s=notif_wait_s,
                        prompt_interval_s=notif_prompt_interval_s,
                        expected_apps=expected_apps,
                )
                allure.attach(
                        f"Device TC-55 Result: {device_result}",
                        name="Device Kiosk Show None Verification",
                        attachment_type=allure.attachment_type.TEXT,
                )
                print(
                        f"E2E Kiosk Show None (TC-55) PASSED: component={target_name!r}, policy={synced_name!r}, "
                        f"web_version={web_version!r}, device_version={synced_version!r}, "
                        f"web_changed={web_changed}, device_result={device_result}"
                )






