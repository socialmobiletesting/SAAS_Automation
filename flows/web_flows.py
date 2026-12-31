"""Reusable multi-step automation flows organized into 3 dashboards:

1. WEB DASHBOARD     (`orchestrate_*_web` + web portal reusable helpers)
2. DEVICES DASHBOARD (`orchestrate_*_device` + device reusable helpers)
3. E2E DASHBOARD     (`orchestrate_*_e2e` + web-to-device sync helpers)

Each section follows the exact same feature layout:
`re-usable methods` -> `kiosk` -> `contact transfer` -> `safe guard & stealth mode` -> `call screening`.
"""

from collections.abc import Callable
import os
import re
import sys
import time
from typing import Any, TypeVar

import allure
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from config import settings
from pages.components.policy_components_page import PolicyComponentsPage
from pages.components.sidebar_menu import SidebarMenu
from pages.dashboard_page import DashboardPage
from pages.devices_page import DevicesPage
from pages.management_page import ManagementPage
from pages.policies_page import PoliciesPage

_T = TypeVar("_T")


############ == 1. WEB DASHBOARD == #############
                             ######re-usable methods (Web)######
def navigate_to_feature_phone_devices(logged_in_page) -> DevicesPage:
    """Enterprise Admin (`logged_in_page`) -> Management -> Feature Phone -> Devices.

    Common entry flow shared by every Web and E2E test entering the Feature Phone
    workspace before navigating to Devices, Policy Components, or Policies.
    """
    DashboardPage(logged_in_page).open_management()

    management_page = ManagementPage(logged_in_page)
    management_page.verify_loaded()
    management_page.open_feature_phone()

    devices_page = DevicesPage(logged_in_page)
    devices_page.verify_loaded()
    return devices_page


def navigate_devices_dashboard_search_serial_number(
    logged_in_page,
    device_serial_number: str,
    policy_name: str,
) -> DevicesPage:
    """Devices -> search serial number -> verify row -> assign `policy_name`."""
    SidebarMenu(logged_in_page).open_devices()

    device_page = DevicesPage(logged_in_page)
    device_page.verify_loaded()
    device_page.search(device_serial_number, "device dashboard search box")
    device_page.verify_device_search_result(device_serial_number)
    device_page.change_device_policy(device_serial_number, policy_name=policy_name)
    return device_page


def open_policy_components_page(
    logged_in_page,
    *,
    ensure_feature_phone: bool = True,
) -> PolicyComponentsPage:
    """Common Web method: Enterprise Admin (`logged_in_page`) -> Management -> Feature Phone -> Policy Components."""
    if ensure_feature_phone:
        navigate_to_feature_phone_devices(logged_in_page)
    SidebarMenu(logged_in_page).open_policy_components()
    return PolicyComponentsPage(logged_in_page).verify_loaded()


def resolve_general_component_name(component_name: str | None = None) -> str | None:
    """Resolve target General component (`GENERAL_COMPONENT_NAME` / `COMPONENT_NAME` / config, or newest General row)."""
    return (
        (component_name or "").strip()
        or os.getenv("GENERAL_COMPONENT_NAME", "").strip()
        or os.getenv("COMPONENT_NAME", "").strip()
        or settings.test_data.general_component_name
        or None
    )


def resolve_policy_name(policy_name: str | None = None) -> str:
    """Resolve Web target policy name strictly from argument, `POLICY_NAME`, or `settings.test_data.policy_name`."""
    resolved = (
        (policy_name or "").strip()
        or os.getenv("POLICY_NAME", "").strip()
        or settings.test_data.policy_name
    )
    assert resolved, "Set POLICY_NAME in .env."
    return resolved


def resolve_kiosk_component_name(component_name: str | None = None) -> str | None:
    """Resolve target Kiosk component name (`KIOSK_COMPONENT_NAME` / config, or None for newest)."""
    return (
        (component_name or "").strip()
        or os.getenv("KIOSK_COMPONENT_NAME", "").strip()
        or settings.test_data.kiosk_component_name
        or None
    )


def resolve_security_component_name(component_name: str | None = None) -> str | None:
    """Resolve target Security component (`SECURITY_COMPONENT_NAME` / `COMPONENT_NAME` / config, or None)."""
    return (
        (component_name or "").strip()
        or os.getenv("SECURITY_COMPONENT_NAME", "").strip()
        or os.getenv("COMPONENT_NAME", "").strip()
        or settings.test_data.security_component_name
        or None
    )


def resolve_kiosk_web_pin(pin: str | None = None, *, prefer_default: bool = False) -> str:
    """Resolve Kiosk PIN strictly from `.env` (`KIOSK_EXIT_PIN` / `KIOSK_DEFAULT_PIN`)."""
    order = (
        (
            (pin or "").strip(),
            os.getenv("KIOSK_DEFAULT_PIN", "").strip(),
            settings.test_data.kiosk_default_pin,
            os.getenv("KIOSK_EXIT_PIN", "").strip(),
            settings.test_data.kiosk_exit_pin,
        )
        if prefer_default
        else (
            (pin or "").strip(),
            os.getenv("KIOSK_EXIT_PIN", "").strip(),
            settings.test_data.kiosk_exit_pin,
            os.getenv("KIOSK_DEFAULT_PIN", "").strip(),
            settings.test_data.kiosk_default_pin,
        )
    )
    resolved = next((val for val in order if val), "")
    assert resolved, "Set KIOSK_EXIT_PIN or KIOSK_DEFAULT_PIN in .env."
    return resolved


def resolve_safeguard_web_pin(
    pin: str | None = None,
    *,
    prefer_default: bool = False,
    env_var: str | None = None,
) -> str:
    """Resolve Safe Guard / Factory Reset PIN strictly from `.env`."""
    explicit_env = os.getenv(env_var, "").strip() if env_var else ""
    extra_setting = settings.test_data.factory_reset_pin if env_var == "FACTORY_RESET_PIN" else ""
    tail = (
        (
            os.getenv("SAFEGUARD_DEFAULT_PIN", "").strip(),
            settings.test_data.safeguard_default_pin,
            os.getenv("SAFEGUARD_PIN", "").strip(),
            settings.test_data.safeguard_pin,
        )
        if prefer_default
        else (
            os.getenv("SAFEGUARD_PIN", "").strip(),
            settings.test_data.safeguard_pin,
            os.getenv("SAFEGUARD_DEFAULT_PIN", "").strip(),
            settings.test_data.safeguard_default_pin,
        )
    )
    resolved = next((val for val in ((pin or "").strip(), explicit_env, extra_setting, *tail) if val), "")
    assert resolved, f"Set {env_var or 'SAFEGUARD_PIN'} or SAFEGUARD_DEFAULT_PIN in .env."
    return resolved


def resolve_kiosk_schedule_times(
    start_time: str | None = None,
    end_time: str | None = None,
) -> tuple[str, str]:
    """Resolve Kiosk Start/End times (24-hour 'HH:MM') from args, `.env`, or interactive prompt if blank."""
    start = (
        (start_time or "").strip()
        or os.getenv("KIOSK_START_TIME", "").strip()
        or settings.test_data.kiosk_start_time
    )
    end = (
        (end_time or "").strip()
        or os.getenv("KIOSK_END_TIME", "").strip()
        or settings.test_data.kiosk_end_time
    )
    if (not start or not end) and sys.stdin and sys.stdin.isatty():
        if not start:
            start = input("Enter Kiosk Start Time (24-hour HH:MM, e.g. 12:15): ").strip()
        if not end:
            end = input("Enter Kiosk End Time (24-hour HH:MM, e.g. 12:20): ").strip()
    assert start and end, (
        "Set KIOSK_START_TIME and KIOSK_END_TIME (24-hour 'HH:MM', e.g. '12:15' and '12:20') in .env."
    )
    for label, val in (("KIOSK_START_TIME", start), ("KIOSK_END_TIME", end)):
        assert re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", val), (
            f"{label} must be 24-hour 'HH:MM', got {val!r}."
        )
    return start, end


def resolve_contact_transfer_file(file_or_path: str | None = None) -> str | None:
    """Resolve single Contact Transfer file (`CONTACT_TRANSFER_FILE` / `settings.test_data.contact_transfer_file`)."""
    return (
        (file_or_path or "").strip()
        or os.getenv("CONTACT_TRANSFER_FILE", "").strip()
        or settings.test_data.contact_transfer_file
        or None
    )


def _resolve_typed_contact_transfer_file(
    *,
    extension: str,
    env_key: str,
    settings_default: str,
    file_or_path: str | None = None,
    prefer_generic_first: bool = True,
) -> str:
    """Resolve a `.csv` or `.vcf` Contact Transfer file strictly from env/settings."""
    ext = extension.lower()
    env_ct = os.getenv("CONTACT_TRANSFER_FILE", "").strip()
    generic_match = env_ct if env_ct.lower().endswith(ext) else ""
    specific = os.getenv(env_key, "").strip() or settings_default
    ordered = (
        ((file_or_path or "").strip(), generic_match, specific)
        if prefer_generic_first
        else ((file_or_path or "").strip(), specific, generic_match)
    )
    candidate = next((val for val in ordered if val), "")
    assert candidate and candidate.lower().endswith(ext), (
        f"Set {env_key} (or a {ext} CONTACT_TRANSFER_FILE) in .env, got {candidate!r}."
    )
    return candidate


def resolve_contact_transfer_vcf_file(
    file_or_path: str | None = None,
    *,
    duplicate: bool = False,
) -> str:
    """Resolve `.vcf` Contact Transfer file strictly from env/settings."""
    return _resolve_typed_contact_transfer_file(
        extension=".vcf",
        env_key="CONTACT_TRANSFER_VCF_DUPLICATE_FILE" if duplicate else "CONTACT_TRANSFER_VCF_FILE",
        settings_default=(
            settings.test_data.contact_transfer_vcf_duplicate_file
            if duplicate
            else settings.test_data.contact_transfer_vcf_file
        ),
        file_or_path=file_or_path,
        prefer_generic_first=not duplicate,
    )


def resolve_contact_transfer_csv_file(
    file_or_path: str | None = None,
    *,
    duplicate: bool = False,
) -> str:
    """Resolve `.csv` Contact Transfer file strictly from env/settings."""
    return _resolve_typed_contact_transfer_file(
        extension=".csv",
        env_key="CONTACT_TRANSFER_CSV_DUPLICATE_FILE" if duplicate else "CONTACT_TRANSFER_CSV_FILE",
        settings_default=(
            settings.test_data.contact_transfer_csv_duplicate_file
            if duplicate
            else settings.test_data.contact_transfer_csv_file
        ),
        file_or_path=file_or_path,
        prefer_generic_first=not duplicate,
    )


def resolve_contact_transfer_files(file_paths: list[str] | tuple[str, ...] | None = None) -> list[str]:
    """Resolve sequential Contact Transfer files (`CONTACT_TRANSFER_FILES` / `settings.test_data.contact_transfer_files`)."""
    if file_paths is not None:
        resolved = [p.strip().strip('"') for p in file_paths if p and p.strip()]
    else:
        raw_files = os.getenv("CONTACT_TRANSFER_FILES", "").strip()
        resolved = (
            [p.strip().strip('"') for p in raw_files.replace(";", ",").split(",") if p.strip()]
            if raw_files
            else list(settings.test_data.contact_transfer_files)
        )
    assert resolved, "Set CONTACT_TRANSFER_FILES (semicolon/comma separated .csv/.vcf paths) in env."
    return resolved


def _create_and_open_component(page, component_type: str, name: str) -> PolicyComponentsPage:
    """Open Policy Components, create a component of `component_type`, and open Configure."""
    policy_components_page = open_policy_components_page(page, ensure_feature_phone=False)
    if component_type == "Kiosk":
        policy_components_page.create_kiosk_component(name)
    else:
        policy_components_page.create_security_component(name)
    policy_components_page.open_component_for_configuration(name)
    return policy_components_page


def create_and_open_security_component(page, name: str) -> PolicyComponentsPage:
    """Devices -> Policy Components -> create a Security component -> open Configure."""
    return _create_and_open_component(page, "Security", name)


def create_and_open_kiosk_component(page, name: str) -> PolicyComponentsPage:
    """Devices -> Policy Components -> create a Kiosk component -> open Configure."""
    return _create_and_open_component(page, "Kiosk", name)


def run_on_temp_component(
    page,
    *,
    component_type: str,
    component_name: str,
    action: Callable[[PolicyComponentsPage, str], _T],
) -> _T:
    """Create a temporary component, run `action(components_page, component_name)`, and delete it cleanly."""
    navigate_to_feature_phone_devices(page)
    components_page = _create_and_open_component(page, component_type, component_name)
    try:
        return action(components_page, component_name)
    finally:
        open_policy_components_page(page, ensure_feature_phone=False).delete_component(component_name)


def ensure_kiosk_component_configured(
    page,
    *,
    component_name: str | None = None,
    whitelisted_apps: tuple[str, ...] | list[str] | None = None,
    pin: str | None = None,
    touch_other_settings: bool = False,
    disable_schedule_if_on: bool = False,
    create_if_missing: bool = False,
) -> str:
    """Open `component_name` (creating if missing when `create_if_missing=True`, or newest Kiosk row) and enable Kiosk."""
    resolved_pin = resolve_kiosk_web_pin(pin)
    resolved_apps = whitelisted_apps or settings.test_data.kiosk_whitelisted_apps
    components_page = open_policy_components_page(page)
    if component_name:
        components_page.search_security_component_name(component_name)
        if create_if_missing:
            comp_row = page.locator(f"//tr[.//td[@title='{component_name}']]").first
            try:
                comp_row.wait_for(state="visible", timeout=3000)
            except PlaywrightTimeoutError:
                components_page.create_kiosk_component(component_name)
        components_page.open_component_for_configuration(component_name)
        comp_name = component_name
    else:
        comp_name = components_page.open_first_kiosk_component()

    components_page.enable_kiosk_mode(
        whitelisted_apps=resolved_apps,
        pin=resolved_pin,
        touch_other_settings=touch_other_settings,
        disable_schedule_if_on=disable_schedule_if_on,
    )
    return comp_name


def open_policies_page(page, *, ensure_feature_phone: bool = False) -> PoliciesPage:
    """Navigate to Policies and verify loaded (optionally entering Feature Phone first)."""
    if ensure_feature_phone:
        navigate_to_feature_phone_devices(page)
    SidebarMenu(page).open_policies()
    return PoliciesPage(page).verify_loaded()


def attach_component_and_get_policy_version(
    page,
    *,
    policy_name: str,
    component_name: str,
    component_type: str = "Kiosk",
    refresh_version: bool = True,
    create_if_missing: bool = False,
) -> str:
    """Ensure `component_name` is attached to `policy_name` and return the Web Policy Version."""
    policies_page = open_policies_page(page)
    if component_type.casefold() == "security":
        return policies_page.ensure_security_component_attached(policy_name, component_name)

    if create_if_missing:
        policies_page.search_policy(policy_name)
        pol_row = page.locator(f"//tr[.//td[@title='{policy_name}']]").first
        try:
            pol_row.wait_for(state="visible", timeout=3000)
        except PlaywrightTimeoutError:
            policies_page.create_policy(policy_name)
        policies_page.open_policy_for_configuration(policy_name)
        policies_page.attach_custom_kiosk_component(component_name)
    elif refresh_version:
        policies_page.refresh_policy_version(
            policy_name=policy_name,
            kiosk_component_name=component_name,
        )
    else:
        return policies_page.get_policy_version(policy_name)

    policies_page.verify_kiosk_component_attached(policy_name, component_name)
    return open_policies_page(page).get_policy_version(policy_name)


def create_policy_and_assign_security_component(
    page,
    policy_name: str,
    component_name: str,
) -> PoliciesPage:
    """Policies -> create a Policy -> attach Security component `component_name` -> save."""
    policies_page = open_policies_page(page)
    policies_page.create_policy(policy_name)
    policies_page.open_policy_for_configuration(policy_name)
    policies_page.attach_custom_security_component(component_name)
    return policies_page


def create_policy_and_assign_kiosk_component(
    page,
    policy_name: str,
    component_name: str,
) -> PoliciesPage:
    """Policies -> create a Policy -> attach Kiosk component `component_name` -> save."""
    policies_page = open_policies_page(page)
    policies_page.create_policy(policy_name)
    policies_page.open_policy_for_configuration(policy_name)
    policies_page.attach_custom_kiosk_component(component_name)
    return policies_page


def open_policy_applications_for_edit(
    page,
    policy_name: str | None = None,
    app_component: str | None = None,
) -> PolicyComponentsPage:
    """Open `policy_name` -> `Applications` -> `Edit Component`, or configure `app_component` directly."""
    navigate_to_feature_phone_devices(page)
    if app_component:
        components_page = open_policy_components_page(page, ensure_feature_phone=False)
        components_page.search_security_component_name(app_component)
        components_page.open_component_for_configuration(app_component)
        return components_page

    target_policy = resolve_policy_name(policy_name)
    policies_page = open_policies_page(page)
    policies_page.open_policy_tab_edit_component(target_policy, "Applications")
    return PolicyComponentsPage(page)


                                   #########kiosk (Web)#######
def orchestrate_kiosk_web(
    page,
    *,
    action: str,
    component_name: str | None = None,
    policy_name: str | None = None,
    pin: str | None = None,
    enable_kiosk_if_off: bool = True,
    whitelisted_apps: tuple[str, ...] | list[str] = (),
    disable_schedule_if_on: bool = False,
    start_time: str | None = None,
    end_time: str | None = None,
    always_update: bool = False,
    touch_other_settings: bool = False,
    create_if_missing: bool = False,
    ensure_apps: bool = False,
) -> object:
    """Single Web Kiosk orchestrator (ON/OFF check, enable, notifications, apps, schedule, Exit PIN)."""
    resolved_pin = resolve_kiosk_web_pin(pin, prefer_default=(action == "default_pin"))
    resolved_apps = whitelisted_apps or settings.test_data.kiosk_whitelisted_apps

    if action == "enable":
        return ensure_kiosk_component_configured(
            page,
            component_name=component_name,
            whitelisted_apps=resolved_apps,
            pin=resolved_pin,
            touch_other_settings=touch_other_settings,
            disable_schedule_if_on=disable_schedule_if_on,
            create_if_missing=create_if_missing,
        )

    if action == "enable_and_verify_version":
        suffix = int(time.time())
        target_component = resolve_kiosk_component_name(component_name) or ""
        target_policy = (policy_name or "").strip() or os.getenv("POLICY_NAME", "").strip() or settings.test_data.policy_name
        resolved_create = create_if_missing or (not target_component and not target_policy)
        target_component = target_component or f"Automation-Kiosk-Comp-{suffix}"
        target_policy = target_policy or f"Automation-Kiosk-Policy-{suffix}"

        policies_page = open_policies_page(page, ensure_feature_phone=True)
        version_before: str | None = None
        if resolved_create:
            policies_page.search_policy(target_policy)
            pol_row = page.locator(f"//tbody/tr[.//td[@title='{target_policy}']]").first
            try:
                pol_row.wait_for(state="visible", timeout=3000)
                version_before = policies_page.get_policy_version(target_policy)
            except PlaywrightTimeoutError:
                version_before = None
        else:
            version_before = policies_page.get_policy_version(target_policy)

        components_page = open_policy_components_page(page, ensure_feature_phone=False)
        resolved_comp, notif_enabled = components_page.toggle_kiosk_provisioning_setting(
            name=target_component,
            pin=resolved_pin,
            whitelisted_apps=resolved_apps,
            disable_schedule_if_on=disable_schedule_if_on,
            create_if_missing=resolved_create,
        )
        version_after = attach_component_and_get_policy_version(
            page,
            policy_name=target_policy,
            component_name=resolved_comp,
            component_type="Kiosk",
            refresh_version=True,
            create_if_missing=resolved_create,
        )
        assert version_after, f"Expected non-empty Policy Version for '{target_policy}'."
        if version_before is not None:
            assert version_after != version_before, (
                f"Expected Policy '{target_policy}' version to change after Kiosk provisioning update, "
                f"but remained {version_after!r}."
            )
        return {
            "component": resolved_comp,
            "policy": target_policy,
            "pin": resolved_pin,
            "show_notifications": notif_enabled,
            "version_before": version_before,
            "version_after": version_after,
        }

    components_page = open_policy_components_page(page)
    if action == "check_state":
        comp_name, changed = components_page.check_kiosk_enabled_state(
            name=component_name,
            enable_if_off=enable_kiosk_if_off,
            pin=resolved_pin,
            expected_apps=whitelisted_apps or None,
        )
        if policy_name:
            open_policies_page(page).verify_kiosk_component_attached(policy_name, comp_name)
        return comp_name, changed

    if action in {"show_notifications_on", "show_notifications_off"}:
        if action == "show_notifications_on":
            target_name = components_page.enable_kiosk_show_notifications(
                name=component_name,
                enable_kiosk_if_off=enable_kiosk_if_off,
                pin=resolved_pin,
                whitelisted_apps=resolved_apps,
                disable_schedule_if_on=disable_schedule_if_on,
                ensure_apps=ensure_apps,
            )
            changed = True
        else:
            target_name, changed = components_page.disable_kiosk_show_notifications(
                name=component_name,
                enable_kiosk_if_off=enable_kiosk_if_off,
                pin=resolved_pin,
                whitelisted_apps=resolved_apps,
                disable_schedule_if_on=disable_schedule_if_on,
                ensure_apps=ensure_apps,
            )
        active_pin = getattr(components_page, "last_kiosk_exit_pin", "").strip() or resolved_pin
        if policy_name:
            attach_component_and_get_policy_version(
                page,
                policy_name=policy_name,
                component_name=target_name,
                component_type="Kiosk",
                refresh_version=True,
            )
        return target_name, changed, active_pin

    if action == "whitelisted_apps":
        target_name = components_page.ensure_kiosk_whitelisted_apps(
            whitelisted_apps=resolved_apps,
            name=component_name,
            always_update=always_update,
            enable_kiosk_if_off=enable_kiosk_if_off,
            pin=resolved_pin,
            disable_schedule_if_on=disable_schedule_if_on,
        )
        if policy_name:
            attach_component_and_get_policy_version(
                page,
                policy_name=policy_name,
                component_name=target_name,
                component_type="Kiosk",
                refresh_version=True,
            )
        return target_name

    if action == "schedule":
        resolved_start, resolved_end = resolve_kiosk_schedule_times(start_time, end_time)
        target_name = components_page.set_kiosk_schedule_times(
            start_time=resolved_start,
            end_time=resolved_end,
            name=component_name,
            enable_kiosk_if_off=enable_kiosk_if_off,
            pin=resolved_pin,
            whitelisted_apps=resolved_apps,
            ensure_apps=ensure_apps,
        )
        if policy_name:
            attach_component_and_get_policy_version(
                page,
                policy_name=policy_name,
                component_name=target_name,
                component_type="Kiosk",
                refresh_version=True,
            )
        return target_name

    if action in {"random_pin", "exit_pin", "default_pin"}:
        if action == "random_pin":
            target_name, old_pin, saved_pin = components_page.set_random_kiosk_exit_pin(
                name=component_name,
                enable_kiosk_if_off=enable_kiosk_if_off,
                whitelisted_apps=resolved_apps,
                disable_schedule_if_on=disable_schedule_if_on,
                ensure_apps=ensure_apps,
            )
        else:
            target_name, old_pin, saved_pin = components_page.set_default_kiosk_exit_pin(
                pin=resolved_pin,
                name=component_name,
                enable_kiosk_if_off=enable_kiosk_if_off,
                whitelisted_apps=resolved_apps,
                disable_schedule_if_on=disable_schedule_if_on,
                ensure_apps=ensure_apps,
            )
        if policy_name:
            attach_component_and_get_policy_version(
                page,
                policy_name=policy_name,
                component_name=target_name,
                component_type="Kiosk",
                refresh_version=True,
            )
        return target_name, old_pin, saved_pin

    raise ValueError(f"Unsupported Web Kiosk orchestrate action: {action!r}")


                             ######contact transfer (Web)######
def orchestrate_contact_transfer_web(
    logged_in_page,
    *,
    action: str = "upload_or_select",
    component_name: str | None = None,
    file_or_path: str | None = None,
    file_paths: list[str] | tuple[str, ...] | None = None,
    verify_template_download: bool | None = None,
    ensure_feature_phone: bool = True,
) -> tuple[str, object]:
    """Merged Web General + Contact Transfer flow: login (`logged_in_page`) -> Policy Components -> General component -> Upload Contact Transfer File (.csv/.vcf) -> Update -> verify persistence."""
    target_component = resolve_general_component_name(component_name)
    components_page = open_policy_components_page(
        logged_in_page,
        ensure_feature_phone=ensure_feature_phone,
    )
    if action == "open_general":
        opened_name = components_page.open_general_component(target_component)
        return opened_name, components_page
    if action == "multi_upload":
        return components_page.configure_contact_transfer_files(
            name=target_component,
            file_paths=resolve_contact_transfer_files(file_paths),
            verify_template_download=bool(verify_template_download),
        )
    if action in ("upload_vcf", "upload_vcf_duplicate", "upload_csv", "upload_csv_duplicate"):
        is_dup = action.endswith("_duplicate")
        resolved_path = (
            resolve_contact_transfer_csv_file(file_or_path, duplicate=is_dup)
            if action.startswith("upload_csv")
            else resolve_contact_transfer_vcf_file(file_or_path, duplicate=is_dup)
        )
        return components_page.configure_contact_transfer_files(
            name=target_component,
            file_or_path=resolved_path,
            verify_template_download=bool(verify_template_download),
        )
    if action == "upload_or_select":
        check_template = True if verify_template_download is None else verify_template_download
        return components_page.configure_contact_transfer_files(
            name=target_component,
            file_or_path=resolve_contact_transfer_file(file_or_path),
            verify_template_download=check_template,
        )
    raise ValueError(f"Unsupported Web Contact Transfer orchestrate action: {action!r}")


                           ######safe guard & stealth mode (Web)######
def orchestrate_safeguard_web(
    page,
    *,
    mode: str,
    component_name: str | None = None,
    pin: str | None = None,
    option_label: str | None = None,
    option_labels: list[str] | None = None,
    pin_timeout: str | None = None,
    policy_name: str | None = None,
    temp_name: str | None = None,
) -> tuple[str, object]:
    """Single Web Safe Guard & Factory Reset orchestrator backing Web and E2E tests."""
    resolved_pin = resolve_safeguard_web_pin(
        pin,
        env_var="FACTORY_RESET_PIN" if mode == "factory_reset" else None,
    )
    resolved_timeout = (
        (pin_timeout if pin_timeout is not None else "").strip()
        or os.getenv("SAFEGUARD_PIN_TIMEOUT", "").strip()
        or settings.test_data.safeguard_pin_timeout
        or None
    )
    if mode == "all_options_temp":
        target_name = temp_name or "Automation-SafeGuard-Check"
        options = run_on_temp_component(
            page,
            component_type="Security",
            component_name=target_name,
            action=lambda cp, comp_name: cp.verify_safeguard_options_accessible(
                name=comp_name,
                pin=resolved_pin,
            ),
        )
        return target_name, options

    components_page = open_policy_components_page(page)
    if mode == "update_existing":
        comp_name, verified_options, new_timeout = components_page.update_existing_safeguard_component(
            name=component_name,
            pin=resolved_pin,
        )
        return comp_name, {"verified_options": verified_options, "timeout": new_timeout}

    if mode == "profile_option":
        assert option_label, "option_label is required for mode='profile_option'."
        comp_name = components_page.enable_safeguard_profile_option(
            option_label=option_label,
            name=component_name,
            pin=resolved_pin,
        )
        return comp_name, option_label

    if mode == "profile_options_on_policy":
        labels = option_labels or list(components_page.safeguard_profile_options.keys())
        comp_name, enabled = components_page.enable_safeguard_profile_options(
            option_labels=labels,
            name=component_name,
            pin=resolved_pin,
            pin_timeout=resolved_timeout,
        )
        if policy_name:
            policies_page = open_policies_page(page)
            policies_page.verify_policy_security_safeguard_applied(
                policy_name=policy_name,
                security_component_name=comp_name,
            )
        return comp_name, enabled

    if mode == "factory_reset":
        comp_name = components_page.enable_factory_reset_with_pin(name=component_name, pin=resolved_pin)
        return comp_name, resolved_pin

    if mode == "random_timeout":
        comp_name, timeout_sec = components_page.set_random_safeguard_pin_timeout(
            name=component_name,
            pin=resolved_pin,
        )
        return comp_name, timeout_sec

    if mode == "random_pin":
        comp_name, new_pin, timeout_sec = components_page.set_random_safeguard_pin(name=component_name)
        return comp_name, {"pin": new_pin, "timeout": timeout_sec}

    if mode == "disable_default":
        comp_name, was_on = components_page.disable_safeguard_default_and_save(name=component_name)
        return comp_name, was_on

    raise ValueError(f"Unsupported Safe Guard flow mode: {mode!r}")


def orchestrate_stealth_mode_web(
    page,
    *,
    mode: str,
    component_name: str | None = None,
    policy_name: str | None = None,
    brightness_level: str | None = None,
    media_volume: str | None = None,
    slider_overrides: dict[str, str] | None = None,
) -> tuple[str, object]:
    """Single Web Stealth Mode orchestrator backing Web tests (`"tc63"`, `"profile_settings"`, `"locked_view_tc66"`)."""
    components_page = open_policy_components_page(page)
    if mode == "tc63":
        return components_page.configure_and_update_stealth_mode(
            name=component_name,
            brightness_level=brightness_level,
            media_volume=media_volume,
        )
    if mode == "profile_settings":
        return components_page.update_stealth_mode_profile(
            name=component_name,
            slider_overrides=slider_overrides,
        )
    if mode == "locked_view_tc66":
        target_policy = resolve_policy_name(policy_name)
        comp_name = components_page.enable_locked_stealth_mode(name=component_name)
        policies_page = open_policies_page(page)
        verified_tabs = policies_page.verify_policy_locked_stealth_and_safeguard_viewable(
            policy_name=target_policy,
            security_component_name=comp_name,
        )
        return comp_name, verified_tabs

    raise ValueError(f"Unsupported Stealth Mode flow mode: {mode!r}")


                               ######call screening (Web)######
def orchestrate_call_screening_web(
    page,
    *,
    action: str,
    component_name: str | None = None,
    temp_name: str | None = None,
) -> tuple[str, object]:
    """Single Web Call Screening orchestrator backing Web and E2E TC-71..TC-75 tests."""
    if action == "default_incoming_tc73":
        target_name = temp_name or "Automation-CallScreening-Default"
        default_rule = run_on_temp_component(
            page,
            component_type="Security",
            component_name=target_name,
            action=lambda cp, _name: cp.verify_default_incoming_call_restriction(),
        )
        return target_name, default_rule

    components_page = open_policy_components_page(page)
    if action == "incoming_tc71":
        return components_page.verify_and_select_incoming_call_screening_options(name=component_name)
    if action == "incoming_rules_popup_tc72":
        return components_page.verify_incoming_call_restriction_rule_options(name=component_name)
    if action == "incoming_allow_contacts_tc74":
        return components_page.configure_incoming_call_allow_contacts_only(name=component_name)
    if action == "outgoing_tc75":
        return components_page.verify_outgoing_calls_toggle_and_options(name=component_name)
    if action == "outgoing_allow_contacts":
        return components_page.configure_outgoing_call_allow_contacts_only(name=component_name)

    raise ValueError(f"Unsupported Call Screening flow action: {action!r}")


############ == 2. DEVICES DASHBOARD == #############
                             ######re-usable methods (Devices)######
def verify_device_scout_tabs_and_apps(scout_page, *, check_apps: bool = False) -> None:
    """Open Sonim SCOUT on device and verify tabs (and tab applications when `check_apps=True`)."""
    if check_apps:
        scout_page.verify_all_tab_applications_listed()
    else:
        scout_page.verify_all_tabs_accessible()


def sync_device_and_check_policy_name(scout_page, policy_name: str) -> None:
    """Open SCOUT on device, trigger Sync, navigate to Support, and verify applied `policy_name`."""
    scout_page.open_scout()
    scout_page.device_sync()
    scout_page.navigate_to_scout_menu("support")
    scout_page.policy_name_check(policy_name)


def wait_for_device_policy_version_sync(
    scout_page,
    *,
    expected_policy_name: str,
    expected_policy_version: str,
    timeout_s: int = 180,
    poll_interval_s: int = 10,
) -> tuple[str, str]:
    """Poll device `SCOUT Information` until `Policy Name` & `Policy Version` match Web."""
    return scout_page.wait_and_verify_policy_version_synced(
        expected_policy_name=expected_policy_name,
        expected_policy_version=expected_policy_version,
        timeout_s=timeout_s,
        poll_interval_s=poll_interval_s,
    )


                                   #########kiosk (Devices)#######
def orchestrate_kiosk_device(
    scout_page,
    action: str,
    *,
    pin: str = "1234",
    expected_apps: list[str] | None = None,
    start_time: str | None = None,
    end_time: str | None = None,
    wait_timeout_s: int = 20,
    prompt_interval_s: int = 5,
    grace_s: int = 60,
    restore_english: bool = True,
    english_pin_hint: str = "Enter exit PIN",
) -> object:
    """Single Device Kiosk orchestrator shared by Mobile and E2E tests."""
    return scout_page.orchestrate_kiosk(
        action,
        pin=pin,
        expected_apps=expected_apps,
        start_time=start_time,
        end_time=end_time,
        wait_timeout_s=wait_timeout_s,
        prompt_interval_s=prompt_interval_s,
        grace_s=grace_s,
        restore_english=restore_english,
        english_pin_hint=english_pin_hint,
    )


                             ######contact transfer (Devices)######
def orchestrate_contact_transfer_device(
    scout_page,
    action: str,
    *,
    option_name: str | None = None,
    extension: str | None = None,
    file_or_path: str | None = None,
    contacts_type: str | None = None,
    name_column: str | None = None,
    number_column: str | None = None,
    timeout_s: int = 20,
) -> object:
    """Single Device Contact Transfer orchestrator shared by Mobile and E2E tests."""
    return scout_page.orchestrate_contact_transfer(
        action,
        option_name=option_name,
        extension=extension,
        file_or_path=file_or_path,
        contacts_type=contacts_type,
        name_column=name_column,
        number_column=number_column,
        timeout_s=timeout_s,
    )


                           ######safe guard & stealth mode (Devices)######
def orchestrate_safeguard_device(
    scout_page,
    action: str,
    *,
    pin: str = "1234",
    feature_name: str | None = None,
    app_name: str = "Settings",
    package_name: str = "com.android.settings",
    auto_activate: bool = False,
    expected_apps: list[str] | None = None,
    required_apps: list[str] | None = None,
    apps: list[tuple[str, str]] | None = None,
    sync_wait_s: int = 5,
) -> object:
    """Single Device SafeGuard orchestrator shared by Mobile and E2E tests."""
    return scout_page.orchestrate_safeguard(
        action,
        pin=pin,
        feature_name=feature_name,
        app_name=app_name,
        package_name=package_name,
        auto_activate=auto_activate,
        expected_apps=expected_apps,
        required_apps=required_apps,
        apps=apps,
        sync_wait_s=sync_wait_s,
    )


def orchestrate_stealth_mode_device(
    scout_page,
    action: str,
    *,
    pin: str = "1234",
) -> object:
    """Single Device Stealth Mode orchestrator for Mobile device validation tests."""
    return scout_page.orchestrate_stealth_mode(action, pin=pin)


                               ######call screening (Devices)######
def orchestrate_call_screening_device(
    scout_page,
    action: str,
    *,
    final_rule: str | None = None,
    expected_default: str = "Allow calls only from contacts",
    wait_timeout_s: int = 120,
    prompt_interval_s: int = 5,
) -> object:
    """Single Device Call Screening orchestrator shared by Mobile and E2E tests."""
    return scout_page.orchestrate_call_screening(
        action,
        final_rule=final_rule,
        expected_default=expected_default,
        wait_timeout_s=wait_timeout_s,
        prompt_interval_s=prompt_interval_s,
    )


############ == 3. E2E DASHBOARD == #############
                             ######re-usable methods (E2E)######
def resolve_security_component_and_policy_args() -> tuple[str | None, str, int, int]:
    """Resolve Security component name, policy name, and sync timing args from environment."""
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


def sync_policy_and_verify_device_version(
    page,
    request,
    *,
    component_name: str,
    policy_name: str,
    component_type: str = "Kiosk",
    sync_timeout_s: int = 180,
    poll_interval_s: int = 10,
    refresh_version: bool = True,
    attachment_name: str | None = None,
    attachment_text: str | None = None,
) -> tuple[object, str, str, str]:
    """Attach `component_name` to `policy_name` on Web, read Version, and poll SCOUT Information until synced."""
    web_version = attach_component_and_get_policy_version(
        page,
        policy_name=policy_name,
        component_name=component_name,
        component_type=component_type,
        refresh_version=refresh_version,
    )
    if attachment_name:
        body = (
            f"Component: {component_name}\nPolicy: {policy_name}\nWeb Version: {web_version}"
            + (f"\n{attachment_text}" if attachment_text else "")
        )
        allure.attach(body, name=attachment_name, attachment_type=allure.attachment_type.TEXT)

    with allure.step("Device: Wait for SCOUT Information Policy Name & Version to match Web"):
        scout_page = request.getfixturevalue("scout_page")
        synced_name, synced_version = wait_for_device_policy_version_sync(
            scout_page,
            expected_policy_name=policy_name,
            expected_policy_version=web_version,
            timeout_s=sync_timeout_s,
            poll_interval_s=poll_interval_s,
        )
    return scout_page, web_version, synced_name, synced_version


                                   #########kiosk (E2E)#######
def orchestrate_kiosk_e2e(
    page,
    request,
    *,
    action: str,
    component_name: str | None = None,
    policy_name: str = "dev",
    pin: str | None = "1234",
    enable_kiosk_if_off: bool = True,
    whitelisted_apps: tuple[str, ...] | list[str] = (),
    disable_schedule_if_on: bool = False,
    start_time: str | None = None,
    end_time: str | None = None,
    sync_timeout_s: int = 180,
    poll_interval_s: int = 10,
    device_wait_timeout_s: int = 20,
    prompt_interval_s: int = 5,
    grace_s: int = 60,
    restore_english: bool = True,
    always_update: bool = False,
    override_exit_pin: str = "",
) -> dict[str, Any]:
    """Single E2E Kiosk orchestrator: Web Kiosk -> Policy Version Sync -> Device Kiosk Verification."""
    apps = list(whitelisted_apps or settings.test_data.kiosk_whitelisted_apps)

    if action in {"exit_default_pin", "exit_random_pin"}:
        pin_mode = "random_pin" if action == "exit_random_pin" else "default_pin"
        pin_label = "Random Exit PIN" if action == "exit_random_pin" else "Default Exit PIN"
        target_name, old_pin, saved_pin = orchestrate_kiosk_web(
            page,
            action=pin_mode,
            pin=None if action == "exit_random_pin" else (pin or "1234"),
            component_name=component_name,
            enable_kiosk_if_off=enable_kiosk_if_off,
            whitelisted_apps=apps,
            disable_schedule_if_on=True,
        )
        scout_page, web_version, synced_name, synced_version = sync_policy_and_verify_device_version(
            page,
            request,
            component_name=target_name,
            policy_name=policy_name,
            component_type="Kiosk",
            sync_timeout_s=sync_timeout_s,
            poll_interval_s=poll_interval_s,
            attachment_name="Web Kiosk Exit PIN & Policy Version",
            attachment_text=f"{pin_label}: {saved_pin}",
        )
        with allure.step("Device: Verify Kiosk applied, enter Exit PIN, and verify Kiosk exited to main screen"):
            in_kiosk = orchestrate_kiosk_device(scout_page, "check_applied", wait_timeout_s=device_wait_timeout_s)
            orchestrate_kiosk_device(scout_page, "exit", pin=saved_pin)
        return {
            "component": target_name,
            "policy": synced_name,
            "web_version": web_version,
            "device_version": synced_version,
            "in_kiosk": in_kiosk,
            "old_pin": old_pin,
            "exit_pin": saved_pin,
        }

    if action == "language_localization":
        target_name = orchestrate_kiosk_web(
            page,
            action="whitelisted_apps",
            whitelisted_apps=apps,
            component_name=component_name,
            policy_name=None,
            enable_kiosk_if_off=enable_kiosk_if_off,
            pin=pin or "1234",
            disable_schedule_if_on=True,
        )
        scout_page, web_version, synced_name, synced_version = sync_policy_and_verify_device_version(
            page,
            request,
            component_name=target_name,
            policy_name=policy_name,
            component_type="Kiosk",
            sync_timeout_s=sync_timeout_s,
            poll_interval_s=poll_interval_s,
            attachment_name="Web Kiosk Component Config",
            attachment_text=f"Whitelisted Apps: {apps}",
        )
        with allure.step("Device: Verify Kiosk active, switch non-English language, and verify localized UI"):
            in_kiosk = orchestrate_kiosk_device(scout_page, "check_applied", wait_timeout_s=device_wait_timeout_s)
            device_locale, localized_details = orchestrate_kiosk_device(
                scout_page,
                "set_non_english_and_verify",
                restore_english=restore_english,
            )
            allure.attach(
                f"Device Locale: {device_locale}\nLocalized Exit Dialog: {localized_details}",
                name="Device Kiosk Localization",
                attachment_type=allure.attachment_type.TEXT,
            )
        return {
            "component": target_name,
            "policy": synced_name,
            "web_version": web_version,
            "device_version": synced_version,
            "in_kiosk": in_kiosk,
            "device_locale": device_locale,
            "localized_details": localized_details,
        }

    if action == "schedule":
        assert start_time and end_time, "start_time and end_time are required for E2E Kiosk schedule."
        target_name = orchestrate_kiosk_web(
            page,
            action="schedule",
            start_time=start_time,
            end_time=end_time,
            component_name=component_name,
            enable_kiosk_if_off=enable_kiosk_if_off,
            pin=pin or "1234",
            whitelisted_apps=apps,
        )
        scout_page, web_version, synced_name, synced_version = sync_policy_and_verify_device_version(
            page,
            request,
            component_name=target_name,
            policy_name=policy_name,
            component_type="Kiosk",
            sync_timeout_s=sync_timeout_s,
            poll_interval_s=poll_interval_s,
            attachment_name="Web Kiosk Schedule & Policy Version",
            attachment_text=f"Start Time: {start_time}\nEnd Time: {end_time}",
        )
        with allure.step("Device: Wait for Start Time -> verify Kiosk enabled; wait for End Time -> verify Kiosk ended"):
            orchestrate_kiosk_device(
                scout_page,
                "schedule",
                start_time=start_time,
                end_time=end_time,
                grace_s=grace_s,
            )
        return {
            "component": target_name,
            "policy": synced_name,
            "web_version": web_version,
            "device_version": synced_version,
        }

    if action == "notifications_on":
        target_name, _, _ = orchestrate_kiosk_web(
            page,
            action="show_notifications_on",
            component_name=component_name,
            enable_kiosk_if_off=enable_kiosk_if_off,
            pin=pin or "1234",
            whitelisted_apps=apps,
            disable_schedule_if_on=True,
        )
        scout_page, web_version, synced_name, synced_version = sync_policy_and_verify_device_version(
            page,
            request,
            component_name=target_name,
            policy_name=policy_name,
            component_type="Kiosk",
            sync_timeout_s=sync_timeout_s,
            poll_interval_s=poll_interval_s,
            attachment_name="Web Kiosk Notifications & Policy Version",
            attachment_text="Show Notifications: ON",
        )
        with allure.step("Device: Verify Kiosk active and Kiosk notification icon opens notifications"):
            in_kiosk = orchestrate_kiosk_device(scout_page, "check_applied", wait_timeout_s=device_wait_timeout_s)
            orchestrate_kiosk_device(scout_page, "notifications")
        return {
            "component": target_name,
            "policy": synced_name,
            "web_version": web_version,
            "device_version": synced_version,
            "in_kiosk": in_kiosk,
        }

    if action == "whitelisted_apps":
        target_name = orchestrate_kiosk_web(
            page,
            action="whitelisted_apps",
            whitelisted_apps=apps,
            component_name=component_name,
            policy_name=None,
            always_update=always_update,
            enable_kiosk_if_off=enable_kiosk_if_off,
            pin=pin or "1234",
            disable_schedule_if_on=True,
        )
        scout_page, web_version, synced_name, synced_version = sync_policy_and_verify_device_version(
            page,
            request,
            component_name=target_name,
            policy_name=policy_name,
            component_type="Kiosk",
            sync_timeout_s=sync_timeout_s,
            poll_interval_s=poll_interval_s,
            attachment_name="Web Kiosk Whitelisted Apps & Policy Version",
            attachment_text=f"Whitelisted Apps: {apps}",
        )
        with allure.step("Device: Verify Kiosk mode is applied and all whitelisted apps appear on Homescreen"):
            in_kiosk = orchestrate_kiosk_device(scout_page, "check_applied", wait_timeout_s=device_wait_timeout_s)
            orchestrate_kiosk_device(scout_page, "whitelisted_apps", expected_apps=apps)
        return {
            "component": target_name,
            "policy": synced_name,
            "web_version": web_version,
            "device_version": synced_version,
            "in_kiosk": in_kiosk,
            "apps": apps,
        }

    if action == "policy_version_sync":
        target_name = orchestrate_kiosk_web(
            page,
            action="enable",
            component_name=component_name,
            whitelisted_apps=apps,
            pin=pin or "1234",
            touch_other_settings=False,
            disable_schedule_if_on=True,
            create_if_missing=True,
        )
        resolved_policy = policy_name or ""
        web_version = (
            open_policies_page(page).get_policy_version(resolved_policy)
            if resolved_policy
            else None
        )
        with allure.step("Device: Check SCOUT Information Policy Name & Version and match Web"):
            scout_page = request.getfixturevalue("scout_page")
            if not resolved_policy or web_version is None:
                dev_policy_name, _ = scout_page.read_scout_policy_info()
                resolved_policy = resolved_policy or dev_policy_name
                web_version = open_policies_page(page).get_policy_version(resolved_policy)
            synced_name, synced_version = wait_for_device_policy_version_sync(
                scout_page,
                expected_policy_name=resolved_policy,
                expected_policy_version=web_version,
                timeout_s=sync_timeout_s,
                poll_interval_s=poll_interval_s,
            )
            allure.attach(
                f"Component: {target_name}\nPolicy: {resolved_policy}\nWeb Version: {web_version}\n"
                f"Device Policy: {synced_name}\nDevice Version: {synced_version}",
                name="Web vs Device Policy Version Match",
                attachment_type=allure.attachment_type.TEXT,
            )
        with allure.step("Device: Verify device is in Kiosk mode after Policy Name & Version match"):
            in_kiosk = orchestrate_kiosk_device(scout_page, "check_applied", wait_timeout_s=device_wait_timeout_s)
        return {
            "component": target_name,
            "policy": synced_name,
            "web_version": web_version,
            "device_version": synced_version,
            "in_kiosk": in_kiosk,
        }

    if action == "show_none_notifications_tc55":
        target_name, web_changed, saved_pin = orchestrate_kiosk_web(
            page,
            action="show_notifications_off",
            component_name=component_name,
            enable_kiosk_if_off=enable_kiosk_if_off,
            pin=pin or "1234",
            whitelisted_apps=apps,
            disable_schedule_if_on=True,
        )
        active_pin = override_exit_pin or saved_pin
        scout_page, web_version, synced_name, synced_version = sync_policy_and_verify_device_version(
            page,
            request,
            component_name=target_name,
            policy_name=policy_name,
            component_type="Kiosk",
            sync_timeout_s=sync_timeout_s,
            poll_interval_s=poll_interval_s,
            attachment_name="Web Kiosk Show None & Policy Version",
            attachment_text=f"Show Notifications Disabled (changed={web_changed})\nExit PIN: {active_pin}",
        )
        device_expected_apps = list(whitelisted_apps) if whitelisted_apps else None
        with allure.step("Device: Verify 'Show None' in Kiosk, wait for SMS/MMS/Email, exit Kiosk, and check My Notifications"):
            device_result = orchestrate_kiosk_device(
                scout_page,
                "show_none_notifications",
                pin=active_pin,
                wait_timeout_s=device_wait_timeout_s,
                prompt_interval_s=prompt_interval_s,
                expected_apps=device_expected_apps,
            )
            allure.attach(
                f"Device TC-55 Result: {device_result}",
                name="Device Kiosk Show None Verification",
                attachment_type=allure.attachment_type.TEXT,
            )
        return {
            "component": target_name,
            "policy": synced_name,
            "web_version": web_version,
            "device_version": synced_version,
            "web_changed": web_changed,
            "exit_pin": active_pin,
            "device_result": device_result,
        }

    raise ValueError(f"Unsupported E2E Kiosk orchestrate action: {action!r}")


                             ######contact transfer (E2E)######
def orchestrate_contact_transfer_e2e(
    page,
    request,
    *,
    action: str,
    component_name: str | None = None,
    file_or_path: str | None = None,
    file_paths: list[str] | tuple[str, ...] | None = None,
    contacts_type: str | None = None,
    name_column: str | None = None,
    number_column: str | None = None,
) -> dict[str, Any]:
    """Single E2E Contact Transfer orchestrator: Web upload/verify + Device import/check."""
    td = settings.test_data
    resolved_contacts_type = contacts_type or td.contact_transfer_mdb_contacts_type
    resolved_name_col = name_column or td.contact_transfer_mdb_name_column
    resolved_number_col = number_column or td.contact_transfer_mdb_number_column

    if action == "mdb_only":
        mdb_file = file_or_path or td.contact_transfer_mdb_file
        scout_page = request.getfixturevalue("scout_page")
        device_result = orchestrate_contact_transfer_device(
            scout_page,
            "mdb_verify",
            file_or_path=mdb_file,
            contacts_type=resolved_contacts_type,
            name_column=resolved_name_col,
            number_column=resolved_number_col,
        )
        return {
            "component": "device-only",
            "selected_file": mdb_file,
            "device_result": device_result,
        }

    if action == "csv_device_then_web":
        scout_page = request.getfixturevalue("scout_page")
        csv_file = file_or_path or td.contact_transfer_csv_file
        device_result = orchestrate_contact_transfer_device(
            scout_page,
            "csv_verify",
            file_or_path=csv_file,
        )
        expected_names, expected_numbers = device_result["expected_contacts"]
        logged_in_page = page or request.getfixturevalue("logged_in_page")
        comp_name, selected_file = orchestrate_contact_transfer_web(
            logged_in_page,
            action="upload_or_select",
            component_name=component_name,
            file_or_path=csv_file,
        )
        allure.attach(
            f"Component: {comp_name}\nSelected/Uploaded File: {selected_file}",
            name="Web Contact Transfer Verification",
            attachment_type=allure.attachment_type.TEXT,
        )
        recheck = scout_page.assert_expected_contacts_on_device(
            expected_names,
            expected_numbers,
            os.path.basename(csv_file),
        )
        device_result["post_web_contacts_recheck"] = recheck
        return {
            "component": comp_name,
            "selected_file": selected_file,
            "device_result": device_result,
        }

    if action == "multi_upload_csv_duplicate":
        scout_page = request.getfixturevalue("scout_page")
        csv_file = file_or_path or td.contact_transfer_csv_file
        device_result = orchestrate_contact_transfer_device(
            scout_page,
            "csv_duplicate_review_delete",
            file_or_path=csv_file,
        )
        expected_names, expected_numbers = device_result["expected_contacts"]
        logged_in_page = page or request.getfixturevalue("logged_in_page")
        comp_name, uploaded_files = orchestrate_contact_transfer_web(
            logged_in_page,
            action="multi_upload",
            component_name=component_name,
            file_paths=file_paths,
        )
        recheck = scout_page.assert_expected_contacts_on_device(
            expected_names,
            expected_numbers,
            os.path.basename(csv_file),
        )
        device_result["post_web_contacts_recheck"] = recheck
        return {
            "component": comp_name,
            "uploaded_files": uploaded_files,
            "device_result": device_result,
        }

    comp_name, selected_file = orchestrate_contact_transfer_web(
        page,
        action="upload_or_select",
        component_name=component_name,
        file_or_path=file_or_path,
    )
    allure.attach(
        f"Component: {comp_name}\nSelected/Uploaded File: {selected_file}",
        name="Web Contact Transfer Verification",
        attachment_type=allure.attachment_type.TEXT,
    )
    scout_page = request.getfixturevalue("scout_page")
    device_result = orchestrate_contact_transfer_device(
        scout_page,
        action,
        file_or_path=file_or_path,
        contacts_type=resolved_contacts_type,
        name_column=resolved_name_col,
        number_column=resolved_number_col,
    )
    return {
        "component": comp_name,
        "selected_file": selected_file,
        "device_result": device_result,
    }


                           ######safe guard & stealth mode (E2E)######
def orchestrate_safeguard_e2e(
    page,
    request,
    *,
    mode: str,
    component_name: str | None = None,
    pin: str = "1234",
    temp_name: str | None = None,
) -> dict[str, Any]:
    """Single E2E SafeGuard orchestrator: Web Security component + Device SafeGuard checks."""
    if mode == "all_options_tc30":
        target_temp = temp_name or "Automation-SafeGuard-Comp"
        _, web_options = orchestrate_safeguard_web(
            page,
            mode="all_options_temp",
            pin=pin,
            temp_name=target_temp,
        )
        allure.attach(
            f"Component: {target_temp}\nVerified Options: {web_options}",
            name="Web Safe Guard Options Verification",
            attachment_type=allure.attachment_type.TEXT,
        )
        scout_page = request.getfixturevalue("scout_page")
        device_options = orchestrate_safeguard_device(scout_page, "options_displayed")
        allure.attach(
            f"Displayed SafeGuard Options: {device_options}",
            name="Device SafeGuard Options Verification",
            attachment_type=allure.attachment_type.TEXT,
        )
        return {
            "component": target_temp,
            "web_options": web_options,
            "device_options": device_options,
        }

    if mode == "activation_off_tc32":
        comp_name, was_on = orchestrate_safeguard_web(
            page,
            mode="disable_default",
            component_name=component_name,
        )
        allure.attach(
            f"Component: {comp_name}\nwas_on={was_on}\nnow_enabled=False",
            name="Web Safe Guard Disabled Verification",
            attachment_type=allure.attachment_type.TEXT,
        )
        scout_page = request.getfixturevalue("scout_page")
        opened_after_sync = orchestrate_safeguard_device(scout_page, "apps_open_no_pin_after_web_disable")
        scout_page.open_safeguard()
        verified_tc32 = orchestrate_safeguard_device(scout_page, "no_pin_activation_off", pin=pin)
        allure.attach(
            f"Opened after Web disable: {opened_after_sync}\nTC-32 Activation OFF verified: {verified_tc32}",
            name="Device SafeGuard Off No-PIN Verification",
            attachment_type=allure.attachment_type.TEXT,
        )
        return {
            "component": comp_name,
            "was_on": was_on,
            "opened_after_sync": opened_after_sync,
            "tc32_apps": verified_tc32,
        }

    raise ValueError(f"Unsupported E2E SafeGuard orchestrate mode: {mode!r}")


                               ######call screening (E2E)######
def orchestrate_call_screening_e2e(
    page,
    request,
    *,
    action: str,
    component_name: str | None = None,
    policy_name: str = "dev",
    temp_name: str | None = None,
    sync_timeout_s: int = 180,
    poll_interval_s: int = 10,
    call_wait_timeout_s: int = 120,
    call_prompt_interval_s: int = 5,
) -> dict[str, Any]:
    """Single E2E Call Screening orchestrator backing TC-71..TC-75 E2E tests."""
    if action == "default_incoming_tc73":
        target_name, web_default_rule = orchestrate_call_screening_web(
            page,
            action="default_incoming_tc73",
            temp_name=temp_name,
        )
        allure.attach(
            f"Temporary Component: {target_name}\nDefault Web Rule: {web_default_rule}",
            name="Web Call Screening TC-73 Default Rule",
            attachment_type=allure.attachment_type.TEXT,
        )
        scout_page = request.getfixturevalue("scout_page")
        device_result = orchestrate_call_screening_device(scout_page, "default_incoming_tc73")
        allure.attach(
            f"Device TC-73 Result: {device_result}",
            name="Device Call Screening TC-73 Default Rule",
            attachment_type=allure.attachment_type.TEXT,
        )
        return {
            "component": target_name,
            "web_default": web_default_rule,
            "device_result": device_result,
        }

    comp_name, web_output = orchestrate_call_screening_web(
        page,
        action=action,
        component_name=component_name,
    )
    allure.attach(
        f"Component: {comp_name}\nWeb Result: {web_output}",
        name=f"Web Call Screening ({action})",
        attachment_type=allure.attachment_type.TEXT,
    )
    scout_page, web_version, synced_name, synced_version = sync_policy_and_verify_device_version(
        page,
        request,
        component_name=comp_name,
        policy_name=policy_name,
        component_type="Security",
        sync_timeout_s=sync_timeout_s,
        poll_interval_s=poll_interval_s,
    )

    if action == "incoming_tc71":
        tc71_result = orchestrate_call_screening_device(scout_page, "incoming_tc71")
        rules_result = orchestrate_call_screening_device(scout_page, "incoming_rules_tc72")
        return {
            "component": comp_name,
            "policy": synced_name,
            "web_version": web_version,
            "device_version": synced_version,
            "web_output": web_output,
            "tc71_result": tc71_result,
            "rules_result": rules_result,
        }

    if action == "incoming_rules_popup_tc72":
        rules_result = orchestrate_call_screening_device(scout_page, "incoming_rules_tc72")
        return {
            "component": comp_name,
            "policy": synced_name,
            "web_version": web_version,
            "device_version": synced_version,
            "web_output": web_output,
            "rules_result": rules_result,
        }

    if action == "incoming_allow_contacts_tc74":
        device_cfg = orchestrate_call_screening_device(scout_page, "incoming_allow_contacts_tc74")
        reject_result = orchestrate_call_screening_device(
            scout_page,
            "wait_auto_reject_tc74",
            wait_timeout_s=call_wait_timeout_s,
            prompt_interval_s=call_prompt_interval_s,
        )
        return {
            "component": comp_name,
            "policy": synced_name,
            "web_version": web_version,
            "device_version": synced_version,
            "web_output": web_output,
            "device_cfg": device_cfg,
            "reject_result": reject_result,
        }

    if action == "outgoing_tc75":
        device_result = orchestrate_call_screening_device(scout_page, "outgoing_tc75")
        return {
            "component": comp_name,
            "policy": synced_name,
            "web_version": web_version,
            "device_version": synced_version,
            "web_output": web_output,
            "device_result": device_result,
        }

    raise ValueError(f"Unsupported E2E Call Screening orchestrate action: {action!r}")
