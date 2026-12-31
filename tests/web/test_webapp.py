import os
import time

import allure
import pytest
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from config import settings
from flows.web_flows import (
    create_and_open_kiosk_component,
    create_and_open_security_component,
    create_policy_and_assign_kiosk_component,
    create_policy_and_assign_security_component,
    navigate_devices_dashboard_search_serial_number,
    navigate_to_feature_phone_devices,
    open_policy_applications_for_edit,
    orchestrate_contact_transfer_web,
)
from pages.components.sidebar_menu import SidebarMenu
from pages.policies_page import PoliciesPage
from pages.components.policy_components_page import PolicyComponentsPage


                             ######policy components######
@allure.feature("Policy Components")
@allure.story("Security Component — Developer Options & USB Debugging")
# @pytest.mark.regression
@pytest.mark.web
def test_check_policy_version_matches(logged_in_page):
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

                                   #########kiosk#######
@allure.feature("Kiosk Mode")
@allure.story("Enterprise Admin can create and enable Kiosk Mode via web portal")
@pytest.mark.web
def test_enable_kiosk_mode_via_web(logged_in_page):
        """
        Test Steps:
            1. Login as Enterprise Admin (`logged_in_page`).
            2. Go to Management > Feature Phone > Policy Components.
            3. Create a Kiosk component, enable Kiosk Mode, configure PIN + app list, and Update.
            4. Verify Kiosk Mode remains enabled on the saved component.
            5. Create a Policy, attach the Kiosk component under Kiosk tab, Update, and verify.

        Expected Results:
            Portal allows creating, enabling, saving, and attaching Kiosk Mode to a policy;
            fails immediately if Kiosk option is unavailable or fails to save.
        """
        suffix = int(time.time())
        custom_component = os.getenv("KIOSK_COMPONENT_NAME", "").strip()
        custom_policy = os.getenv("POLICY_NAME", "").strip()
        kiosk_component_name = custom_component or f"Automation-Kiosk-Comp-{suffix}"
        kiosk_policy_name = custom_policy or f"Automation-Kiosk-Policy-{suffix}"
        pin = (
                os.getenv("KIOSK_EXIT_PIN", "").strip()
                or os.getenv("KIOSK_DEFAULT_PIN", settings.test_data.kiosk_default_pin).strip()
                or "1234"
        )
        whitelisted_apps = settings.test_data.kiosk_whitelisted_apps

        with allure.step("Navigate to Feature Phone and configure/enable Kiosk Policy Component"):
                navigate_to_feature_phone_devices(logged_in_page)
                if custom_component:
                        SidebarMenu(logged_in_page).open_policy_components()
                        components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                        components_page.search_security_component_name(kiosk_component_name)
                        comp_row = logged_in_page.locator(f"//tr[.//td[@title='{kiosk_component_name}']]").first
                        try:
                                comp_row.wait_for(state="visible", timeout=3000)
                        except PlaywrightTimeoutError:
                                components_page.create_kiosk_component(kiosk_component_name)
                        components_page.open_component_for_configuration(kiosk_component_name)
                        components_page.enable_kiosk_mode(
                                whitelisted_apps=whitelisted_apps,
                                pin=pin,
                                touch_other_settings=False,
                        )
                        print(
                                f"PASS: Kiosk Mode is successfully enabled "
                                f"(component={kiosk_component_name!r}, pin={pin!r})."
                        )
                        return
                else:
                        components_page = create_and_open_kiosk_component(logged_in_page, kiosk_component_name)
                        components_page.enable_kiosk_mode(whitelisted_apps=whitelisted_apps, pin=pin)
                        components_page.verify_kiosk_enabled(kiosk_component_name, expected_apps=whitelisted_apps)

        with allure.step("Configure/attach Kiosk component on Policy, save, verify, and return to Policies"):
                if custom_policy:
                        SidebarMenu(logged_in_page).open_policies()
                        policies_page = PoliciesPage(logged_in_page).verify_loaded()
                        policies_page.search_policy(kiosk_policy_name)
                        pol_row = logged_in_page.locator(f"//tr[.//td[@title='{kiosk_policy_name}']]").first
                        try:
                                pol_row.wait_for(state="visible", timeout=3000)
                        except PlaywrightTimeoutError:
                                policies_page.create_policy(kiosk_policy_name)
                        policies_page.open_policy_for_configuration(kiosk_policy_name)
                        policies_page.attach_custom_kiosk_component(kiosk_component_name)
                else:
                        policies_page = create_policy_and_assign_kiosk_component(
                                logged_in_page, kiosk_policy_name, kiosk_component_name
                        )
                policies_page.verify_kiosk_component_attached(kiosk_policy_name, kiosk_component_name)
                SidebarMenu(logged_in_page).open_policies()
                PoliciesPage(logged_in_page).verify_loaded()
                print(
                        f"PASS: Kiosk Mode is successfully enabled "
                        f"(component={kiosk_component_name!r}, policy={kiosk_policy_name!r})."
                )


@allure.feature("Kiosk Mode")
@allure.story("Show Notifications checkbox is ticked under Kiosk View Design")
@pytest.mark.web
def test_kiosk_show_notifications_enabled(logged_in_page):
        """
        Test Steps:
            1. Login as Enterprise Admin (`logged_in_page`).
            2. Navigate to Management > Feature Phone > Policy Components.
            3. Open target Kiosk component (`KIOSK_COMPONENT_NAME` or newest Kiosk row).
            4. If Enable Kiosk is OFF, turn it ON; ensure 'Show Notifications' is ON, click
               Update if changed, and verify it remains ON (without touching Policies).

        Expected Results:
            Passes once Enable Kiosk and 'Show Notifications' are ON and saved cleanly.
        """
        target_component = os.getenv("KIOSK_COMPONENT_NAME", "").strip() or None
        pin = (
                os.getenv("KIOSK_EXIT_PIN", "").strip()
                or os.getenv("KIOSK_DEFAULT_PIN", settings.test_data.kiosk_default_pin).strip()
                or "1234"
        )

        with allure.step("Open Kiosk component, ensure Kiosk + Show Notifications are ON, and save"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                checked_name = components_page.enable_kiosk_show_notifications(
                        name=target_component,
                        enable_kiosk_if_off=True,
                        pin=pin,
                        whitelisted_apps=settings.test_data.kiosk_whitelisted_apps,
                )

        print(f"'Show Notifications' is ON/checked in Kiosk component {checked_name!r}.")


@allure.feature("Kiosk Mode")
@allure.story("TC-55: Show Notifications checkbox is disabled/unchecked ('Show None') under Kiosk View Design")
@pytest.mark.web
def test_kiosk_show_notifications_disabled(logged_in_page):
        """
        Test Steps:
            1. Login as Enterprise Admin (`logged_in_page`).
            2. Navigate to Management > Feature Phone > Policy Components.
            3. Open target Kiosk component (`KIOSK_COMPONENT_NAME` or newest Kiosk row).
            4. If Enable Kiosk is OFF, turn it ON; if 'Show Notifications' is enabled, uncheck it
               and click Update to save ('Show None'); if already disabled, leave it as-is.

        Expected Results:
            Passes once Enable Kiosk is ON and 'Show Notifications' is OFF/unchecked.
        """
        target_component = os.getenv("KIOSK_COMPONENT_NAME", "").strip() or None
        pin = (
                os.getenv("KIOSK_EXIT_PIN", "").strip()
                or os.getenv("KIOSK_DEFAULT_PIN", settings.test_data.kiosk_default_pin).strip()
                or "1234"
        )

        with allure.step("Open Kiosk component, disable Show Notifications if enabled (leave if already OFF), and verify"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                comp_name, changed = components_page.disable_kiosk_show_notifications(
                        name=target_component,
                        enable_kiosk_if_off=True,
                        pin=pin,
                        whitelisted_apps=settings.test_data.kiosk_whitelisted_apps,
                )

        if changed:
                print(f"'Show Notifications' was ON -> disabled ('Show None') and saved in Kiosk component {comp_name!r}.")
        else:
                print(f"'Show Notifications' was already OFF/disabled ('Show None') in Kiosk component {comp_name!r} — left as-is.")


@allure.feature("Kiosk Mode")
@allure.story("Configured whitelisted apps are listed under Kiosk App Icon Order")
@pytest.mark.web
def test_kiosk_whitelisted_apps_listed(logged_in_page):
        """
        Test Steps:
            1. Login as Enterprise Admin (`logged_in_page`).
            2. Navigate to Management > Feature Phone > Policy Components.
            3. Open the target Kiosk component (`KIOSK_COMPONENT_NAME` env var, or newest Kiosk row).
            4. If Enable Kiosk is OFF, turn it ON; expand App Icon Order, add any missing
               `KIOSK_WHITELISTED_APPS`, click Update if changed, and verify all apps are listed.
            5. Open `Policies` -> `POLICY_NAME` (default `'dev'`), attach `checked_name` under Kiosk
               tab, click Update (if enabled), and verify attachment.

        Expected Results:
            Passes once Enable Kiosk is ON, every app in `KIOSK_WHITELISTED_APPS` is listed, and
            the target Policy is updated with the Kiosk component attached.
        """
        target_component = os.getenv("KIOSK_COMPONENT_NAME", "").strip() or None
        target_policy = os.getenv("POLICY_NAME", "").strip() or "dev"
        expected_apps = settings.test_data.kiosk_whitelisted_apps
        pin = (
                os.getenv("KIOSK_EXIT_PIN", "").strip()
                or os.getenv("KIOSK_DEFAULT_PIN", settings.test_data.kiosk_default_pin).strip()
                or "1234"
        )

        with allure.step("Open Kiosk component, ensure ON, add missing whitelisted apps, and save"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                checked_name = components_page.ensure_kiosk_whitelisted_apps(
                        whitelisted_apps=expected_apps,
                        name=target_component,
                        enable_kiosk_if_off=True,
                        pin=pin,
                )

        with allure.step(f"Attach '{checked_name}' to policy '{target_policy}', update, and verify"):
                SidebarMenu(logged_in_page).open_policies()
                policies_page = PoliciesPage(logged_in_page).verify_loaded()
                policies_page.refresh_policy_version(target_policy, kiosk_component_name=checked_name)
                policies_page.verify_kiosk_component_attached(target_policy, checked_name)
                SidebarMenu(logged_in_page).open_policies()
                PoliciesPage(logged_in_page).verify_loaded()
                print(
                        f"Whitelisted apps {list(expected_apps)} are listed in Kiosk component "
                        f"{checked_name!r} and policy {target_policy!r} is updated."
                )


@allure.feature("Kiosk Mode")
@allure.story("Enable Kiosk Schedule is ON and Start/End times can be configured and saved")
@pytest.mark.web
def test_kiosk_schedule_set_time(logged_in_page):
        """
        Test Steps:
            1. Login as Enterprise Admin (`logged_in_page`).
            2. Navigate to Management > Feature Phone > Policy Components.
            3. Open the target Kiosk component (`KIOSK_COMPONENT_NAME`, or newest Kiosk row).
            4. Check 'Enable Kiosk Schedule' (fail immediately if OFF).
            5. Set `KIOSK_START_TIME` and `KIOSK_END_TIME`, click Update, and verify persistence.

        Expected Results:
            Fails immediately if Enable Kiosk Schedule is OFF; otherwise sets Start/End times,
            saves, and passes after confirming both persisted.
        """
        target_component = os.getenv("KIOSK_COMPONENT_NAME", "").strip() or None
        start_time = settings.test_data.kiosk_start_time
        end_time = settings.test_data.kiosk_end_time
        assert start_time and end_time, (
                "Set KIOSK_START_TIME and KIOSK_END_TIME (24-hour 'HH:MM', e.g. '09:30' and '18:30')."
        )

        with allure.step("Verify Enable Kiosk Schedule is ON and configure Start/End times"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                checked_name = components_page.set_kiosk_schedule_times(
                        start_time=start_time,
                        end_time=end_time,
                        name=target_component,
                )
                print(
                        f"Kiosk Schedule set cleanly on {checked_name!r}: "
                        f"Start={start_time}, End={end_time}."
                )


@allure.feature("Kiosk Mode")
@allure.story("TC-58: Enable Kiosk if OFF, set a random Exit PIN, update, and verify persistence")
@pytest.mark.web
def test_kiosk_set_exit_pin(logged_in_page):
        """
        Test Steps (TC 58):
            1. Login as Enterprise Admin (`logged_in_page`).
            2. Navigate to Management > Feature Phone > Policy Components.
            3. Open target Kiosk component (`KIOSK_COMPONENT_NAME` or newest Kiosk row).
            4. If 'Enable Kiosk' is OFF, turn it ON; generate a new random 4-digit PIN
               different from the current Exit PIN, click Update, and verify persistence.

        Expected Results:
            Random Exit PIN is saved and verified upon reopening the component.
        """
        target_component = os.getenv("KIOSK_COMPONENT_NAME", "").strip() or None

        with allure.step("Open Kiosk component, ensure ON, set random Exit PIN, update, and verify"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                checked_name, old_pin, new_pin = components_page.set_random_kiosk_exit_pin(
                        name=target_component,
                        enable_kiosk_if_off=True,
                        whitelisted_apps=settings.test_data.kiosk_whitelisted_apps,
                )
                print(
                        f"Kiosk Mode Exit PIN updated randomly ({old_pin!r} -> {new_pin!r}) "
                        f"on component {checked_name!r}."
                )


@allure.feature("Kiosk Mode")
@allure.story("Kiosk mode default PIN is set to KIOSK_DEFAULT_PIN (1234) and verified on web")
@pytest.mark.web
def test_kiosk_default_pin(logged_in_page):
        """
        Test Steps (TC 59):
            1. Login as Enterprise Admin (`logged_in_page`).
            2. Navigate to Management > Feature Phone > Policy Components.
            3. Open the target Kiosk component (`KIOSK_COMPONENT_NAME`, or newest Kiosk row).
            4. Verify 'Enable Kiosk' is ON (fail immediately if OFF).
            5. Set `Kiosk Mode Exit PIN*` to `KIOSK_DEFAULT_PIN` (default '1234' from env),
               click Update, and verify the default PIN is shown after reopening.

        Expected Results:
            Fails immediately if Enable Kiosk is OFF; otherwise saves `KIOSK_DEFAULT_PIN`
            and passes after confirming it is displayed on the component.
        """
        target_component = os.getenv("KIOSK_COMPONENT_NAME", "").strip() or None
        default_pin = os.getenv("KIOSK_DEFAULT_PIN", settings.test_data.kiosk_default_pin).strip()
        assert default_pin, "Set KIOSK_DEFAULT_PIN (e.g. '1234') in env."

        with allure.step("Verify Enable Kiosk is ON and set/verify Kiosk default PIN"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                checked_name = components_page.set_kiosk_exit_pin(
                        pin=default_pin,
                        name=target_component,
                )
                print(
                        f"Kiosk default PIN {default_pin!r} is set and verified on component {checked_name!r}."
                )

                             ######contact transfer######

@allure.feature("Contact Transfer")
@allure.story("All options accessible in Contact Transfer section and file can be uploaded/selected and saved")
@pytest.mark.web
def test_contact_transfer_upload_web(logged_in_page):
        """
        Test Steps:
            1. Login as Enterprise Admin (`logged_in_page`).
            2. Navigate to Management > Feature Phone > Policy Components.
            3. Open the target General component (`GENERAL_COMPONENT_NAME` / `COMPONENT_NAME`,
               or newest General row).
            4. Verify Contact Transfer options are accessible (`Download sample template`,
               `Upload Contact Transfer File` select box, `File Manager` search input, upload dropzone,
               file list, Cancel/Select buttons).
            5. Upload `CONTACT_TRANSFER_FILE` (if local path) or select a file from File Manager,
               click Update, and verify persistence on reopen.
        """
        with allure.step("Verify Contact Transfer options accessible and upload/select file on General component"):
                comp_name, selected_file = orchestrate_contact_transfer_web(
                        logged_in_page,
                        action="upload_or_select",
                )
                print(
                        f"Contact Transfer file {selected_file!r} verified, selected/uploaded, and persisted "
                        f"on General component {comp_name!r}."
                )


@allure.feature("Contact Transfer")
@allure.story("TC-24 Web: Open General component, access Upload Contact Transfer File, upload .vcf file from env, Update, and verify persistence")
@pytest.mark.web
def test_contact_transfer_vcf_upload_web(logged_in_page):
        """
        Test Steps (TC 24 - Web):
            1. Login to Mambo IoT via `logged_in_page` (using BASE_URL/PORTAL_USERNAME/PORTAL_PASSWORD from `.env`).
            2. Run merged `orchestrate_contact_transfer_web(..., action="upload_vcf")` to open
               `GENERAL_COMPONENT_NAME` from `.env`, access `Upload Contact Transfer File`, upload
               `CONTACT_TRANSFER_VCF_FILE` (or `.vcf` `CONTACT_TRANSFER_FILE`) from `.env`, click
               Update, and verify persistence.
        """
        with allure.step("Open General component and upload .vcf contact file from .env via merged Contact Transfer flow"):
                comp_name, uploaded_file = orchestrate_contact_transfer_web(
                        logged_in_page,
                        action="upload_vcf",
                )
                print(
                        f"TC-24 VCF Contact Transfer uploaded, updated, and verified persisted: "
                        f"component={comp_name!r}, file={uploaded_file!r}."
                )


@allure.feature("Contact Transfer")
@allure.story("TC-25 Web: Open General component, access Upload Contact Transfer File, upload duplicate .vcf file from env, Update, and verify persistence")
@pytest.mark.web
def test_contact_transfer_vcf_duplicate_upload_web(logged_in_page):
        """
        Test Steps (TC 25 - Web):
            1. Login to Mambo IoT via `logged_in_page` (credentials & BASE_URL from `.env`).
            2. Run merged `orchestrate_contact_transfer_web(..., action="upload_vcf_duplicate")` to
               open `GENERAL_COMPONENT_NAME` from `.env`, access `Upload Contact Transfer File`,
               upload `CONTACT_TRANSFER_VCF_DUPLICATE_FILE` from `.env`, click Update, and verify persistence.
        """
        with allure.step("Open General component and upload duplicate .vcf file from .env via merged Contact Transfer flow"):
                comp_name, uploaded_file = orchestrate_contact_transfer_web(
                        logged_in_page,
                        action="upload_vcf_duplicate",
                )
                print(
                        f"TC-25 Duplicate VCF Contact Transfer uploaded, updated, and verified persisted: "
                        f"component={comp_name!r}, file={uploaded_file!r}."
                )


@allure.feature("Contact Transfer")
@allure.story("TC-28 Web: Open General component, access Upload Contact Transfer File, upload .csv file from env, Update, and verify persistence")
@pytest.mark.web
def test_contact_transfer_csv_upload_web(logged_in_page):
        """
        Test Steps (TC 28 - Web):
            1. Login to Mambo IoT via `logged_in_page` (credentials & BASE_URL from `.env`).
            2. Run merged `orchestrate_contact_transfer_web(..., action="upload_csv")` to open
               `GENERAL_COMPONENT_NAME` from `.env`, access `Upload Contact Transfer File`, upload
               `CONTACT_TRANSFER_CSV_FILE` (or `.csv` `CONTACT_TRANSFER_FILE`) from `.env`, click
               Update, and verify persistence.
        """
        with allure.step("Open General component and upload .csv contact file from .env via merged Contact Transfer flow"):
                comp_name, uploaded_file = orchestrate_contact_transfer_web(
                        logged_in_page,
                        action="upload_csv",
                )
                print(
                        f"TC-28 CSV Contact Transfer uploaded, updated, and verified persisted: "
                        f"component={comp_name!r}, file={uploaded_file!r}."
                )


@allure.feature("Contact Transfer")
@allure.story("TC-29 Web: Open General component, access Upload Contact Transfer File, upload duplicate .csv file from env, Update, and verify persistence")
@pytest.mark.web
def test_contact_transfer_csv_duplicate_upload_web(logged_in_page):
        """
        Test Steps (TC 29 - Web):
            1. Login to Mambo IoT via `logged_in_page` (credentials & BASE_URL from `.env`).
            2. Run merged `orchestrate_contact_transfer_web(..., action="upload_csv_duplicate")` to
               open `GENERAL_COMPONENT_NAME` from `.env`, access `Upload Contact Transfer File`,
               upload `CONTACT_TRANSFER_CSV_DUPLICATE_FILE` from `.env`, click Update, and verify persistence.
        """
        with allure.step("Open General component and upload duplicate .csv contact file from .env via merged Contact Transfer flow"):
                comp_name, uploaded_file = orchestrate_contact_transfer_web(
                        logged_in_page,
                        action="upload_csv_duplicate",
                )
                print(
                        f"TC-29 Duplicate CSV Contact Transfer uploaded, updated, and verified persisted: "
                        f"component={comp_name!r}, file={uploaded_file!r}."
                )


@allure.feature("Contact Transfer")
@allure.story("Upload Contact Transfer .csv and .vcf files sequentially with Update on General component")
@pytest.mark.web
def test_contact_transfer_reupload_and_update_web(logged_in_page):
        """
        Test Steps:
            1. Open the target General component (`GENERAL_COMPONENT_NAME` / `COMPONENT_NAME`).
            2. Upload the first file from `CONTACT_TRANSFER_FILES` (e.g. `.csv`), click Select,
               click Update, and verify persistence.
            3. Re-enter Upload Contact Transfer File on the same component, upload the next file
               (e.g. `.vcf`), click Select, click Update, and verify persistence.
        """
        with allure.step("Upload each Contact Transfer file, click Update, and verify persistence"):
                comp_name, uploaded = orchestrate_contact_transfer_web(
                        logged_in_page,
                        action="multi_upload",
                )
                print(
                        f"Component {comp_name!r}: uploaded, updated, and verified persisted sequentially: {uploaded}."
                )

                                 ######safe guard######
@allure.feature("Safe Guard")
@allure.story("Create Security component and verify all Safe Guard options are accessible")
@pytest.mark.web
def test_safeguard_all_options_accessible_web(logged_in_page):
        """
        Test Steps:
            1. Login as Enterprise Admin (`logged_in_page`).
            2. Navigate to Management > Feature Phone > Policy Components.
            3. Create a new Security policy component (`Automation-SafeGuard-Comp-<timestamp>`)
               and open it for configuration.
            4. Enable Safe Guard by Default and verify every Safe Guard setting (`PIN*`,
               `Application PIN Timeout`, `Allow User to Change ...`, and all 8 `Profile`
               restriction checkboxes) is visible and accessible.
            5. Click Update, reopen the Security component, and verify persistence.
            6. Delete the temporary test Security component.
        """
        suffix = int(time.time())
        security_component_name = f"Automation-SafeGuard-Comp-{suffix}"
        safeguard_pin = os.getenv("SAFEGUARD_PIN", settings.test_data.kiosk_default_pin).strip() or "1234"

        with allure.step("Create Security component and verify all Safe Guard options are accessible"):
                navigate_to_feature_phone_devices(logged_in_page)
                components_page = create_and_open_security_component(logged_in_page, security_component_name)
                try:
                        verified_options = components_page.verify_safeguard_options_accessible(
                                name=security_component_name,
                                pin=safeguard_pin,
                        )
                finally:
                        SidebarMenu(logged_in_page).open_policy_components()
                        PolicyComponentsPage(logged_in_page).verify_loaded().delete_component(security_component_name)
                print(
                        f"Security component {security_component_name!r} verified "
                        f"{len(verified_options)} Safe Guard options accessible and deleted cleanly: {verified_options}."
                )


@allure.feature("Safe Guard")
@allure.story("Update existing Security component Safe Guard features and push fresh change for manual device check")
@pytest.mark.web
def test_safeguard_update_existing_component_web(logged_in_page):
        """
        Test Steps:
            1. Login as Enterprise Admin (`logged_in_page`).
            2. Navigate to Management > Feature Phone > Policy Components.
            3. Open the target Security component (`SECURITY_COMPONENT_NAME` / `COMPONENT_NAME`,
               or newest Security row — does NOT delete it).
            4. Keep all Safe Guard features enabled (`Enable Safe Guard by Default`, `PIN*`,
               and all 8 `Profile` restriction options) and rotate `Application PIN Timeout`
               (10s <-> 20s) so a fresh change is committed on every run.
            5. Click Update and verify persistence (so it can be checked manually on the device).
        """
        target_component = (
                os.getenv("SECURITY_COMPONENT_NAME", "").strip()
                or os.getenv("COMPONENT_NAME", "").strip()
                or settings.test_data.security_component_name
                or None
        )
        safeguard_pin = os.getenv("SAFEGUARD_PIN", settings.test_data.safeguard_pin).strip() or "1234"

        with allure.step("Enable Safe Guard features, apply a fresh change, and Update existing Security component"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                comp_name, verified_options, new_timeout = components_page.update_existing_safeguard_component(
                        name=target_component,
                        pin=safeguard_pin,
                )
                print(
                        f"Security component {comp_name!r} updated with Safe Guard ON "
                        f"({len(verified_options)} options verified, PIN={safeguard_pin!r}, Timeout={new_timeout}s)."
                )


@allure.feature("Safe Guard")
@allure.story("TC 32: Ensure Safe Guard ON, set default PIN (1234), apply random change each run, and Update")
@pytest.mark.web
def test_safeguard_default_pin_tc32_web(logged_in_page):
        """
        Test Steps (TC 32 Web prep):
            1. Open the target Security component (`SECURITY_COMPONENT_NAME` / `COMPONENT_NAME`,
               or newest Security row — does NOT delete it).
            2. If 'Enable Safe Guard by Default' is OFF, turn it ON.
            3. Set `PIN*` to `SAFEGUARD_DEFAULT_PIN` ('1234' from env) and enable Safe Guard controls
               including 'Allow User to Change Default State'.
            4. Apply a random different 'Application PIN Timeout' value every run so clicking Update
               pushes a fresh change to the server for manual verification on the device.
            5. Click Update, reopen the component, and verify persistence.
        """
        target_component = (
                os.getenv("SECURITY_COMPONENT_NAME", "").strip()
                or os.getenv("COMPONENT_NAME", "").strip()
                or settings.test_data.security_component_name
                or None
        )
        default_pin = (
                os.getenv("SAFEGUARD_DEFAULT_PIN", settings.test_data.safeguard_default_pin).strip()
                or "1234"
        )

        with allure.step("Enable Safe Guard, set default PIN, apply random timeout change, and save"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                comp_name, verified_options, new_timeout = components_page.update_existing_safeguard_component(
                        name=target_component,
                        pin=default_pin,
                )
                print(
                        f"TC 32 Web updated {comp_name!r}: Safe Guard ON, default PIN={default_pin!r}, "
                        f"random Timeout={new_timeout}s ({len(verified_options)} options verified)."
                )


def _run_safeguard_profile_option_web(logged_in_page, option_label: str) -> str:
        """Open target Security component, enable Safe Guard + `option_label` with default PIN, Update, and verify."""
        target_component = (
                os.getenv("SECURITY_COMPONENT_NAME", "").strip()
                or os.getenv("COMPONENT_NAME", "").strip()
                or settings.test_data.security_component_name
                or None
        )
        default_pin = (
                os.getenv("SAFEGUARD_DEFAULT_PIN", settings.test_data.safeguard_default_pin).strip()
                or "1234"
        )
        with allure.step(f"Enable Safe Guard {option_label!r} on Security component and save"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                comp_name = components_page.enable_safeguard_profile_option(
                        option_label=option_label,
                        name=target_component,
                        pin=default_pin,
                )
                print(
                        f"Safe Guard enabled {option_label!r} on {comp_name!r} "
                        f"(Safe Guard ON, PIN={default_pin!r})."
                )
                return comp_name


@allure.feature("Safe Guard")
@allure.story("TC 33: Enable Wi-Fi Restriction in Safe Guard component, save, and verify")
@pytest.mark.web
def test_safeguard_wifi_restriction_tc33_web(logged_in_page):
        """Enable 'Enable Wi-Fi Restriction' under Safe Guard Profile, Update, and verify persistence."""
        _run_safeguard_profile_option_web(logged_in_page, "Enable Wi-Fi Restriction")


@allure.feature("Safe Guard")
@allure.story("Enable Bluetooth Restriction in Safe Guard component, save, and verify")
@pytest.mark.web
def test_safeguard_bluetooth_restriction_web(logged_in_page):
        """
        Test Steps:
            1. Login as Enterprise Admin (`logged_in_page`).
            2. Navigate to Management > Feature Phone > Policy Components.
            3. Open target Security component (`SECURITY_COMPONENT_NAME` / `COMPONENT_NAME`,
               or newest Security row — does NOT delete it).
            4. Ensure 'Enable Safe Guard by Default' is ON, PIN is `SAFEGUARD_DEFAULT_PIN` ('1234'),
               and 'Enable Bluetooth Restriction' is checked ON.
            5. Click Update, reopen the component, and verify persistence for manual device testing.
        """
        _run_safeguard_profile_option_web(logged_in_page, "Enable Bluetooth Restriction")


@allure.feature("Safe Guard")
@allure.story("Enable Factory Reset and PIN protection in Security component, save, and verify")
@pytest.mark.web
def test_factory_reset_pin_web(logged_in_page):
        """
        Test Steps:
            1. Login as Enterprise Admin (`logged_in_page`).
            2. Navigate to Management > Feature Phone > Policy Components.
            3. Open target Security component (`SECURITY_COMPONENT_NAME` / `COMPONENT_NAME`,
               or newest Security row — does NOT delete it).
            4. Enable 'Factory Reset Settings -> Enable Factory Reset', enable
               'Enable PIN protection for factory reset', and set `PIN*` to
               `FACTORY_RESET_PIN` / `SAFEGUARD_DEFAULT_PIN` ('1234').
            5. Click Update, reopen the component, and verify persistence for manual device testing.
        """
        target_component = (
                os.getenv("SECURITY_COMPONENT_NAME", "").strip()
                or os.getenv("COMPONENT_NAME", "").strip()
                or settings.test_data.security_component_name
                or None
        )
        pin = (
                os.getenv("FACTORY_RESET_PIN", "").strip()
                or os.getenv("SAFEGUARD_DEFAULT_PIN", settings.test_data.safeguard_default_pin).strip()
                or "1234"
        )

        with allure.step("Enable Factory Reset and PIN protection on Security component and save"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                comp_name = components_page.enable_factory_reset_with_pin(
                        name=target_component,
                        pin=pin,
                )
                print(
                        f"Factory Reset enabled with PIN protection (PIN={pin!r}) on component {comp_name!r}."
                )


@allure.feature("Safe Guard")
@allure.story("Enable USB Restriction in Safe Guard component, save, and verify")
@pytest.mark.web
def test_safeguard_usb_restriction_web(logged_in_page):
        """
        Test Steps:
            1. Login as Enterprise Admin (`logged_in_page`).
            2. Navigate to Management > Feature Phone > Policy Components.
            3. Open target Security component (`SECURITY_COMPONENT_NAME` / `COMPONENT_NAME`,
               or newest Security row — does NOT delete it).
            4. Ensure 'Enable Safe Guard by Default' is ON, PIN is `SAFEGUARD_DEFAULT_PIN` ('1234'),
               and 'Enable USB Restriction' is checked ON.
            5. Click Update, reopen the component, and verify persistence for manual USB transfer check.
        """
        _run_safeguard_profile_option_web(logged_in_page, "Enable USB Restriction")


@allure.feature("Safe Guard")
@allure.story("Set random Application PIN Timeout in Safe Guard component, save, and verify")
@pytest.mark.web
def test_safeguard_random_pin_timeout_web(logged_in_page):
        """
        Test Steps:
            1. Login as Enterprise Admin (`logged_in_page`).
            2. Navigate to Management > Feature Phone > Policy Components.
            3. Open target Security component (`SECURITY_COMPONENT_NAME` / `COMPONENT_NAME`,
               or newest Security row — does NOT delete it).
            4. Ensure 'Enable Safe Guard by Default' is ON and `PIN*` is `SAFEGUARD_PIN` /
               `SAFEGUARD_DEFAULT_PIN` ('1234').
            5. Set a random value on 'Application PIN Timeout (in seconds)*', click Update,
               reopen the component, verify persistence, and print the chosen timeout.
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

        with allure.step("Set random Safe Guard Application PIN Timeout and verify persistence"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                comp_name, timeout_sec = components_page.set_random_safeguard_pin_timeout(
                        name=target_component,
                        pin=pin,
                )
                print(
                        f"Safe Guard Application PIN Timeout randomly set to {timeout_sec}s "
                        f"on component {comp_name!r} (PIN={pin!r})."
                )


@allure.feature("Safe Guard")
@allure.story("TC-41: Generate random Safe Guard PIN, save/update, and verify user-change options")
@pytest.mark.web
def test_safeguard_random_pin_tc41_web(logged_in_page):
        """
        Test Steps:
            1. Login as Enterprise Admin (`logged_in_page`).
            2. Navigate to Management > Feature Phone > Policy Components.
            3. Open target Security component (`SECURITY_COMPONENT_NAME` / `COMPONENT_NAME`,
               or newest Security row — does NOT delete it).
            4. Ensure 'Enable Safe Guard by Default' is ON, generate and set a random 4-digit `PIN*`,
               and ensure 'Allow User to Change the PIN' and 'Allow User to Change the Profile'
               are checked so PIN and timeout can be changed manually on the device after OTA.
            5. Click Update, reopen the component, verify persistence, and print the generated PIN.
        """
        target_component = (
                os.getenv("SECURITY_COMPONENT_NAME", "").strip()
                or os.getenv("COMPONENT_NAME", "").strip()
                or settings.test_data.security_component_name
                or None
        )

        with allure.step("Generate random Safe Guard PIN, update Security component, and verify persistence"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                comp_name, new_pin, timeout_sec = components_page.set_random_safeguard_pin(
                        name=target_component,
                )
                print(
                        f"Safe Guard random PIN set to {new_pin!r} on component {comp_name!r} "
                        f"(Application PIN Timeout={timeout_sec}s; Allow User Change PIN & Profile=ON)."
                )


@allure.feature("Safe Guard")
@allure.story("Enable Safe Guard on Phone (org.codeaurora.dialer) in Applications, apply Safe Guard in Security, and verify")
@pytest.mark.web
def test_safeguard_emergency_call_restriction_web(logged_in_page):
        """
        Test Steps:
            1. Login as Enterprise Admin (`logged_in_page`).
            2. Navigate to Management > Feature Phone > Policies, open target policy
               (`POLICY_NAME`, default 'dev') -> Applications tab -> Edit Component
               (or open `APP_COMPONENT_NAME` in Policy Components if specified).
            3. Expand Applications table, search for `Phone` (`org.codeaurora.dialer`) — fail
               if missing — expand the row, check `Enable Safe Guard`, Update, and verify persistence.
            4. Navigate to target Security component (`SECURITY_COMPONENT_NAME` / `COMPONENT_NAME`,
               or newest Security row — does NOT delete it), enable Safe Guard with
               `PIN*` (`SAFEGUARD_DEFAULT_PIN` / `SAFEGUARD_PIN`, default '1234'), immediate timeout
               (`SAFEGUARD_PIN_TIMEOUT`, default '0'), and Safe Guard Profile restrictions,
               Update, and verify persistence.
            5. Open Policy (`POLICY_NAME`) -> Security tab and verify Safe Guard is applied.
        """
        target_policy = os.getenv("POLICY_NAME", "").strip() or "dev"
        app_component = os.getenv("APP_COMPONENT_NAME", "").strip() or None
        app_package = os.getenv("SAFEGUARD_APP_PACKAGE", "org.codeaurora.dialer").strip() or "org.codeaurora.dialer"
        app_label = os.getenv("SAFEGUARD_APP_NAME", "Phone").strip() or "Phone"
        target_security = (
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
        pin_timeout = os.getenv("SAFEGUARD_PIN_TIMEOUT", "0").strip() or "0"

        navigate_to_feature_phone_devices(logged_in_page)
        sidebar = SidebarMenu(logged_in_page)
        policies_page = PoliciesPage(logged_in_page)
        components_page = PolicyComponentsPage(logged_in_page)

        with allure.step(f"Enable Safe Guard on '{app_label}' ({app_package}) in Applications"):
                if app_component:
                        sidebar.open_policy_components()
                        components_page.verify_loaded()
                        components_page.search_security_component_name(app_component)
                        components_page.open_component_for_configuration(app_component)
                else:
                        sidebar.open_policies()
                        policies_page.verify_loaded()
                        policies_page.open_policy_tab_edit_component(target_policy, "Applications")
                app_comp_name = components_page.enable_application_safeguard(
                        app_package=app_package,
                        app_label=app_label,
                )

        with allure.step("Apply Safe Guard settings on Security component and verify on Policy"):
                sidebar.open_policy_components()
                components_page.verify_loaded()
                comp_name, enabled = components_page.enable_safeguard_profile_options(
                        option_labels=list(components_page.safeguard_profile_options.keys()),
                        name=target_security,
                        pin=pin,
                        pin_timeout=pin_timeout,
                )
                sidebar.open_policies()
                policies_page.verify_loaded()
                policies_page.verify_policy_security_safeguard_applied(
                        policy_name=target_policy,
                        security_component_name=comp_name,
                )
                print(
                        f"Enabled Safe Guard on '{app_label}' ({app_package}) in Applications component "
                        f"{app_comp_name!r}, applied Safe Guard on Security component {comp_name!r} "
                        f"(PIN={pin!r}, Timeout={pin_timeout}s, Restrictions={len(enabled)}), "
                        f"and verified on policy {target_policy!r}."
                )


@allure.feature("Safe Guard")
@allure.story("Open Policy -> Applications -> Edit Component, set Page Size 200, and verify KIOSK_WHITELISTED_APPS are listed")
@pytest.mark.web
def test_safeguard_applications_listed_web(logged_in_page):
        """
        Test Steps:
            1. Login as Enterprise Admin (`logged_in_page`).
            2. Navigate to Management > Feature Phone > Policies, open target policy
               (`POLICY_NAME`, default 'dev') -> `Applications` tab -> click `Edit Component`
               (or open `APP_COMPONENT_NAME` in Policy Components if specified).
            3. Expand `Applications (` (`+`), set table Page Size to `200`, and verify
               `KIOSK_WHITELISTED_APPS` (`NEXA SCOUT,Settings` by default) are listed.
        """
        target_policy = os.getenv("POLICY_NAME", "").strip() or "dev"
        app_component = os.getenv("APP_COMPONENT_NAME", "").strip() or None
        raw_apps = os.getenv("KIOSK_WHITELISTED_APPS", "").strip()
        expected_apps = (
                [item.strip() for item in raw_apps.split(",") if item.strip()]
                if raw_apps
                else list(settings.test_data.kiosk_whitelisted_apps)
        )

        with allure.step(f"Open policy '{target_policy}' Applications component, set Page Size 200, and verify {expected_apps}"):
                components_page = open_policy_applications_for_edit(
                        logged_in_page,
                        policy_name=target_policy,
                        app_component=app_component,
                )

                comp_name, matched, total_rows = components_page.verify_applications_listed_with_page_size(
                        expected_apps=expected_apps,
                        page_size="200",
                )
                print(
                        f"Policy '{target_policy}' -> Applications component {comp_name!r} (rows={total_rows}): "
                        f"verified {list(matched.keys())} listed -> {matched}."
                )


@allure.feature("Safe Guard")
@allure.story("Verify Safe Guard is OFF on Web Security component (fail if ON) and Settings & NEXA Scout open without PIN on device")
@pytest.mark.web
def test_safeguard_off_apps_open_no_pin_web(logged_in_page, request):
        """
        Test Steps:
            1. Login as Enterprise Admin (`logged_in_page`).
            2. Navigate to Management > Feature Phone > Policy Components and open target
               Security component (`SECURITY_COMPONENT_NAME` / `COMPONENT_NAME` / newest Security row).
            3. Check `Enable Safe Guard by Default` — fail immediately if it is ON ("Safe Guard is ON
               — please turn it OFF"); if OFF, save (`Update`) and verify persistence.
            4. Connect to the device via Appium (`scout_page`), sync Scout, and verify `Settings`
               and `NEXA Scout` (`com.sonim.scout`) open without prompting for a SafeGuard PIN.
        """
        target_component = (
                os.getenv("SECURITY_COMPONENT_NAME", "").strip()
                or os.getenv("COMPONENT_NAME", "").strip()
                or settings.test_data.security_component_name
                or None
        )

        with allure.step("Check Enable Safe Guard by Default is OFF on Security component and save"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                comp_name, was_on = components_page.disable_safeguard_default_and_save(name=target_component)

        with allure.step("Verify Settings and NEXA Scout open without SafeGuard PIN on device"):
                scout_page = request.getfixturevalue("scout_page")
                opened = scout_page.verify_apps_open_without_pin_after_web_disable()
                print(
                        f"Security component {comp_name!r}: Safe Guard OFF verified (was_on={was_on}); "
                        f"verified opened on device without PIN: {opened}."
                )

                                ######stealth mode######
@allure.feature("Stealth Mode")
@allure.story("TC-63: Enable Stealth Mode in Security component, apply profile changes, Update, and verify")
@pytest.mark.web
def test_stealth_mode_configure_tc63_web(logged_in_page):
        """
        Test Steps:
            1. Login as Enterprise Admin (`logged_in_page`).
            2. Navigate to Management > Feature Phone > Policy Components.
            3. Open target Security component (`SECURITY_COMPONENT_NAME` / `COMPONENT_NAME`,
               or newest Security row — does NOT delete it).
            4. Ensure 'Enable Stealth Mode by Default' is ON, apply profile updates
               (Brightness Level, Media Volume, Vibration for Calls, Vibrate On Stealth Mode Toggle,
               and Allow user to change profile and lock settings).
            5. Click Update, reopen the component, and verify persistence.
        """
        target_security = (
                os.getenv("SECURITY_COMPONENT_NAME", "").strip()
                or os.getenv("COMPONENT_NAME", "").strip()
                or settings.test_data.security_component_name
                or None
        )
        brightness = os.getenv("STEALTH_BRIGHTNESS", "").strip() or None
        media_volume = os.getenv("STEALTH_MEDIA_VOLUME", "").strip() or None

        with allure.step("Enable and update Stealth Mode settings on Security component"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                comp_name, applied = components_page.configure_and_update_stealth_mode(
                        name=target_security,
                        brightness_level=brightness,
                        media_volume=media_volume,
                )
                print(
                        f"Stealth Mode enabled and updated on Security component {comp_name!r}: "
                        f"Brightness={applied['brightness']}, MediaVolume={applied['media_volume']}, "
                        f"VibrationForCalls={applied['vibration_for_calls']}, "
                        f"VibrateOnToggle={applied['vibrate_on_toggle']}, "
                        f"AllowUserChange={applied['allow_user_change']}."
                )


@allure.feature("Stealth Mode")
@allure.story("Update all Stealth Mode Profile settings in Security component so Settings link can be verified on device")
@pytest.mark.web
def test_stealth_mode_profile_settings_link_web(logged_in_page):
        """
        Test Steps:
            1. Login as Enterprise Admin (`logged_in_page`).
            2. Navigate to Management > Feature Phone > Policy Components.
            3. Open target Security component (`SECURITY_COMPONENT_NAME` / `COMPONENT_NAME`,
               or newest Security row — does NOT delete it).
            4. Ensure 'Enable Stealth Mode by Default' is ON, 'Enable Display Off' is OFF,
               randomize all 5 Profile sliders (Media/Alarm/Ring/Notification Volumes & Brightness),
               toggle all 8 Profile switches, and ensure 'Allow user to change profile and lock settings' is ON.
            5. Click Update, reopen the component, verify every Profile setting persisted, and print
               the new values for manual device Settings / Stealth Mode verification.
        """
        target_security = (
                os.getenv("SECURITY_COMPONENT_NAME", "").strip()
                or os.getenv("COMPONENT_NAME", "").strip()
                or settings.test_data.security_component_name
                or None
        )
        overrides = {
                key: val
                for key, env_name in (
                        ("media_volume", "STEALTH_MEDIA_VOLUME"),
                        ("alarm_volume", "STEALTH_ALARM_VOLUME"),
                        ("ring_volume", "STEALTH_RING_VOLUME"),
                        ("notification_volume", "STEALTH_NOTIFICATION_VOLUME"),
                        ("brightness", "STEALTH_BRIGHTNESS"),
                )
                if (val := os.getenv(env_name, "").strip())
        }

        with allure.step("Update Stealth Mode Profile settings and verify persistence"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                comp_name, applied = components_page.update_stealth_mode_profile(
                        name=target_security,
                        slider_overrides=overrides or None,
                )
                summary = ", ".join(f"{k}={v}" for k, v in applied.items())
                print(f"Stealth Mode Profile updated on {comp_name!r}: {summary}")


@allure.feature("Stealth Mode")
@allure.story("TC-66: Enable Lock Stealth Mode, open Policy components, and verify Safe Guard & locked Stealth Mode settings are viewable")
@pytest.mark.web
def test_stealth_mode_locked_view_settings_tc66_web(logged_in_page):
        """
        Test Steps:
            1. Login as Enterprise Admin (`logged_in_page`).
            2. Navigate to Management > Feature Phone > Policy Components, open target Security
               component (`SECURITY_COMPONENT_NAME` / `COMPONENT_NAME`, without deleting it),
               ensure 'Enable Safe Guard by Default', 'Enable Stealth Mode by Default', and
               'Lock Stealth Mode' are ON, click Update, and verify persistence.
            3. Navigate to Policies, open target policy (`POLICY_NAME`, default 'dev'),
               verify all Policy component tabs (`General`, `Network`, `Applications`, `Security`,
               `Kiosk`, `Advanced`), and under `Security` verify both `Safe Guard Settings` and
               locked `Stealth Mode` Profile settings are visible/viewable.
        """
        target_policy = os.getenv("POLICY_NAME", "").strip() or "dev"
        target_security = (
                os.getenv("SECURITY_COMPONENT_NAME", "").strip()
                or os.getenv("COMPONENT_NAME", "").strip()
                or settings.test_data.security_component_name
                or None
        )

        navigate_to_feature_phone_devices(logged_in_page)
        sidebar = SidebarMenu(logged_in_page)
        components_page = PolicyComponentsPage(logged_in_page)
        policies_page = PoliciesPage(logged_in_page)

        with allure.step("Enable Safe Guard + Lock Stealth Mode on Security component and save"):
                sidebar.open_policy_components()
                components_page.verify_loaded()
                comp_name = components_page.enable_locked_stealth_mode(name=target_security)

        with allure.step(f"Verify all component tabs and Safe Guard + Locked Stealth Mode view on policy {target_policy!r}"):
                sidebar.open_policies()
                policies_page.verify_loaded()
                verified_tabs = policies_page.verify_policy_locked_stealth_and_safeguard_viewable(
                        policy_name=target_policy,
                        security_component_name=comp_name,
                )
                print(
                        f"Policy {target_policy!r} checked (tabs={verified_tabs}); Security component "
                        f"{comp_name!r} has Safe Guard=ON, Stealth Mode=ON, Lock Stealth Mode=ON, "
                        f"and Profile settings viewable."
                )

                               ######call screening######
@allure.feature("Call Screening")
@allure.story("TC-71: Verify Screen Incoming Calls options are accessible, selectable, and persisted via web")
@pytest.mark.web
def test_call_screening_incoming_calls_tc71_web(logged_in_page):
        """
        Test Steps:
            1. Login as Enterprise Admin (`logged_in_page`).
            2. Navigate to Management > Feature Phone > Policy Components and open the target
               Security component (`SECURITY_COMPONENT_NAME` / `COMPONENT_NAME` / newest Security row;
               do NOT delete it).
            3. Locate `Call and Message Screening` -> `Screen Incoming Calls` switch and ensure it
               is enabled (ON).
            4. Verify `Voicemail Settings Rules` and `Incoming Call Restrictions` dropdowns are
               accessible, cycle through selecting every available option in both dropdowns (plus
               verifying `Upload Incoming Call List*`, `Select Files`, and `Download sample template`
               when list-based restriction options are selected).
            5. Save via Update and verify `Screen Incoming Calls` and selected options persist on reopen.
        """
        target_component = (
                os.getenv("SECURITY_COMPONENT_NAME", "").strip()
                or os.getenv("COMPONENT_NAME", "").strip()
                or settings.test_data.security_component_name
                or None
        )

        with allure.step("Verify Screen Incoming Calls options accessible, selectable, and persisted"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                comp_name, details = components_page.verify_and_select_incoming_call_screening_options(
                        name=target_component
                )
                print(
                        f"Call Screening Incoming Calls verified on {comp_name!r}: "
                        f"voicemail_options={details['voicemail_options']}, "
                        f"restriction_options={details['restriction_options']}, "
                        f"conditional_controls={details['conditional_controls']}, "
                        f"saved=({details['saved_voicemail']!r}, {details['saved_restriction']!r})"
                )


@allure.feature("Call Screening")
@allure.story("Verify Incoming Call Restrictions popup offers the three rule options via web")
@pytest.mark.web
def test_call_screening_incoming_restriction_rules_web(logged_in_page):
        """
        Test Steps:
            1. Login as Enterprise Admin (`logged_in_page`).
            2. Navigate to Management > Feature Phone > Policy Components and open the target
               Security component (`SECURITY_COMPONENT_NAME` / `COMPONENT_NAME` / newest Security row;
               do NOT delete it).
            3. Scroll to `Call and Message Screening` -> `Screen Incoming Calls` ->
               `Incoming Call Restrictions` and click the rule dropdown selector.
            4. Verify all three expected options are offered in the popup:
               - `Allow calls only from contacts`
               - `Block call list` (block call black list)
               - `Allow call list` (allow call white list)
        """
        target_component = (
                os.getenv("SECURITY_COMPONENT_NAME", "").strip()
                or os.getenv("COMPONENT_NAME", "").strip()
                or settings.test_data.security_component_name
                or None
        )

        with allure.step("Verify Incoming Call Restrictions popup offers all three expected rule options"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                comp_name, found_options = components_page.verify_incoming_call_restriction_rule_options(
                        name=target_component
                )
                print(f"Incoming Call Restrictions rule options on {comp_name!r}: {found_options}")


@allure.feature("Call Screening")
@allure.story("Create new Security component and verify Incoming Call Restrictions defaults to Allow calls only from contacts")
@pytest.mark.web
def test_call_screening_default_incoming_restriction_web(logged_in_page):
        """
        Test Steps:
            1. Login as Enterprise Admin (`logged_in_page`).
            2. Navigate to Management > Feature Phone > Policy Components.
            3. Click Add Component -> Type: Security -> enter unique test component name -> Add.
            4. Open edit/Configure on the newly created Security component.
            5. Expand `Call and Message Screening`, turn ON `Screen Incoming Calls`, and verify
               `Incoming Call Restrictions` defaults to `Allow calls only from contacts`.
            6. Delete the temporary test Security component.
        """
        suffix = int(time.time())
        security_component_name = f"Automation-CallScreening-Default-{suffix}"

        with allure.step("Create temporary Security component and verify default Incoming Call Restrictions"):
                navigate_to_feature_phone_devices(logged_in_page)
                components_page = create_and_open_security_component(logged_in_page, security_component_name)
                try:
                        default_rule = components_page.verify_default_incoming_call_restriction()
                finally:
                        SidebarMenu(logged_in_page).open_policy_components()
                        PolicyComponentsPage(logged_in_page).verify_loaded().delete_component(security_component_name)
                print(
                        f"New Security component {security_component_name!r} verified default Incoming Call "
                        f"Restrictions={default_rule!r} and deleted cleanly."
                )


@allure.feature("Call Screening")
@allure.story("TC-75: Verify Screen Outgoing Calls enable/disable and Outgoing Call Restrictions options accessible via web")
@pytest.mark.web
def test_call_screening_outgoing_calls_tc75_web(logged_in_page):
        """
        Test Steps:
            1. Login as Enterprise Admin (`logged_in_page`).
            2. Navigate to Management > Feature Phone > Policy Components and open the target
               Security component (`SECURITY_COMPONENT_NAME` / `COMPONENT_NAME` / newest Security row;
               do NOT delete it).
            3. Expand `Call and Message Screening` -> `Screen Outgoing Calls`.
            4. Verify toggling `Screen Outgoing Calls` OFF hides `Outgoing Call Restrictions` and
               toggling ON reveals it.
            5. Open `Outgoing Call Restrictions` and verify every rule option (`Allow calls only from
               contacts`, `Block call list`, `Allow call list`, plus conditional `Upload Outgoing Call List*`,
               `Select Files`, `Download sample template`) is accessible.
        """
        target_component = (
                os.getenv("SECURITY_COMPONENT_NAME", "").strip()
                or os.getenv("COMPONENT_NAME", "").strip()
                or settings.test_data.security_component_name
                or None
        )

        with allure.step("Verify Screen Outgoing Calls enable/disable and Outgoing Call Restrictions options"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                comp_name, details = components_page.verify_outgoing_calls_toggle_and_options(
                        name=target_component
                )
                print(
                        f"Call Screening Outgoing Calls verified on {comp_name!r}: "
                        f"disable_verified={details['disable_verified']}, "
                        f"enable_verified={details['enable_verified']}, "
                        f"restriction_options={details['restriction_options']}, "
                        f"conditional_controls={details['conditional_controls']}"
                )


@allure.feature("Call Screening")
@allure.story("Select Allow calls only from contacts under Screen Outgoing Calls and save via web")
@pytest.mark.web
def test_call_screening_outgoing_allow_contacts_web(logged_in_page):
        """
        Test Steps:
            1. Login as Enterprise Admin (`logged_in_page`).
            2. Navigate to Management > Feature Phone > Policy Components and open the target
               Security component (`SECURITY_COMPONENT_NAME` / `COMPONENT_NAME` / newest Security row;
               do NOT delete it).
            3. Expand `Call and Message Screening` -> `Screen Outgoing Calls`, enable
               `Screen Outgoing Calls`, select `Allow calls only from contacts` under
               `Outgoing Call Restrictions`, click Update, and verify persistence on reopen.
        """
        target_component = (
                os.getenv("SECURITY_COMPONENT_NAME", "").strip()
                or os.getenv("COMPONENT_NAME", "").strip()
                or settings.test_data.security_component_name
                or None
        )

        with allure.step("Configure Screen Outgoing Calls -> Allow calls only from contacts and save"):
                navigate_to_feature_phone_devices(logged_in_page)
                SidebarMenu(logged_in_page).open_policy_components()
                components_page = PolicyComponentsPage(logged_in_page).verify_loaded()
                comp_name, saved_rule = components_page.configure_outgoing_call_allow_contacts_only(
                        name=target_component
                )
                print(
                        f"Outgoing Call Restrictions saved on {comp_name!r}: "
                        f"Screen Outgoing Calls=ON, rule={saved_rule!r}."
                )







