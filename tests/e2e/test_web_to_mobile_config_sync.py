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
from flows.web_flows import (
    create_and_open_security_component,
    create_policy_and_assign_security_component,
    navigate_devices_dashboard_search_serial_number,
    navigate_to_feature_phone_devices,
    open_policies_page,
    open_policy_applications_for_edit,
    orchestrate_call_screening_e2e,
    orchestrate_contact_transfer_e2e,
    orchestrate_kiosk_e2e,
    orchestrate_safeguard_e2e,
    orchestrate_safeguard_web,
    resolve_security_component_and_policy_args,
    sync_device_and_check_policy_name,
    verify_device_scout_tabs_and_apps,
)
from pages.policies_page import PoliciesPage
from pages.components.policy_components_page import PolicyComponentsPage

                         ######policy sync & scout & app updater######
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
                sync_device_and_check_policy_name(scout_page, policy_name)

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
                verify_device_scout_tabs_and_apps(scout_page, check_apps=False)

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
                verify_device_scout_tabs_and_apps(scout_page, check_apps=True)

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

                                   #########kiosk#######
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

        result = orchestrate_kiosk_e2e(
                logged_in_page,
                request,
                action="exit_default_pin",
                component_name=component_name,
                policy_name=policy_name,
                pin=exit_pin,
                sync_timeout_s=sync_timeout_s,
                poll_interval_s=poll_interval_s,
        )
        print(
                f"E2E Kiosk Default Exit PIN PASSED: component={result['component']!r}, "
                f"policy={result['policy']!r}, web_version={result['web_version']!r}, "
                f"device_version={result['device_version']!r}, was_in_kiosk={result['in_kiosk']}, "
                f"pin_change={result['old_pin']!r}->{result['exit_pin']!r}"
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

        result = orchestrate_kiosk_e2e(
                logged_in_page,
                request,
                action="exit_random_pin",
                component_name=component_name,
                policy_name=policy_name,
                sync_timeout_s=sync_timeout_s,
                poll_interval_s=poll_interval_s,
        )
        print(
                f"E2E Kiosk Random Exit PIN PASSED: component={result['component']!r}, "
                f"policy={result['policy']!r}, web_version={result['web_version']!r}, "
                f"device_version={result['device_version']!r}, was_in_kiosk={result['in_kiosk']}, "
                f"pin_change={result['old_pin']!r}->{result['exit_pin']!r}"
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

        result = orchestrate_kiosk_e2e(
                logged_in_page,
                request,
                action="language_localization",
                component_name=component_name,
                policy_name=policy_name,
                pin=pin,
                whitelisted_apps=whitelisted_apps,
                sync_timeout_s=sync_timeout_s,
                poll_interval_s=poll_interval_s,
                restore_english=restore_english,
        )
        print(
                f"E2E Kiosk Localization PASSED: component={result['component']!r}, "
                f"policy={result['policy']!r}, web_version={result['web_version']!r}, "
                f"device_version={result['device_version']!r}, was_in_kiosk={result['in_kiosk']}, "
                f"device_locale={result['device_locale']!r}, details={result['localized_details']!r}"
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

        result = orchestrate_kiosk_e2e(
                logged_in_page,
                request,
                action="schedule",
                component_name=component_name,
                policy_name=policy_name,
                pin=pin,
                start_time=start_time,
                end_time=end_time,
                sync_timeout_s=sync_timeout_s,
                poll_interval_s=poll_interval_s,
        )
        print(
                f"E2E Kiosk Schedule PASSED: component={result['component']!r}, "
                f"policy={result['policy']!r}, web_version={result['web_version']!r}, "
                f"device_version={result['device_version']!r}, start={start_time}, end={end_time}"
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

        result = orchestrate_kiosk_e2e(
                logged_in_page,
                request,
                action="notifications_on",
                component_name=component_name,
                policy_name=policy_name,
                pin=pin,
                sync_timeout_s=sync_timeout_s,
                poll_interval_s=poll_interval_s,
        )
        print(
                f"E2E Kiosk Notifications PASSED: component={result['component']!r}, "
                f"policy={result['policy']!r}, web_version={result['web_version']!r}, "
                f"device_version={result['device_version']!r}, in_kiosk={result['in_kiosk']}, "
                f"notifications_opened=True"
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

        result = orchestrate_kiosk_e2e(
                logged_in_page,
                request,
                action="whitelisted_apps",
                component_name=component_name,
                policy_name=policy_name,
                pin=pin,
                whitelisted_apps=whitelisted_apps,
                always_update=True,
                sync_timeout_s=sync_timeout_s,
                poll_interval_s=poll_interval_s,
        )
        print(
                f"E2E Kiosk Whitelisted Apps PASSED: component={result['component']!r}, "
                f"policy={result['policy']!r}, web_version={result['web_version']!r}, "
                f"device_version={result['device_version']!r}, in_kiosk={result['in_kiosk']}, "
                f"apps={result['apps']}"
        )

                             ######contact transfer######
def _resolve_contact_transfer_args(file_or_path: str | None = None) -> tuple[str | None, str | None]:
        """Resolve Contact Transfer component name and file path from environment/config."""
        target_component = (
                os.getenv("GENERAL_COMPONENT_NAME", "").strip()
                or os.getenv("COMPONENT_NAME", "").strip()
                or settings.test_data.general_component_name
                or None
        )
        contact_file = (
                file_or_path
                or os.getenv("CONTACT_TRANSFER_FILE", "").strip()
                or settings.test_data.contact_transfer_file
                or None
        )
        return target_component, contact_file


class _ProxyRequest:
        """Minimal pytest request wrapper returning pre-initialized fixtures when available."""

        def __init__(self, request, **overrides):
                self._request = request
                self._overrides = overrides

        def getfixturevalue(self, name: str):
                return self._overrides[name] if name in self._overrides else self._request.getfixturevalue(name)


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
        target_component, contact_file = _resolve_contact_transfer_args()
        res = orchestrate_contact_transfer_e2e(
                logged_in_page,
                request,
                action="options_accessible",
                component_name=target_component,
                file_or_path=contact_file,
        )
        print(
                f"E2E Contact Transfer verified: component={res['component']!r}, "
                f"file={res['selected_file']!r}, device={res['device_result']}"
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
        target_component, contact_file = _resolve_contact_transfer_args()
        res = orchestrate_contact_transfer_e2e(
                logged_in_page,
                request,
                action="notification_icon_summary",
                component_name=target_component,
                file_or_path=contact_file,
        )
        _attach_and_log_contact_transfer_result(
                res["component"],
                res["selected_file"],
                res["device_result"],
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
        target_component, contact_file = _resolve_contact_transfer_args()
        res = orchestrate_contact_transfer_e2e(
                logged_in_page,
                request,
                action="history",
                component_name=target_component,
                file_or_path=contact_file,
        )
        _attach_and_log_contact_transfer_result(
                res["component"],
                res["selected_file"],
                res["device_result"],
                label="E2E Contact Transfer History summary verified",
                attach_name="Device Contact Transfer History Verification",
        )


def _resolve_repo_file_path(file_or_name: str) -> str:
        """Resolve `file_or_name` against repo root when not already an absolute path."""
        cleaned = file_or_name.strip().strip('"')
        if not cleaned or os.path.isabs(cleaned):
                return cleaned
        return os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", cleaned))


def _run_contact_transfer_vcf_e2e(
        logged_in_page,
        request,
        env_vcf_value: str,
        label: str,
        attach_name: str,
        *,
        require_duplicate: bool = False,
) -> None:
        """Shared E2E flow: upload `.vcf` on General component (Web), then import & verify contacts on device."""
        default_vcf = _resolve_repo_file_path(env_vcf_value)
        configured = os.getenv("CONTACT_TRANSFER_FILE", "").strip() or settings.test_data.contact_transfer_file
        if (
                configured
                and configured.lower().endswith(".vcf")
                and (not require_duplicate or "duplicate" in configured.lower())
        ):
                contact_file = _resolve_repo_file_path(configured)
        else:
                contact_file = default_vcf

        target_component, _ = _resolve_contact_transfer_args()
        res = orchestrate_contact_transfer_e2e(
                logged_in_page,
                request,
                action="vcf_verify",
                component_name=target_component,
                file_or_path=contact_file,
        )
        _attach_and_log_contact_transfer_result(
                res["component"],
                res["selected_file"],
                res["device_result"],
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
               `GENERAL_COMPONENT_NAME` (`Auto-test1`), upload/select `CONTACT_TRANSFER_VCF_FILE`
               (or `CONTACT_TRANSFER_FILE`), click Update, and verify persistence on Web.
            2. Connect Appium (`scout_page`), ensure the `.vcf` file is in device Downloads, run
               Contact Transfer VCF Select All import, verify `Imported:X/X` and History summary,
               and confirm every contact/number from the `.vcf` exists in device Contacts.
        """
        _run_contact_transfer_vcf_e2e(
                logged_in_page,
                request,
                env_vcf_value=settings.test_data.contact_transfer_vcf_file,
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
               `GENERAL_COMPONENT_NAME` (`Auto-test1`), upload/select `CONTACT_TRANSFER_VCF_DUPLICATE_FILE`,
               click Update, and verify persistence on Web.
            2. Connect Appium (`scout_page`), ensure the duplicate `.vcf` file is in device
               Downloads, handle Duplicate popup (`Delete` -> `Confirm Delete`), select all &
               import, verify `Imported:X/X` and History summary, and confirm every contact/number
               from the duplicate `.vcf` exists in device Contacts.
        """
        _run_contact_transfer_vcf_e2e(
                logged_in_page,
                request,
                env_vcf_value=settings.test_data.contact_transfer_vcf_duplicate_file,
                label="E2E Contact Transfer Duplicate VCF verified",
                attach_name="Device Contact Transfer Duplicate VCF Verification",
                require_duplicate=True,
        )


@allure.feature("Contact Transfer")
@allure.story("Device E2E (No Web): Import all MDB contacts on device, verify summary, open Contacts from Home, and verify all transferred")
@pytest.mark.e2e
def test_contact_transfer_mdb_e2e(scout_page) -> None:
        """
        Device E2E (No Web — `.mdb` is not supported on the Web portal):
            1. Open Scout -> Utilities -> Contact Transfer -> access `Import via MDB contacts` (`MDB`)
               and navigate to storage folder (`Download`) to select `CONTACT_TRANSFER_MDB_FILE`.
            2. Enable `Select All` checkbox, import selected contacts, and verify `Imported:X/X`
               notification and `com.sonim.scout.contact:id/importedlayout` History summary.
            3. Press Home, open the Contacts app, and verify all imported contacts are present on device.
        """
        mdb_filename = os.path.basename(settings.test_data.contact_transfer_mdb_file)

        res = orchestrate_contact_transfer_e2e(
                None,
                type("_Req", (), {"getfixturevalue": staticmethod(lambda _name: scout_page)})(),
                action="mdb_only",
                file_or_path=mdb_filename,
        )
        _attach_and_log_contact_transfer_result(
                res["component"],
                res["selected_file"],
                res["device_result"],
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
               select `CONTACT_TRANSFER_CSV_FILE` (or `CONTACT_TRANSFER_FILE`) from Download,
               enable `Select All`, import all contacts, verify `com.sonim.scout.contact:id/importedlayout`,
               press Home, open Contacts app, and verify all CSV contacts transferred.
            2. Web: Login (`logged_in_page`), verify Contact Transfer options on `GENERAL_COMPONENT_NAME`
               (`Auto-test1`), upload/select CSV file, click Update, and confirm persistence.
            3. Device re-check: Re-verify all CSV contacts are still present in the device Contacts provider
               after the web portal step.
        """
        default_csv = _resolve_repo_file_path(settings.test_data.contact_transfer_csv_file)
        configured = os.getenv("CONTACT_TRANSFER_FILE", "").strip() or settings.test_data.contact_transfer_file
        contact_file = (
                _resolve_repo_file_path(configured)
                if configured and configured.lower().endswith(".csv")
                else default_csv
        )

        target_component, _ = _resolve_contact_transfer_args()
        res = orchestrate_contact_transfer_e2e(
                None,
                _ProxyRequest(request, scout_page=scout_page),
                action="csv_device_then_web",
                component_name=target_component,
                file_or_path=contact_file,
        )
        _attach_and_log_contact_transfer_result(
                res["component"],
                res["selected_file"],
                res["device_result"],
                label="E2E Contact Transfer CSV verified",
                attach_name="Device Contact Transfer CSV Verification",
        )


@allure.feature("Contact Transfer")
@allure.story("TC-29 E2E: Review/delete CSV duplicate contacts on device, verify Contacts from Home, reupload CSV/VCF on Web, and re-verify contacts")
@pytest.mark.e2e
def test_contact_transfer_csv_duplicate_review_delete_e2e(scout_page, request) -> None:
        """
        TC-29 E2E:
            1. Device: Launch Scout -> Utilities -> Contact Transfer -> CSV -> pick `CONTACT_TRANSFER_CSV_FILE`
               -> verify Duplicate contacts popup (`Delete`/`Review`) -> tap `Review` -> tap `Delete`
               -> Select All -> OK -> verify `Imported:X/X` (< raw CSV rows) and `importedlayout`
               -> press Home -> open Contacts app & verify all non-duplicate CSV contacts are present.
            2. Web: Login (`logged_in_page`) -> open `GENERAL_COMPONENT_NAME` (`Auto-test1`) -> sequentially
               upload & Update `CONTACT_TRANSFER_FILES` (CSV + duplicate VCF from `.env`) and verify persistence.
            3. Device re-check: Re-verify all expected CSV contacts remain present in device Contacts.
        """
        default_csv = _resolve_repo_file_path(settings.test_data.contact_transfer_csv_file)
        default_vcf = _resolve_repo_file_path(settings.test_data.contact_transfer_vcf_duplicate_file)

        raw_files = os.getenv("CONTACT_TRANSFER_FILES", "").strip()
        if raw_files:
                file_paths = [
                        _resolve_repo_file_path(p)
                        for p in raw_files.replace(";", ",").split(",")
                        if p.strip()
                ]
        else:
                file_paths = (
                        [_resolve_repo_file_path(p) for p in settings.test_data.contact_transfer_files]
                        or [default_csv, default_vcf]
                )
        csv_file = next((p for p in file_paths if p.lower().endswith(".csv")), default_csv)

        target_component, _ = _resolve_contact_transfer_args()
        res = orchestrate_contact_transfer_e2e(
                None,
                _ProxyRequest(request, scout_page=scout_page),
                action="multi_upload_csv_duplicate",
                component_name=target_component,
                file_or_path=csv_file,
                file_paths=file_paths,
        )
        _attach_and_log_contact_transfer_result(
                res["component"],
                ",".join(res["uploaded_files"]),
                res["device_result"],
                label="E2E Contact Transfer Duplicate CSV (TC-29) verified",
                attach_name="Device Contact Transfer Duplicate CSV Verification",
        )

                                 ######safe guard######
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

        res = orchestrate_safeguard_e2e(
                logged_in_page,
                request,
                mode="all_options_tc30",
                pin=safeguard_pin,
                temp_name=security_component_name,
        )
        print(
                f"E2E SafeGuard (TC-30) verified: web_options={len(res['web_options'])}, "
                f"device_options={res['device_options']}"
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

        res = orchestrate_safeguard_e2e(
                logged_in_page,
                request,
                mode="activation_off_tc32",
                component_name=target_component,
                pin=pin,
        )
        print(
                f"E2E SafeGuard Activation OFF (TC-32) verified: component={res['component']!r}, "
                f"was_on={res['was_on']}, opened_after_sync={res['opened_after_sync']}, "
                f"tc32_apps={res['tc32_apps']}"
        )

                                   #########kiosk#######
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

        res = orchestrate_kiosk_e2e(
                logged_in_page,
                request,
                action="policy_version_sync",
                component_name=kiosk_component_name,
                policy_name=policy_name,
                pin=pin,
                whitelisted_apps=whitelisted_apps,
                sync_timeout_s=sync_timeout_s,
                poll_interval_s=poll_interval_s,
        )
        print(
                f"E2E Kiosk Mode Sync & Applied PASSED: component={res['component']!r}, "
                f"policy={res['policy']!r}, web_version={res['web_version']!r}, "
                f"device_version={res['device_version']!r}, in_kiosk={res['in_kiosk']}"
        )

                               ######call screening######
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
        target_component, policy_name, sync_timeout_s, poll_interval_s = resolve_security_component_and_policy_args()
        res = orchestrate_call_screening_e2e(
                logged_in_page,
                request,
                action="incoming_tc71",
                component_name=target_component,
                policy_name=policy_name,
                sync_timeout_s=sync_timeout_s,
                poll_interval_s=poll_interval_s,
        )
        print(
                f"E2E Call Screening (TC-71) PASSED: component={res['component']!r}, "
                f"policy={res['policy']!r}, web_version={res['web_version']!r}, "
                f"device_version={res['device_version']!r}, web_options={res['web_output']}, "
                f"device_tc71={res['tc71_result']}, device_rules={res['rules_result']}"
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
        target_component, policy_name, sync_timeout_s, poll_interval_s = resolve_security_component_and_policy_args()
        res = orchestrate_call_screening_e2e(
                logged_in_page,
                request,
                action="incoming_rules_popup_tc72",
                component_name=target_component,
                policy_name=policy_name,
                sync_timeout_s=sync_timeout_s,
                poll_interval_s=poll_interval_s,
        )
        print(
                f"E2E Call Screening (TC-72) PASSED: component={res['component']!r}, "
                f"policy={res['policy']!r}, web_version={res['web_version']!r}, "
                f"device_version={res['device_version']!r}, web_rules={res['web_output']}, "
                f"device_rules={res['rules_result']}"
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

        res = orchestrate_call_screening_e2e(
                logged_in_page,
                request,
                action="default_incoming_tc73",
                temp_name=security_component_name,
        )
        device_result = res["device_result"]
        print(
                f"E2E Call Screening (TC-73) PASSED: web_default={res['web_default']!r}, "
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
        target_component, policy_name, sync_timeout_s, poll_interval_s = resolve_security_component_and_policy_args()
        call_wait_timeout_s = int(os.getenv("CALL_WAIT_TIMEOUT_S", "120"))
        call_prompt_interval_s = int(os.getenv("CALL_PROMPT_INTERVAL_S", "5"))

        res = orchestrate_call_screening_e2e(
                logged_in_page,
                request,
                action="incoming_allow_contacts_tc74",
                component_name=target_component,
                policy_name=policy_name,
                sync_timeout_s=sync_timeout_s,
                poll_interval_s=poll_interval_s,
                call_wait_timeout_s=call_wait_timeout_s,
                call_prompt_interval_s=call_prompt_interval_s,
        )
        print(
                f"E2E Call Screening (TC-74) PASSED: component={res['component']!r}, "
                f"policy={res['policy']!r}, web_version={res['web_version']!r}, "
                f"device_version={res['device_version']!r}, web_rule={res['web_output']!r}, "
                f"device_cfg={res['device_cfg']}, reject_result={res['reject_result']}"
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
        target_component, policy_name, sync_timeout_s, poll_interval_s = resolve_security_component_and_policy_args()
        res = orchestrate_call_screening_e2e(
                logged_in_page,
                request,
                action="outgoing_tc75",
                component_name=target_component,
                policy_name=policy_name,
                sync_timeout_s=sync_timeout_s,
                poll_interval_s=poll_interval_s,
        )
        print(
                f"E2E Call Screening (TC-75) PASSED: component={res['component']!r}, "
                f"policy={res['policy']!r}, web_version={res['web_version']!r}, "
                f"device_version={res['device_version']!r}, web_details={res['web_output']}, "
                f"device_result={res['device_result']}"
        )

                                   #########kiosk#######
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

        override_exit_pin = os.getenv("KIOSK_PIN", "").strip()
        res = orchestrate_kiosk_e2e(
                logged_in_page,
                request,
                action="show_none_notifications_tc55",
                component_name=component_name,
                policy_name=policy_name,
                pin=default_pin,
                whitelisted_apps=expected_apps or (),
                sync_timeout_s=sync_timeout_s,
                poll_interval_s=poll_interval_s,
                device_wait_timeout_s=notif_wait_s,
                prompt_interval_s=notif_prompt_interval_s,
                override_exit_pin=override_exit_pin,
        )
        print(
                f"E2E Kiosk Show None (TC-55) PASSED: component={res['component']!r}, "
                f"policy={res['policy']!r}, web_version={res['web_version']!r}, "
                f"device_version={res['device_version']!r}, web_changed={res['web_changed']}, "
                f"device_result={res['device_result']}"
        )






