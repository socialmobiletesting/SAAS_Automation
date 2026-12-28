import os
import random
import re

from playwright.sync_api import Locator
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import expect

from pages.base_page import BasePage, log
from pages.components.sidebar_menu import SidebarMenu


class PolicyComponentsPage(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.heading = page.get_by_role("heading", name="Policy Components")
        self.add_component_button = page.get_by_role("button", name="Add Component")
        self.add_component_trigger = page.locator("//span[text()='Add Component']")
        self.add_popup_heading = page.get_by_text("Add Policy Component")
        self.type_dropdown = page.locator("[data-testid='type'] div[class*='dropdown']")
        self.dropdown_security_option = page.locator("//span[text()='Security']")
        self.dropdown_kiosk_option = page.locator("//span[text()='Kiosk']")
        self.name_input = page.locator("[data-testid='name'] input")
        self.submit_button = page.get_by_test_id("add-undefined-undefined")
        self.search_input = page.locator("input[placeholder='Search']")

        self.developer_options_section = page.locator("//div[text()='Developer Options Settings']")
        self.dev_enable_by_default = page.get_by_test_id("developerOptionsSettings.enableByDefault")
        self.dev_allow_user_to_change = page.get_by_test_id("developerOptionsSettings.allowUserToChange")
        self.usb_enable_by_default = page.get_by_test_id(
            "developerOptionsSettings.usbDebuggingSettings.enableByDefault"
        )
        self.usb_allow_user_to_change = page.get_by_test_id(
            "developerOptionsSettings.usbDebuggingSettings.allowUserToChange"
        )
        self.update_button = page.get_by_role("button", name="Update")
        self.usb_connection_settings = page.get_by_text("USB Connection Settings", exact=True)
        self.usb_connection_enable_by_default = page.get_by_test_id("usbConnectionSettings.enableByDefault")
        self.usb_connection_allow_user_to_change = page.get_by_test_id("usbConnectionSettings.allowUserToChange")

        # Kiosk component locators
        self.kiosk_enable_checkbox = page.get_by_test_id("kioskSettings.enableKiosk")
        self.kiosk_pin_input = page.locator("[data-testid='kioskSettings.pin'] input")
        self.kiosk_app_icon_order_header = page.get_by_text("App Icon Order", exact=False).first
        self.kiosk_select_apps_dropdown = page.locator(
            "div[class*='_kioskAppsOrderList_'] div[class*='_dropdown_']"
        ).first
        self.kiosk_order_list = page.locator("div[class*='_kioskAppsOrderList_'] div[class*='_orderList_']")
        self.kiosk_show_notifications_checkbox = page.get_by_test_id(
            "kioskSettings.designSettings.showNotifications"
        )
        self.kiosk_schedule_switch = page.get_by_test_id("kioskSettings.schedule.enable")
        self.kiosk_schedule_start_time = page.locator("[data-testid='kioskSettings.schedule.startTime'] input")
        self.kiosk_schedule_end_time = page.locator("[data-testid='kioskSettings.schedule.endTime'] input")
        self.form_error_banner = page.locator("[class*='_errorBanner_']")
        self.confirm_dialog = page.locator("div[class*='_dialog_']")

        # Contact Transfer (General component) + File Manager modal locators
        self.contact_transfer_label = page.locator("//span[normalize-space()='Upload Contact Transfer File']")
        self.contact_transfer_select_area = page.locator(
            "//span[normalize-space()='Upload Contact Transfer File']/following-sibling::div[contains(@class, '_selectArea_')]"
        )
        self.contact_transfer_template_button = page.locator(
            "//span[normalize-space()='Upload Contact Transfer File']/parent::div//button[contains(., 'Download sample template')]"
        )
        self.contact_transfer_chip_names = self.contact_transfer_select_area.locator("span[class*='_fileName_']")
        self.file_manager_dialog = page.locator("div[class*='_dialog_']:has(div[class*='_fileManager_'])")
        self.file_manager_search_input = self.file_manager_dialog.locator("input[placeholder='Search files...']")
        self.file_manager_files_list = self.file_manager_dialog.locator("div[class*='_filesList_']")
        self.file_manager_file_cards = self.file_manager_files_list.locator("div[class*='_fileCard_']")
        self.file_manager_upload_zone = self.file_manager_dialog.locator("div[class*='_uploadZone_']")
        self.file_manager_file_input = self.file_manager_upload_zone.locator("input[type='file']")
        self.file_manager_cancel_button = self.file_manager_dialog.get_by_test_id("cancel-undefined-undefined")
        self.file_manager_select_button = self.file_manager_dialog.get_by_test_id("select-undefined-undefined")

        # Safe Guard (Security component) locators (note portal spelling: safeGaurd)
        self.safeguard_section = page.get_by_text("Safe Guard Settings", exact=True)
        self.safeguard_enable_by_default = page.get_by_test_id("safeGaurd.enableByDefault")
        self.safeguard_allow_user_to_change_state = page.get_by_test_id("safeGaurd.allowUserToChangeDefaultState")
        self.safeguard_pin_input = page.locator("[data-testid='safeGaurd.pin'] input")
        self.safeguard_pin_timeout_slider = page.locator("[data-testid='safeGaurd.pinTimeout'] input[type='range']")
        self.safeguard_allow_user_to_change_pin = page.get_by_test_id("safeGaurd.allowUserToChangePin")
        self.safeguard_allow_user_to_change_profile = page.get_by_test_id("safeGaurd.allowUserToChangeProfile")
        self.safeguard_profile_heading = (
            page.locator("div[class*='_accordionItem_']:has(div[data-testid='safeGaurd.enableByDefault'])")
            .first
            .get_by_text("Profile", exact=True)
        )
        self.safeguard_profile_options = {
            "Enable Contact Modification": page.get_by_test_id("safeGaurd.profile.contactModification"),
            "Enable Call Blocking": page.get_by_test_id("safeGaurd.profile.callBlocking"),
            "Enable Bluetooth Restriction": page.get_by_test_id("safeGaurd.profile.bluetoothRestriction"),
            "Enable USB Restriction": page.get_by_test_id("safeGaurd.profile.usbRestriction"),
            "Enable Wi-Fi Restriction": page.get_by_test_id("safeGaurd.profile.wifiRestriction"),
            "Enable Tethering and Portable Hotspot": page.get_by_test_id("safeGaurd.profile.tetheringHotspot"),
            "Enable Location Access": page.get_by_test_id("safeGaurd.profile.locationAccess"),
            "Enable Security Access": page.get_by_test_id("safeGaurd.profile.securityAccess"),
        }

        # Factory Reset Settings (Security component) locators
        self.factory_reset_section = page.get_by_text("Factory Reset Settings", exact=True)
        self.factory_reset_enable = page.get_by_test_id("factoryReset.enableByDefault")
        self.factory_reset_enable_pin = page.get_by_test_id("factoryReset.enableFactoryResetPin")
        self.factory_reset_pin_input = page.locator("[data-testid='factoryReset.pin'] input")

        # Stealth Mode (Security component) locators
        self.stealth_mode_section = page.get_by_text("Stealth Mode", exact=True)
        self.stealth_enable_by_default = page.get_by_test_id("stealthMode.enableByDefault")
        self.stealth_lock = page.get_by_test_id("stealthMode.lockStealthMode")
        self.stealth_media_volume = page.locator("[data-testid='stealthMode.profile.mediaLevel'] input[type='range']")
        self.stealth_alarm_volume = page.locator("[data-testid='stealthMode.profile.alarmLevel'] input[type='range']")
        self.stealth_ring_volume = page.locator("[data-testid='stealthMode.profile.ringLevel'] input[type='range']")
        self.stealth_notification_volume = page.locator(
            "[data-testid='stealthMode.profile.notificationLevel'] input[type='range']"
        )
        self.stealth_enable_display_off = page.get_by_test_id("stealthMode.profile.enableDisplayOff")
        self.stealth_brightness_level = page.locator(
            "[data-testid='stealthMode.profile.brightnessLevel'] input[type='range']"
        )
        self.stealth_vibration_for_calls = page.get_by_test_id("stealthMode.profile.vibrationForCalls")
        self.stealth_led = page.get_by_test_id("stealthMode.profile.led")
        self.stealth_keypad_sounds = page.get_by_test_id("stealthMode.profile.keypadSounds")
        self.stealth_dialpad_sounds = page.get_by_test_id("stealthMode.profile.dialpadSounds")
        self.stealth_screen_lock_sounds = page.get_by_test_id("stealthMode.profile.screenLockSounds")
        self.stealth_touch_sounds = page.get_by_test_id("stealthMode.profile.touchSounds")
        self.stealth_vibrate_on_tap = page.get_by_test_id("stealthMode.profile.vibrateOnTap")
        self.stealth_vibrate_on_toggle = page.get_by_test_id("stealthMode.profile.vibrateOnStealthToggle")
        self.stealth_allow_user_to_change = page.get_by_test_id("stealthMode.allowUserToChange")

        # Call and Message Screening (Security component) locators
        self.call_screening_section = page.locator(
            "div[class*='_accordion_']:has-text('Call and Message Screening')"
        ).first
        self.call_screening_section_header = self.call_screening_section.locator(
            "> div[class*='_header_']"
        ).first
        self.call_screening_incoming_section = self.call_screening_section.locator(
            "div[class*='_accordion_']:has-text('Screen Incoming Calls')"
        ).first
        self.call_screening_incoming_switch = page.get_by_test_id("callScreening.incomingCalls.enabled")
        self.call_screening_incoming_voicemail = page.get_by_test_id("callScreening.incomingCalls.voiceMailRule")
        self.call_screening_incoming_restriction = page.get_by_test_id("callScreening.incomingCalls.restrictionType")
        self.call_screening_outgoing_section = self.call_screening_section.locator(
            "div[class*='_accordion_']:has-text('Screen Outgoing Calls')"
        ).first
        self.call_screening_outgoing_section_header = self.call_screening_outgoing_section.locator(
            "> div[class*='_header_']"
        ).first
        self.call_screening_outgoing_switch = page.get_by_test_id("callScreening.outgoingCalls.enabled")
        self.call_screening_outgoing_restriction = page.get_by_test_id("callScreening.outgoingCalls.restrictionType")

        # Applications (Application component) locators
        self.applications_accordion_header = page.locator("div[class*='_header_']:has-text('Applications (')").first
        self.applications_table_wrapper = page.locator("div[class*='_applications_']").first
        self.applications_table_search = self.applications_table_wrapper.locator("input[placeholder='Search']")

        self.menu = SidebarMenu(page)

    def verify_loaded(self) -> "PolicyComponentsPage":
        self.expect_visible(self.heading, "Policy Components heading")
        self.expect_visible(self.add_component_button, "Add Component button")
        self.screenshot("policy_components_page")
        return self

    def _create_component(self, type_option_locator, type_label: str, name: str) -> None:
        self.click(self.add_component_trigger, "Add Component trigger")
        self.expect_visible(self.add_popup_heading, "Add Policy Component popup heading")

        self.click(self.type_dropdown, "component type dropdown")
        try:
            type_option_locator.wait_for(state="visible", timeout=5000)
        except PlaywrightTimeoutError as exc:
            raise AssertionError(f"Policy Component type '{type_label}' is not available in the portal.") from exc
        self.click(type_option_locator, f"{type_label} option")

        self.fill(self.name_input, name, "component name")
        self.click(self.submit_button, "Add/submit button")

    def create_security_component(self, name: str) -> None:
        self._create_component(self.dropdown_security_option, "Security", name)

    def create_kiosk_component(self, name: str) -> None:
        self._create_component(self.dropdown_kiosk_option, "Kiosk", name)

    def _ensure_kiosk_apps_selected(self, whitelisted_apps: tuple[str, ...] | list[str]) -> None:
        """Open App Icon Order if collapsed and select any missing `whitelisted_apps`."""
        if not self.kiosk_select_apps_dropdown.is_visible():
            self.click(self.kiosk_app_icon_order_header, "App Icon Order accordion")
            self.expect_visible(self.kiosk_select_apps_dropdown, "Select apps dropdown")
        for app_name in whitelisted_apps:
            if not self._is_whitelisted_app_listed(app_name):
                self._select_kiosk_app_from_dropdown(app_name)

    def enable_kiosk_mode(
        self,
        whitelisted_apps: tuple[str, ...] | list[str] = ("Settings",),
        pin: str = "1234",
        touch_other_settings: bool = True,
    ) -> None:
        """Ensure Kiosk Mode is ON with `pin`. Skips PIN/Update if already ON with matching PIN."""
        self.expect_visible(self.kiosk_enable_checkbox, "Enable Kiosk checkbox")
        kiosk_was_off = self.kiosk_enable_checkbox.locator("span[class*='_unchecked_']").count() > 0
        if kiosk_was_off:
            self.check_if_unchecked(self.kiosk_enable_checkbox, "Enable Kiosk")

        self.expect_visible(self.kiosk_pin_input, "Kiosk Mode Exit PIN input")
        current_pin = self.kiosk_pin_input.input_value().strip()
        needs_pin_update = kiosk_was_off or current_pin != pin
        if needs_pin_update:
            self.fill(self.kiosk_pin_input, pin, "Kiosk Mode Exit PIN")
        else:
            log.info(f"Kiosk Mode Exit PIN is already '{pin}' — OK, no change needed.")

        if touch_other_settings:
            self._ensure_kiosk_apps_selected(whitelisted_apps)

        self.screenshot("kiosk_component_configured")
        if needs_pin_update or (touch_other_settings and self.update_button.is_enabled()):
            self.click(self.update_button, "Update button")
            self.page.wait_for_timeout(1000)

            if self.form_error_banner.count() > 0 and self.form_error_banner.first.is_visible():
                if not touch_other_settings and whitelisted_apps:
                    self._ensure_kiosk_apps_selected(whitelisted_apps)
                    self.click(self.update_button, "Update button")
                    self.page.wait_for_timeout(1000)
                if self.form_error_banner.count() > 0 and self.form_error_banner.first.is_visible():
                    raise AssertionError(
                        f"Failed to save Kiosk component: {self.form_error_banner.first.inner_text()}"
                    )
            self.expect_visible(self.heading, "Policy Components heading after Update")
        else:
            self.menu.open_policy_components()
            self.expect_visible(self.heading, "Policy Components heading (already configured)")

    def _open_and_assert_kiosk_enabled(self, name: str | None = None) -> str:
        """Open Kiosk component `name` (or newest Kiosk component) and assert Enable Kiosk is checked."""
        if name:
            self.search_security_component_name(name)
            self.open_component_for_configuration(name)
        else:
            name = self.open_first_kiosk_component()

        self.expect_visible(self.kiosk_enable_checkbox, "Enable Kiosk checkbox")
        try:
            expect(self.kiosk_enable_checkbox.locator("span[class*='_checked_']")).to_have_count(1, timeout=5000)
        except AssertionError as exc:
            raise AssertionError(f"Enable Kiosk is OFF in component '{name}'.") from exc
        return name

    def verify_kiosk_enabled(
        self,
        name: str | None = None,
        expected_apps: tuple[str, ...] | list[str] | None = None,
    ) -> str:
        """Open Kiosk component `name` (or latest), assert Enable Kiosk is checked and `expected_apps` are listed."""
        name = self._open_and_assert_kiosk_enabled(name)

        if expected_apps:
            if not self.kiosk_select_apps_dropdown.is_visible():
                self.click(self.kiosk_app_icon_order_header, "App Icon Order accordion")
            self.expect_visible(self.kiosk_order_list, "App Icon Order listed apps container")
            missing = [app for app in expected_apps if not self._is_whitelisted_app_listed(app)]
            if missing:
                listed_texts = sorted({
                    text.strip()
                    for text in self.kiosk_order_list.locator(
                        "span[class*='_appName_'], span[class*='_packageName_']"
                    ).all_inner_texts()
                    if text.strip()
                })
                raise AssertionError(
                    f"Expected whitelisted apps {list(expected_apps)} in App Icon Order for '{name}', "
                    f"missing {missing}; actually listed: {listed_texts}"
                )
            self.screenshot("kiosk_whitelisted_apps_verified")
        return name

    def _open_first_component_by_type(self, comp_type: str) -> str:
        """Find the newest component of `comp_type` in the table, open Configure, and return its name."""
        type_rows = self.page.locator(f"//tbody/tr[.//td[normalize-space()='{comp_type}']]")
        if type_rows.count() == 0:
            self.search_security_component_name(comp_type)
            self.page.wait_for_timeout(1000)
        try:
            type_rows.first.wait_for(state="visible", timeout=5000)
        except PlaywrightTimeoutError as exc:
            raise AssertionError(f"No '{comp_type}' component found in Policy Components.") from exc

        first_row = type_rows.first
        name_cell = first_row.locator("td").nth(1)
        component_name = (name_cell.get_attribute("title") or name_cell.inner_text()).strip()
        self.click(first_row.locator("button[title='Configure']"), f"Configure button for '{component_name}'")
        return component_name

    def open_first_kiosk_component(self) -> str:
        """Find the newest Kiosk-type component in the table, open Configure, and return its name."""
        return self._open_first_component_by_type("kiosk")

    def open_first_general_component(self) -> str:
        """Find the newest General-type component in the table, open Configure, and return its name."""
        return self._open_first_component_by_type("general")

    def verify_kiosk_show_notifications_enabled(self, name: str | None = None) -> str:
        """Open Kiosk component `name` (or the latest Kiosk component) and assert Show Notifications is checked."""
        name = self._open_and_assert_kiosk_enabled(name)

        self.expect_visible(self.kiosk_show_notifications_checkbox, "Show Notifications checkbox")
        try:
            expect(
                self.kiosk_show_notifications_checkbox.locator("span[class*='_checked_']")
            ).to_have_count(1, timeout=5000)
        except AssertionError as exc:
            self.screenshot("kiosk_show_notifications_off")
            raise AssertionError(f"Kiosk 'Show Notifications' is OFF/unchecked in component '{name}'.") from exc

        self.screenshot("kiosk_show_notifications_on")
        return name

    def _open_and_enable_kiosk_if_off(self, name: str | None = None, pin: str = "1234") -> tuple[str, bool]:
        """Open Kiosk component `name` (or newest Kiosk row) and enable Kiosk (+ fill empty PIN) if OFF."""
        if name:
            self.search_security_component_name(name)
            self.open_component_for_configuration(name)
        else:
            name = self.open_first_kiosk_component()
        self.expect_visible(self.kiosk_enable_checkbox, "Enable Kiosk checkbox")
        if self.kiosk_enable_checkbox.locator("span[class*='_unchecked_']").count() > 0:
            self.check_if_unchecked(self.kiosk_enable_checkbox, "Enable Kiosk")
            self.expect_visible(self.kiosk_pin_input, "Kiosk Mode Exit PIN input")
            if not self.kiosk_pin_input.input_value().strip():
                self.fill(self.kiosk_pin_input, pin, "Kiosk Mode Exit PIN")
            return name, True
        return name, False

    def enable_kiosk_show_notifications(
        self,
        name: str | None = None,
        enable_kiosk_if_off: bool = False,
        pin: str = "1234",
        whitelisted_apps: tuple[str, ...] | list[str] = (),
    ) -> str:
        """Open Kiosk component `name`, turn Show Notifications ON (and Kiosk ON if `enable_kiosk_if_off`), save if changed, and verify."""
        if enable_kiosk_if_off:
            name, changed = self._open_and_enable_kiosk_if_off(name, pin)
        else:
            name = self._open_and_assert_kiosk_enabled(name)
            changed = False

        self.expect_visible(self.kiosk_show_notifications_checkbox, "Show Notifications checkbox")
        if self.kiosk_show_notifications_checkbox.locator("span[class*='_unchecked_']").count() > 0:
            self.check_if_unchecked(self.kiosk_show_notifications_checkbox, "Show Notifications")
            changed = True

        self.screenshot("kiosk_show_notifications_enabled")
        if changed or self.update_button.is_enabled():
            self.click(self.update_button, "Update button")
            self.page.wait_for_timeout(1000)
            if self.form_error_banner.count() > 0 and self.form_error_banner.first.is_visible():
                if whitelisted_apps:
                    self._ensure_kiosk_apps_selected(whitelisted_apps)
                    self.click(self.update_button, "Update button")
                    self.page.wait_for_timeout(1000)
                if self.form_error_banner.count() > 0 and self.form_error_banner.first.is_visible():
                    raise AssertionError(
                        f"Failed to save Kiosk Show Notifications: {self.form_error_banner.first.inner_text()}"
                    )
            self.expect_visible(self.heading, "Policy Components heading after Update")
            return self.verify_kiosk_show_notifications_enabled(name)

        self.screenshot("kiosk_show_notifications_on")
        return name

    def _step_time_segment(self, current: int, target: int, modulus: int) -> None:
        """Adjust the currently selected time segment from `current` to `target` using shortest arrows."""
        up_steps = (target - current) % modulus
        down_steps = (current - target) % modulus
        key = "ArrowUp" if up_steps <= down_steps else "ArrowDown"
        for _ in range(min(up_steps, down_steps)):
            self.page.keyboard.press(key)
            self.page.wait_for_timeout(30)

    def _set_kiosk_time_input(self, time_input, hh_mm: str, label: str) -> None:
        """Set a readonly segmented HH:MM time input via keyboard entry."""
        assert re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", hh_mm), (
            f"Invalid {label} {hh_mm!r}; expected 24-hour 'HH:MM' format (e.g. '09:30')."
        )
        hh, mm = hh_mm.split(":")
        tgt_h, tgt_m = int(hh), int(mm)
        time_input.scroll_into_view_if_needed()
        expect(time_input).to_be_visible(timeout=self.timeout)
        self.page.wait_for_timeout(150)
        box = time_input.bounding_box()
        assert box is not None, f"Could not determine bounding box for {label}."

        left_pos = {"x": min(15.0, box["width"] * 0.25), "y": box["height"] / 2}
        time_input.click(position=left_pos)
        self.page.wait_for_timeout(100)
        self.page.keyboard.press("Backspace")
        self.page.wait_for_timeout(100)
        for ch in hh:
            self.page.keyboard.press(ch)
            self.page.wait_for_timeout(60)
        self.page.keyboard.press("ArrowRight")
        self.page.wait_for_timeout(60)
        for ch in mm:
            self.page.keyboard.press(ch)
            self.page.wait_for_timeout(60)

        # Guarantee exact HH:MM with arrow-step adjustment if a digit was dropped by the masked widget
        cur_val = time_input.input_value()
        if cur_val != hh_mm and re.fullmatch(r"\d{2}:\d{2}", cur_val):
            cur_h, cur_m = (int(part) for part in cur_val.split(":"))
            if cur_h != tgt_h:
                time_input.click(position=left_pos)
                self.page.wait_for_timeout(60)
                self._step_time_segment(cur_h, tgt_h, 24)
            if cur_m != tgt_m:
                time_input.click(position=left_pos)
                self.page.keyboard.press("ArrowRight")
                self.page.wait_for_timeout(60)
                self._step_time_segment(cur_m, tgt_m, 60)

        expect(time_input).to_have_value(hh_mm, timeout=5000)

    def set_kiosk_schedule_times(
        self,
        start_time: str,
        end_time: str,
        name: str | None = None,
        enable_kiosk_if_off: bool = False,
        pin: str = "1234",
        whitelisted_apps: tuple[str, ...] | list[str] = (),
    ) -> str:
        """Open Kiosk component `name`, enable Kiosk (if `enable_kiosk_if_off`) + Schedule ON, set Start/End times, and verify."""
        if enable_kiosk_if_off:
            name, _ = self._open_and_enable_kiosk_if_off(name, pin)
        else:
            name = self._open_and_assert_kiosk_enabled(name)

        self.expect_visible(self.kiosk_schedule_switch, "Enable Kiosk Schedule switch")
        switch_el = self.kiosk_schedule_switch.locator("[role='switch']")
        if switch_el.get_attribute("aria-checked") != "true":
            self.click(switch_el, "Enable Kiosk Schedule switch")
        expect(switch_el).to_have_attribute("aria-checked", "true", timeout=5000)

        self._set_kiosk_time_input(self.kiosk_schedule_start_time, start_time, "Start Time")
        self._set_kiosk_time_input(self.kiosk_schedule_end_time, end_time, "End Time")
        self.screenshot("kiosk_schedule_configured")
        self.click(self.update_button, "Update button")
        self.page.wait_for_timeout(1000)

        if self.form_error_banner.count() > 0 and self.form_error_banner.first.is_visible():
            if whitelisted_apps:
                self._ensure_kiosk_apps_selected(whitelisted_apps)
                self.click(self.update_button, "Update button")
                self.page.wait_for_timeout(1000)
            if self.form_error_banner.count() > 0 and self.form_error_banner.first.is_visible():
                raise AssertionError(f"Failed to save Kiosk schedule: {self.form_error_banner.first.inner_text()}")
        self.expect_visible(self.heading, "Policy Components heading after Update")

        # Re-open and verify Start/End times persisted
        self._open_and_assert_kiosk_enabled(name)
        expect(switch_el).to_have_attribute("aria-checked", "true", timeout=5000)
        expect(self.kiosk_schedule_start_time).to_have_value(start_time, timeout=5000)
        expect(self.kiosk_schedule_end_time).to_have_value(end_time, timeout=5000)
        self.screenshot("kiosk_schedule_verified")
        return name

    def _save_kiosk_exit_pin(
        self,
        name: str | None,
        pin: str | None,
        enable_kiosk_if_off: bool = False,
        whitelisted_apps: tuple[str, ...] | list[str] = (),
        disable_schedule_if_on: bool = False,
    ) -> tuple[str, str, str]:
        """Open Kiosk component, optionally enable Kiosk / disable schedule, set `pin` (or random 4-digit != current), save, and verify."""
        if enable_kiosk_if_off:
            name, _ = self._open_and_enable_kiosk_if_off(name, pin or "1234")
        else:
            name = self._open_and_assert_kiosk_enabled(name)

        if disable_schedule_if_on and self.kiosk_schedule_switch.count() > 0:
            switch_el = self.kiosk_schedule_switch.locator("[role='switch']")
            if switch_el.is_visible() and switch_el.get_attribute("aria-checked") == "true":
                self.click(switch_el, "Disable Kiosk Schedule switch")
                expect(switch_el).to_have_attribute("aria-checked", "false", timeout=5000)

        self.expect_visible(self.kiosk_pin_input, "Kiosk Mode Exit PIN input")
        previous_pin = (self.kiosk_pin_input.input_value() or "").strip()
        if pin is None:
            clean_pin = previous_pin
            while clean_pin == previous_pin:
                clean_pin = f"{random.randint(1000, 9999)}"
        else:
            clean_pin = pin.strip()
            if not (clean_pin.isdigit() and 4 <= len(clean_pin) <= 8):
                raise ValueError(f"KIOSK_EXIT_PIN must be 4-8 digits, got {pin!r}")

        self.fill(self.kiosk_pin_input, clean_pin, "Kiosk Mode Exit PIN")
        self.screenshot("kiosk_exit_pin_filled")
        self.click(self.update_button, "Update button")
        self.page.wait_for_timeout(1000)

        if self.form_error_banner.count() > 0 and self.form_error_banner.first.is_visible():
            if whitelisted_apps:
                self._ensure_kiosk_apps_selected(whitelisted_apps)
                self.click(self.update_button, "Update button")
                self.page.wait_for_timeout(1000)
            if self.form_error_banner.count() > 0 and self.form_error_banner.first.is_visible():
                raise AssertionError(f"Failed to save Kiosk Exit PIN: {self.form_error_banner.first.inner_text()}")
        self.expect_visible(self.heading, "Policy Components heading after Update")

        self._open_and_assert_kiosk_enabled(name)
        expect(self.kiosk_pin_input).to_have_value(clean_pin, timeout=5000)
        self.screenshot("kiosk_exit_pin_verified")
        return name, previous_pin, clean_pin

    def set_kiosk_exit_pin(
        self,
        pin: str,
        name: str | None = None,
        enable_kiosk_if_off: bool = False,
        whitelisted_apps: tuple[str, ...] | list[str] = (),
        disable_schedule_if_on: bool = False,
    ) -> str:
        """Open Kiosk component `name`, turn Kiosk ON if `enable_kiosk_if_off`, set Exit PIN, save, and verify."""
        name, _, _ = self._save_kiosk_exit_pin(
            name=name,
            pin=pin,
            enable_kiosk_if_off=enable_kiosk_if_off,
            whitelisted_apps=whitelisted_apps,
            disable_schedule_if_on=disable_schedule_if_on,
        )
        return name

    def set_default_kiosk_exit_pin(
        self,
        pin: str = "1234",
        name: str | None = None,
        enable_kiosk_if_off: bool = True,
        whitelisted_apps: tuple[str, ...] | list[str] = (),
        disable_schedule_if_on: bool = True,
    ) -> tuple[str, str, str]:
        """Check current Exit PIN, ensure Kiosk ON and default `pin` (1234) is set, saved, and verified."""
        return self._save_kiosk_exit_pin(
            name=name,
            pin=pin,
            enable_kiosk_if_off=enable_kiosk_if_off,
            whitelisted_apps=whitelisted_apps,
            disable_schedule_if_on=disable_schedule_if_on,
        )

    def set_random_kiosk_exit_pin(
        self,
        name: str | None = None,
        enable_kiosk_if_off: bool = True,
        whitelisted_apps: tuple[str, ...] | list[str] = (),
        disable_schedule_if_on: bool = False,
    ) -> tuple[str, str, str]:
        """Enable Kiosk if OFF, generate a new random 4-digit Exit PIN != current PIN, Update, and verify."""
        return self._save_kiosk_exit_pin(
            name=name,
            pin=None,
            enable_kiosk_if_off=enable_kiosk_if_off,
            whitelisted_apps=whitelisted_apps,
            disable_schedule_if_on=disable_schedule_if_on,
        )

    _KIOSK_APP_ALIASES = {
        "nexa scout": ("nexa scout", "com.sonim.scout"),
        "com.sonim.scout": ("com.sonim.scout", "nexa scout"),
        "settings": ("settings", "com.android.settings"),
        "com.android.settings": ("com.android.settings", "settings"),
    }

    def _is_whitelisted_app_listed(self, app_name: str) -> bool:
        """Return True if `app_name` (or its known package/label alias) is listed in App Icon Order."""
        if self.kiosk_order_list.count() == 0:
            return False
        candidates = self._KIOSK_APP_ALIASES.get(app_name.strip().lower(), (app_name,))
        pattern = "|".join(re.escape(candidate) for candidate in candidates)
        try:
            expect(self.kiosk_order_list).to_contain_text(
                re.compile(pattern, re.IGNORECASE),
                timeout=1500,
            )
            return True
        except AssertionError:
            return False

    def _select_kiosk_app_from_dropdown(self, app_name: str) -> None:
        """Select `app_name` (or its known alias) from the Kiosk 'Select apps to add...' dropdown."""
        candidates = self._KIOSK_APP_ALIASES.get(app_name.strip().lower(), (app_name,))
        pattern = re.compile(
            r"^\s*(?:" + "|".join(re.escape(candidate) for candidate in candidates) + r")\s*$",
            re.IGNORECASE,
        )
        app_option = self.page.locator("span").filter(has_text=pattern).last
        if not app_option.is_visible():
            self.click(self.kiosk_select_apps_dropdown, "Select apps dropdown")
        try:
            app_option.wait_for(state="visible", timeout=5000)
        except PlaywrightTimeoutError as exc:
            listed_texts = sorted({
                text.strip()
                for text in self.kiosk_order_list.locator(
                    "span[class*='_appName_'], span[class*='_packageName_']"
                ).all_inner_texts()
                if text.strip()
            }) if self.kiosk_order_list.count() > 0 else []
            raise AssertionError(
                f"Kiosk app '{app_name}' not available in 'Select apps to add...' dropdown "
                f"(currently listed in App Icon Order: {listed_texts})."
            ) from exc
        self.click(app_option, f"Kiosk app '{app_name}'")

    def ensure_kiosk_whitelisted_apps(
        self,
        whitelisted_apps: tuple[str, ...] | list[str],
        name: str | None = None,
        always_update: bool = False,
        enable_kiosk_if_off: bool = False,
        pin: str = "1234",
    ) -> str:
        """Ensure Kiosk is ON (enabling if `enable_kiosk_if_off=True`), add any missing `whitelisted_apps`, save, and verify."""
        apps = [app.strip() for app in whitelisted_apps if app.strip()]
        assert apps, "At least one app must be provided in KIOSK_WHITELISTED_APPS."

        if enable_kiosk_if_off:
            name, changed = self._open_and_enable_kiosk_if_off(name, pin)
        else:
            name = self._open_and_assert_kiosk_enabled(name)
            changed = False

        if not self.kiosk_select_apps_dropdown.is_visible():
            self.click(self.kiosk_app_icon_order_header, "App Icon Order accordion")
            self.expect_visible(self.kiosk_select_apps_dropdown, "Select apps dropdown")

        for app_name in apps:
            if self._is_whitelisted_app_listed(app_name):
                continue
            self._select_kiosk_app_from_dropdown(app_name)
            changed = True

        if changed or always_update:
            self.screenshot("kiosk_whitelisted_apps_added")
            self.click(self.update_button, "Update button")
            self.page.wait_for_timeout(1000)
            if self.form_error_banner.count() > 0 and self.form_error_banner.first.is_visible():
                raise AssertionError(
                    f"Failed to save Kiosk component: {self.form_error_banner.first.inner_text()}"
                )
            self.expect_visible(self.heading, "Policy Components heading after Update")
            name = self._open_and_assert_kiosk_enabled(name)
            if not self.kiosk_select_apps_dropdown.is_visible():
                self.click(self.kiosk_app_icon_order_header, "App Icon Order accordion")
            for app_name in apps:
                assert self._is_whitelisted_app_listed(app_name), (
                    f"Added app '{app_name}' not found in App Icon Order after Update."
                )

        self.screenshot("kiosk_whitelisted_apps_verified")
        return name

    def _open_general_component(self, name: str | None = None) -> str:
        """Open General component `name` (or newest General component) and assert Contact Transfer section exists."""
        if name:
            self.search_security_component_name(name)
            self.open_component_for_configuration(name)
        else:
            name = self.open_first_general_component()

        try:
            self.contact_transfer_label.wait_for(state="visible", timeout=5000)
        except PlaywrightTimeoutError as exc:
            raise AssertionError(
                f"Component '{name}' does not expose 'Upload Contact Transfer File' (must be a General component)."
            ) from exc
        return name

    def _open_contact_transfer_file_manager(self) -> None:
        """Clear any attached Contact Transfer chip, open File Manager, and verify all controls."""
        clear_buttons = self.contact_transfer_select_area.locator("[class*='_clearButton_']")
        while clear_buttons.count() > 0 and clear_buttons.first.is_visible():
            self.click(clear_buttons.first, "Clear existing Contact Transfer file")
            self.page.wait_for_timeout(200)

        self.click(self.contact_transfer_select_area, "Upload Contact Transfer File area")
        try:
            self.file_manager_dialog.wait_for(state="visible", timeout=5000)
        except PlaywrightTimeoutError:
            box = self.contact_transfer_select_area.bounding_box()
            if box:
                self.contact_transfer_select_area.click(
                    position={"x": max(5.0, box["width"] - 12), "y": box["height"] / 2}
                )
        self.expect_visible(self.file_manager_dialog, "File Manager modal")
        self.expect_visible(self.file_manager_search_input, "File Manager Search files input")
        expect(self.file_manager_search_input).to_be_enabled(timeout=self.timeout)
        self.expect_visible(self.file_manager_upload_zone, "File Manager upload drop zone")
        expect(self.file_manager_file_input).to_be_attached(timeout=self.timeout)
        accept_attr = (self.file_manager_file_input.get_attribute("accept") or "").lower()
        assert ".csv" in accept_attr and ".vcf" in accept_attr, (
            f"Expected upload input to accept .csv,.vcf, got {accept_attr!r}"
        )
        self.expect_visible(self.file_manager_cancel_button, "File Manager Cancel button")
        self.expect_visible(self.file_manager_select_button, "File Manager Select button")

    def verify_and_upload_contact_transfer_file(
        self,
        name: str | None = None,
        file_or_path: str | None = None,
    ) -> tuple[str, str]:
        """Verify Contact Transfer web options are accessible, select/upload a file, save, and verify persistence."""
        name = self._open_general_component(name)
        self.contact_transfer_label.scroll_into_view_if_needed()
        self.expect_visible(self.contact_transfer_select_area, "Upload Contact Transfer File select box")
        self.expect_visible(self.contact_transfer_template_button, "Download sample template button")
        expect(self.contact_transfer_template_button).to_be_enabled(timeout=self.timeout)

        # Verify Download sample template works cleanly
        with self.page.expect_download(timeout=15000) as dl_info:
            self.click(self.contact_transfer_template_button, "Download sample template button")
        download = dl_info.value
        assert download.suggested_filename.lower().endswith(".csv"), (
            f"Expected sample template CSV download, got {download.suggested_filename!r}"
        )

        self._open_contact_transfer_file_manager()

        candidate = (file_or_path or "").strip()
        if candidate and os.path.isfile(candidate):
            self._validate_contact_transfer_file(candidate)
            target_filename = self._upload_file_in_file_manager(candidate)
        else:
            try:
                self.file_manager_file_cards.first.wait_for(state="visible", timeout=10000)
            except PlaywrightTimeoutError as exc:
                raise AssertionError("No files found in Contact Transfer File Manager.") from exc

            if candidate:
                self.fill(self.file_manager_search_input, candidate, "File Manager Search files")
                self.page.wait_for_timeout(600)
                matching_cards = self.file_manager_file_cards.filter(has_text=candidate)
                if matching_cards.count() == 0:
                    raise AssertionError(f"Contact Transfer file '{candidate}' not found in File Manager.")
                target_card = matching_cards.first
            else:
                ct_cards = self.file_manager_file_cards.filter(
                    has_text=re.compile(r"contact", re.IGNORECASE)
                )
                target_card = ct_cards.first if ct_cards.count() > 0 else self.file_manager_file_cards.first

            target_filename = target_card.locator("div[class*='_fileName_']").inner_text().strip()
            if self.file_manager_select_button.is_disabled():
                self.click(target_card, f"Contact Transfer file '{target_filename}'")

        self._save_and_verify_contact_transfer_file(name, target_filename)
        return name, target_filename

    def _upload_file_in_file_manager(self, local_path: str) -> str:
        """Upload `local_path` in the open File Manager modal, wait for completion/refresh, and ensure selected."""
        target_filename = os.path.basename(local_path)
        with self.page.expect_response(
            lambda r: "upload-complete" in r.url and r.status < 400,
            timeout=self.timeout,
        ):
            self.file_manager_file_input.set_input_files(local_path)

        matching_card = self.file_manager_file_cards.filter(has_text=target_filename).first
        try:
            matching_card.wait_for(state="visible", timeout=15000)
        except PlaywrightTimeoutError as exc:
            raise AssertionError(
                f"Uploaded file '{target_filename}' did not appear in File Manager list."
            ) from exc

        try:
            expect(self.file_manager_select_button).to_be_enabled(timeout=5000)
        except AssertionError:
            self.click(matching_card, f"Uploaded file card '{target_filename}'")
        return target_filename

    def _save_and_verify_contact_transfer_file(self, name: str, expected_filename: str) -> None:
        """Select modal file, verify chip appears, click Update, reopen `name`, and verify persistence."""
        expect(self.file_manager_select_button).to_be_enabled(timeout=5000)
        self.screenshot("contact_transfer_file_selected_in_modal")
        self.click(self.file_manager_select_button, "File Manager Select button")
        expect(self.file_manager_dialog).to_be_hidden(timeout=self.timeout)

        expect(self.contact_transfer_chip_names).to_contain_text([expected_filename], timeout=5000)
        self.screenshot("contact_transfer_chip_attached")
        self.click(self.update_button, "Update button")
        self.page.wait_for_timeout(1000)
        if self.form_error_banner.count() > 0 and self.form_error_banner.first.is_visible():
            raise AssertionError(
                f"Failed to save General component '{name}': {self.form_error_banner.first.inner_text()}"
            )
        self.expect_visible(self.heading, "Policy Components heading after Update")

        self._open_general_component(name)
        self.contact_transfer_label.scroll_into_view_if_needed()
        expect(self.contact_transfer_chip_names).to_contain_text([expected_filename], timeout=5000)
        self.screenshot("contact_transfer_file_persisted")

    @staticmethod
    def _validate_contact_transfer_file(path: str) -> None:
        """Validate extension (.csv/.vcf) and ensure CSV files use Mambo Contact Transfer template headers."""
        assert os.path.isfile(path), f"Contact Transfer file not found: {path!r}"
        ext = os.path.splitext(path)[1].lower()
        assert ext in (".csv", ".vcf"), (
            f"Unsupported Contact Transfer file type {ext!r} for {path!r}; accepted: .csv,.vcf"
        )
        if ext == ".csv":
            with open(path, encoding="utf-8-sig") as fh:
                header = fh.readline().strip()
            cols = {c.strip() for c in header.split(",") if c.strip()}
            assert {"First Name", "Mobile Phone 1"}.issubset(cols), (
                f"CSV file '{os.path.basename(path)}' has invalid headers ({header!r}); "
                "expected Mambo Contact Transfer template headers ('First Name,...,Mobile Phone 1,...')."
            )

    def upload_contact_transfer_files_and_update(
        self,
        file_paths: list[str] | tuple[str, ...],
        name: str | None = None,
    ) -> tuple[str, list[str]]:
        """Open General component `name`, upload each valid `.csv`/`.vcf` file in turn, Select, Update, and verify persistence."""
        normalized_paths = [p.strip() for p in file_paths if p.strip()]
        assert normalized_paths, "At least one Contact Transfer file path must be provided."
        for path in normalized_paths:
            self._validate_contact_transfer_file(path)

        name = self._open_general_component(name)
        uploaded_files: list[str] = []

        for step_idx, path in enumerate(normalized_paths, start=1):
            self.contact_transfer_label.scroll_into_view_if_needed()
            self._open_contact_transfer_file_manager()
            try:
                filename = self._upload_file_in_file_manager(path)
            except AssertionError as exc:
                raise AssertionError(f"{exc} (step {step_idx})") from exc
            self._save_and_verify_contact_transfer_file(name, filename)
            uploaded_files.append(filename)

        return name, uploaded_files

    def delete_component(self, name: str) -> None:
        """Delete policy component `name` via confirmation modal."""
        self.search_security_component_name(name)
        row = self.page.locator(f"//tr[.//td[@title='{name}']]")
        try:
            row.first.wait_for(state="visible", timeout=5000)
        except PlaywrightTimeoutError:
            return
        self.click(row.first.locator("button[title='Delete']"), f"Delete button for '{name}'")
        expect(self.confirm_dialog).to_be_visible(timeout=self.timeout)
        self.confirm_dialog.get_by_placeholder("Enter Confirmation Text").fill(f"Delete {name}")
        self.confirm_dialog.get_by_role("button", name="Delete Policy component").click()
        expect(self.confirm_dialog).to_be_hidden(timeout=self.timeout)

    def search_security_component_name(self, name: str) -> None:
        # self.fill(self.search_input, name, "component search box")
        self.search(name, "component search box")

    def open_component_for_configuration(self, name: str) -> None:
        row = self.page.locator(f"//tr[.//td[@title='{name}']]").first
        try:
            expect(row).to_be_visible(timeout=self.timeout)
        except AssertionError as exc:
            raise AssertionError(f"Security component '{name}' not found in the list.") from exc

        self.click(row.locator("button[title='Configure']"), f"Configure button for '{name}'")

    def enable_usb_debugging(self) -> None:
        """Enable Developer Options + USB Debugging, both 'enable by default'
        and 'allow user to change', then save. Idempotent — safe to re-run
        against a component that already has these settings on."""
        self.expect_visible(self.developer_options_section, "Developer Options Settings section")
        self.screenshot("developer_options_visible")

        self.toggle_switch_on(self.dev_enable_by_default, "Developer Options 'Enable by Default'")
        self.screenshot("dev_options_enable_by_default")

        self.check_if_unchecked(self.dev_allow_user_to_change, "Developer Options 'Allow user to change'")
        self.screenshot("dev_options_allow_user_change")

        self.toggle_switch_on(self.usb_enable_by_default, "USB Debugging 'Enable by Default'")
        self.screenshot("usb_debugging_enable_by_default")

        self.check_if_unchecked(self.usb_allow_user_to_change, "USB Debugging 'Allow user to change'")
        self.screenshot("usb_debugging_allow_user_change")

        self.expect_visible(self.usb_connection_settings, "USB Connection Settings")
        self.toggle_switch_off(self.usb_connection_enable_by_default, "USB Connection Settings disabled")
        self.uncheck_if_checked(self.usb_connection_allow_user_to_change, "USB Connection Settings change allowed")


        self.click(self.update_button, "Update button")

    def verify_safeguard_options_accessible(
        self,
        name: str | None = None,
        pin: str = "1234",
        rotate_timeout: bool = False,
    ) -> list[str]:
        """Enable Safe Guard and verify every Safe Guard setting and profile checkbox is accessible, save, and verify."""
        self.expect_visible(self.safeguard_section, "Safe Guard Settings section")
        self.toggle_switch_on(self.safeguard_enable_by_default, "Enable Safe Guard by Default")
        verified: list[str] = ["Enable Safe Guard by Default"]

        checkbox_controls = [
            ("Allow User to Change Default State", self.safeguard_allow_user_to_change_state),
            ("Allow User to Change the PIN", self.safeguard_allow_user_to_change_pin),
            ("Allow User to Change the Profile", self.safeguard_allow_user_to_change_profile),
            *self.safeguard_profile_options.items(),
        ]

        # Check text/range inputs first
        self.expect_visible(self.safeguard_pin_input, "Safe Guard PIN input")
        expect(self.safeguard_pin_input).to_be_enabled(timeout=self.timeout)
        self.fill(self.safeguard_pin_input, pin, "Safe Guard PIN")
        expect(self.safeguard_pin_input).to_have_value(pin, timeout=5000)
        verified.append("PIN*")

        self.expect_visible(self.safeguard_pin_timeout_slider, "Application PIN Timeout slider")
        expect(self.safeguard_pin_timeout_slider).to_be_enabled(timeout=self.timeout)
        target_timeout: str | None = None
        if rotate_timeout:
            current_val = int(self.safeguard_pin_timeout_slider.input_value() or "0")
            choices = [v for v in (5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60) if v != current_val]
            target_timeout = str(random.choice(choices))
            self.safeguard_pin_timeout_slider.fill(target_timeout)
            expect(self.safeguard_pin_timeout_slider).to_have_value(target_timeout, timeout=5000)
        verified.append("Application PIN Timeout (in seconds)*")

        self.expect_visible(self.safeguard_profile_heading, "Safe Guard Profile heading")
        for label, container in checkbox_controls:
            self.check_if_unchecked(container, f"Safe Guard '{label}'")
            expect(container.locator("span[class*='_checked_']")).to_have_count(1, timeout=5000)
            verified.append(label)

        self.screenshot("safeguard_all_options_accessible")
        self.click(self.update_button, "Update button")
        self.page.wait_for_timeout(1000)
        if self.form_error_banner.count() > 0 and self.form_error_banner.first.is_visible():
            raise AssertionError(f"Failed to save Security component: {self.form_error_banner.first.inner_text()}")
        self.expect_visible(self.heading, "Policy Components heading after Update")

        if name:
            self.search_security_component_name(name)
            self.open_component_for_configuration(name)
            expect(self.safeguard_enable_by_default.locator("[role='switch']")).to_have_attribute(
                "aria-checked", "true", timeout=5000
            )
            expect(self.safeguard_pin_input).to_have_value(pin, timeout=5000)
            if target_timeout is not None:
                expect(self.safeguard_pin_timeout_slider).to_have_value(target_timeout, timeout=5000)
            self.screenshot("safeguard_all_options_persisted")

        return verified

    def _open_security_component(self, name: str | None = None) -> str:
        """Open Security component `name` (or newest Security component) and verify Safe Guard section."""
        if name:
            self.search_security_component_name(name)
            self.open_component_for_configuration(name)
        else:
            name = self._open_first_component_by_type("security")
        self.expect_visible(self.safeguard_section, "Safe Guard Settings section")
        return name

    def update_existing_safeguard_component(
        self,
        name: str | None = None,
        pin: str = "1234",
    ) -> tuple[str, list[str], str]:
        """Open existing Security component `name` (or newest), enable all Safe Guard options, rotate PIN timeout, and Update."""
        name = self._open_security_component(name)
        verified = self.verify_safeguard_options_accessible(name=name, pin=pin, rotate_timeout=True)
        applied_timeout = self.safeguard_pin_timeout_slider.input_value().strip()
        return name, verified, applied_timeout

    def enable_safeguard_profile_option(
        self,
        option_label: str,
        name: str | None = None,
        pin: str = "1234",
    ) -> str:
        """Open Security component `name`, ensure Safe Guard + `option_label` ON with `pin`, Update, and verify persistence."""
        comp_name, _ = self.enable_safeguard_profile_options([option_label], name=name, pin=pin)
        return comp_name

    def enable_safeguard_profile_options(
        self,
        option_labels: list[str] | tuple[str, ...],
        name: str | None = None,
        pin: str = "1234",
        pin_timeout: str | None = None,
    ) -> tuple[str, list[str]]:
        """Open Security component `name`, ensure Safe Guard + all `option_labels` ON (optionally setting `pin_timeout`), Update, and verify."""
        labels = list(option_labels)
        unknown = [label for label in labels if label not in self.safeguard_profile_options]
        assert not unknown, (
            f"Unknown Safe Guard profile option(s) {unknown!r}; valid options: {list(self.safeguard_profile_options)}"
        )

        name = self._open_security_component(name)
        self.toggle_switch_on(self.safeguard_enable_by_default, "Enable Safe Guard by Default")
        self.expect_visible(self.safeguard_pin_input, "Safe Guard PIN input")
        self.fill(self.safeguard_pin_input, pin, "Safe Guard PIN")
        expect(self.safeguard_pin_input).to_have_value(pin, timeout=5000)

        if pin_timeout is not None:
            self.expect_visible(self.safeguard_pin_timeout_slider, "Application PIN Timeout slider")
            self.safeguard_pin_timeout_slider.fill(str(pin_timeout))
            expect(self.safeguard_pin_timeout_slider).to_have_value(str(pin_timeout), timeout=5000)

        self.expect_visible(self.safeguard_profile_heading, "Safe Guard Profile heading")
        for label in labels:
            checkbox = self.safeguard_profile_options[label]
            self.check_if_unchecked(checkbox, f"Safe Guard '{label}'")
            expect(checkbox.locator("span[class*='_checked_']")).to_have_count(1, timeout=5000)

        self.screenshot("safeguard_profile_option_enabled")
        self._save_and_reopen_security_component(name, "Safe Guard profile restriction(s)")

        expect(self.safeguard_pin_input).to_have_value(pin, timeout=5000)
        if pin_timeout is not None:
            expect(self.safeguard_pin_timeout_slider).to_have_value(str(pin_timeout), timeout=5000)
        for label in labels:
            checkbox = self.safeguard_profile_options[label]
            expect(checkbox.locator("span[class*='_checked_']")).to_have_count(1, timeout=5000)
        self.screenshot("safeguard_profile_option_persisted")
        return name, labels

    def enable_factory_reset_with_pin(
        self,
        name: str | None = None,
        pin: str = "1234",
        enable_pin_protection: bool = True,
    ) -> str:
        """Open Security component `name`, enable Factory Reset (and PIN protection if requested), Update, and verify."""
        name = self._open_security_component(name)
        self.expect_visible(self.factory_reset_section, "Factory Reset Settings section")
        self.toggle_switch_on(self.factory_reset_enable, "Enable Factory Reset")

        self.expect_visible(self.factory_reset_enable_pin, "Enable PIN protection for factory reset")
        if enable_pin_protection:
            if self.factory_reset_enable_pin.locator("[role='switch']").count() > 0:
                self.toggle_switch_on(self.factory_reset_enable_pin, "Enable PIN protection for factory reset")
            else:
                self.check_if_unchecked(self.factory_reset_enable_pin, "Enable PIN protection for factory reset")
            self.expect_visible(self.factory_reset_pin_input, "Factory Reset PIN input")
            self.fill(self.factory_reset_pin_input, pin, "Factory Reset PIN")
            expect(self.factory_reset_pin_input).to_have_value(pin, timeout=5000)

        self.screenshot("factory_reset_configured")
        self.click(self.update_button, "Update button")
        self.page.wait_for_timeout(1000)
        if self.form_error_banner.count() > 0 and self.form_error_banner.first.is_visible():
            raise AssertionError(f"Failed to save Factory Reset settings: {self.form_error_banner.first.inner_text()}")
        self.expect_visible(self.heading, "Policy Components heading after Update")

        self._open_security_component(name)
        self.expect_visible(self.factory_reset_section, "Factory Reset Settings section")
        expect(self.factory_reset_enable.locator("[role='switch']")).to_have_attribute(
            "aria-checked", "true", timeout=5000
        )
        if enable_pin_protection:
            if self.factory_reset_enable_pin.locator("[role='switch']").count() > 0:
                expect(self.factory_reset_enable_pin.locator("[role='switch']")).to_have_attribute(
                    "aria-checked", "true", timeout=5000
                )
            else:
                expect(self.factory_reset_enable_pin.locator("span[class*='_checked_']")).to_have_count(1, timeout=5000)
            expect(self.factory_reset_pin_input).to_have_value(pin, timeout=5000)
        self.screenshot("factory_reset_persisted")
        return name

    def set_random_safeguard_pin_timeout(
        self,
        name: str | None = None,
        pin: str = "1234",
    ) -> tuple[str, int]:
        """Open Security component `name`, set Safe Guard ON with `pin` and a random Application PIN Timeout, Update, and verify."""
        name = self._open_security_component(name)
        self.expect_visible(self.safeguard_section, "Safe Guard Settings section")
        self.toggle_switch_on(self.safeguard_enable_by_default, "Enable Safe Guard by Default")

        self.expect_visible(self.safeguard_pin_input, "Safe Guard PIN input")
        self.fill(self.safeguard_pin_input, pin, "Safe Guard PIN")
        expect(self.safeguard_pin_input).to_have_value(pin, timeout=5000)

        self.expect_visible(self.safeguard_pin_timeout_slider, "Application PIN Timeout slider")
        current_val = self.safeguard_pin_timeout_slider.input_value()
        candidates = [v for v in (5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60) if str(v) != current_val]
        new_timeout = random.choice(candidates)
        self.safeguard_pin_timeout_slider.fill(str(new_timeout))
        expect(self.safeguard_pin_timeout_slider).to_have_value(str(new_timeout), timeout=5000)
        log.info(f"Safe Guard Application PIN Timeout updated: {current_val}s -> {new_timeout}s")

        self.screenshot("safeguard_random_pin_timeout_configured")
        self.click(self.update_button, "Update button")
        self.page.wait_for_timeout(1000)
        if self.form_error_banner.count() > 0 and self.form_error_banner.first.is_visible():
            raise AssertionError(
                f"Failed to save Safe Guard Application PIN Timeout: {self.form_error_banner.first.inner_text()}"
            )
        self.expect_visible(self.heading, "Policy Components heading after Update")

        self._open_security_component(name)
        self.expect_visible(self.safeguard_section, "Safe Guard Settings section")
        expect(self.safeguard_enable_by_default.locator("[role='switch']")).to_have_attribute(
            "aria-checked", "true", timeout=5000
        )
        expect(self.safeguard_pin_input).to_have_value(pin, timeout=5000)
        expect(self.safeguard_pin_timeout_slider).to_have_value(str(new_timeout), timeout=5000)
        self.screenshot("safeguard_random_pin_timeout_persisted")
        return name, new_timeout

    def disable_safeguard_default_and_save(
        self,
        name: str | None = None,
    ) -> tuple[str, bool]:
        """Open Security component `name`, fail if Safe Guard is ON (ask to turn OFF), else confirm OFF & Update."""
        name = self._open_security_component(name)
        self.expect_visible(self.safeguard_section, "Safe Guard Settings section")
        switch = self.safeguard_enable_by_default.locator("[role='switch']")
        expect(switch).to_be_visible(timeout=self.timeout)
        is_on = switch.get_attribute("aria-checked") == "true"
        assert not is_on, (
            f"Safe Guard is ON in component '{name}' — please turn it OFF."
        )

        self.screenshot("safeguard_disabled_configured")
        self._save_and_reopen_security_component(name, "Safe Guard disabled", verify_safeguard=False)

        expect(self.safeguard_enable_by_default.locator("[role='switch']")).to_have_attribute(
            "aria-checked", "false", timeout=5000
        )
        self.screenshot("safeguard_disabled_persisted")
        return name, is_on

    def _save_and_reopen_security_component(
        self,
        name: str,
        context: str,
        verify_safeguard: bool = True,
    ) -> None:
        """Click Update, assert no error banner, reopen Security component `name`, and verify Safe Guard if requested."""
        self.click(self.update_button, "Update button")
        self.page.wait_for_timeout(1000)
        if self.form_error_banner.count() > 0 and self.form_error_banner.first.is_visible():
            raise AssertionError(f"Failed to save {context}: {self.form_error_banner.first.inner_text()}")
        self.expect_visible(self.heading, "Policy Components heading after Update")
        self._open_security_component(name)
        if verify_safeguard:
            expect(self.safeguard_enable_by_default.locator("[role='switch']")).to_have_attribute(
                "aria-checked", "true", timeout=5000
            )

    def set_random_safeguard_pin(
        self,
        name: str | None = None,
    ) -> tuple[str, str, str]:
        """Generate a random 4-digit Safe Guard PIN, enable user PIN/Profile changes, save, and verify persistence."""
        name = self._open_security_component(name)
        self.toggle_switch_on(self.safeguard_enable_by_default, "Enable Safe Guard by Default")

        self.expect_visible(self.safeguard_pin_input, "Safe Guard PIN input")
        current_pin = (self.safeguard_pin_input.input_value() or "").strip()
        new_pin = current_pin
        while new_pin == current_pin:
            new_pin = f"{random.randint(1000, 9999)}"

        self.fill(self.safeguard_pin_input, new_pin, "Safe Guard PIN")
        expect(self.safeguard_pin_input).to_have_value(new_pin, timeout=5000)
        log.info(f"Safe Guard PIN updated randomly: {current_pin!r} -> {new_pin!r}")

        self.expect_visible(self.safeguard_profile_heading, "Safe Guard Profile heading")
        self.check_if_unchecked(self.safeguard_allow_user_to_change_pin, "Safe Guard 'Allow User to Change the PIN'")
        self.check_if_unchecked(
            self.safeguard_allow_user_to_change_profile,
            "Safe Guard 'Allow User to Change the Profile'",
        )

        self.screenshot("safeguard_random_pin_configured")
        self._save_and_reopen_security_component(name, "Safe Guard random PIN")

        expect(self.safeguard_pin_input).to_have_value(new_pin, timeout=5000)
        expect(self.safeguard_allow_user_to_change_pin.locator("span[class*='_checked_']")).to_have_count(1, timeout=5000)
        expect(self.safeguard_allow_user_to_change_profile.locator("span[class*='_checked_']")).to_have_count(
            1, timeout=5000
        )
        timeout_sec = (self.safeguard_pin_timeout_slider.input_value() or "0").strip()
        self.screenshot("safeguard_random_pin_persisted")
        return name, new_pin, timeout_sec

    def _expand_and_locate_app_safeguard(
        self,
        app_package: str = "org.codeaurora.dialer",
        app_label: str = "Phone",
    ):
        """Expand Applications accordion, locate `app_package` / `app_label` (or fail), expand its row, and return the Enable Safe Guard checkbox."""
        if not self.applications_table_wrapper.is_visible():
            self.expect_visible(self.applications_accordion_header, "Applications accordion header")
            self.click(self.applications_accordion_header, "Applications accordion header")
            self.expect_visible(self.applications_table_wrapper, "Applications table")

        self.expect_visible(self.applications_table_search, "Applications table search input")
        row = self.applications_table_wrapper.locator(f"table tbody tr:has-text('{app_package}')").first
        for query in (app_package, app_label):
            self.fill(self.applications_table_search, query, f"Applications search ({query})")
            self.page.wait_for_timeout(500)
            row = self.applications_table_wrapper.locator(f"table tbody tr:has-text('{app_package}')").first
            if row.count() > 0 and row.is_visible():
                break
            row = self.applications_table_wrapper.locator(f"table tbody tr:has-text('{app_label}')").first
            if row.count() > 0 and row.is_visible():
                break

        if row.count() == 0 or not row.is_visible():
            raise AssertionError(
                f"Application '{app_label}' ({app_package}) not found in Applications table."
            )

        safeguard_checkbox = self.applications_table_wrapper.locator("[data-testid$='.enableSafeGuard']").first
        if safeguard_checkbox.count() == 0 or not safeguard_checkbox.is_visible():
            self.click(row.locator("td").first, f"Expand row for {app_label} ({app_package})")
            self.expect_visible(safeguard_checkbox, f"{app_label} 'Enable Safe Guard' checkbox")
        return safeguard_checkbox

    def enable_application_safeguard(
        self,
        app_package: str = "org.codeaurora.dialer",
        app_label: str = "Phone",
    ) -> str:
        """On the currently open Applications component edit page, enable Safe Guard for `app_package`, Update, and verify persistence."""
        comp_name = self.page.locator("h1").first.inner_text().strip()
        safeguard_checkbox = self._expand_and_locate_app_safeguard(app_package=app_package, app_label=app_label)
        self.check_if_unchecked(safeguard_checkbox, f"{app_label} ({app_package}) 'Enable Safe Guard'")
        expect(safeguard_checkbox.locator("span[class*='_checked_']")).to_have_count(1, timeout=5000)

        self.screenshot("app_safeguard_enabled")
        self.click(self.update_button, "Update button")
        self.page.wait_for_timeout(1000)
        if self.form_error_banner.count() > 0 and self.form_error_banner.first.is_visible():
            raise AssertionError(
                f"Failed to save Applications component '{comp_name}': {self.form_error_banner.first.inner_text()}"
            )
        self.expect_visible(self.heading, "Policy Components heading after Update")

        self.search_security_component_name(comp_name)
        self.open_component_for_configuration(comp_name)
        persisted_checkbox = self._expand_and_locate_app_safeguard(app_package=app_package, app_label=app_label)
        expect(persisted_checkbox.locator("span[class*='_checked_']")).to_have_count(1, timeout=5000)
        self.screenshot("app_safeguard_persisted")
        return comp_name

    def verify_applications_listed_with_page_size(
        self,
        expected_apps: list[str] | None = None,
        page_size: str = "200",
    ) -> tuple[str, dict[str, str], int]:
        """Expand Applications accordion, set Page Size to `page_size` (200), and verify `expected_apps` appear."""
        targets = expected_apps or ["NEXA SCOUT", "Settings"]
        comp_name = self.page.locator("h1").first.inner_text().strip()
        if not self.applications_table_wrapper.is_visible():
            self.expect_visible(self.applications_accordion_header, "Applications accordion header")
            self.click(self.applications_accordion_header, "Applications accordion header")
            self.expect_visible(self.applications_table_wrapper, "Applications table")

        page_size_trigger = self.applications_table_wrapper.locator(
            "div[class*='_columnsSelectAndPagination_'] span[class*='_selectedLabel_']"
        ).first
        self.expect_visible(page_size_trigger, "Applications table Page Size dropdown")
        if page_size_trigger.is_visible():
            self.click(page_size_trigger, f"Applications Page Size dropdown (set {page_size})")
            option = self.page.locator(
                f"//span[normalize-space()='{page_size}'] | //div[normalize-space()='{page_size}']"
            ).last
            option.wait_for(state="visible", timeout=5000)
            self.click(option, f"Applications Page Size '{page_size}'")
            self.page.wait_for_timeout(800)

        rows = self.applications_table_wrapper.locator("table tbody tr")
        row_count = rows.count()
        assert row_count > 0, f"No application rows rendered in '{comp_name}' Applications table."
        row_texts = [" ".join(rows.nth(i).inner_text().split()) for i in range(row_count)]
        self.screenshot("safeguard_applications_page_size_200")

        alias_map = {
            "nexa scout": ("nexa scout", "sonim scout", "com.sonim.scout"),
            "settings": ("settings", "com.android.settings"),
        }
        matched: dict[str, str] = {}
        missing: list[str] = []
        for app in targets:
            candidates = alias_map.get(app.strip().casefold(), (app.strip().casefold(),))
            hit = next(
                (
                    text
                    for text in row_texts
                    if any(re.search(rf"(?<![\w.]){re.escape(cand)}(?![\w.])", text.casefold()) for cand in candidates)
                ),
                None,
            )
            if hit:
                matched[app] = hit
            else:
                missing.append(app)

        assert not missing, (
            f"{missing} not found in Applications table of '{comp_name}' "
            f"(page_size={page_size}, rows={row_count}, available={row_texts})"
        )
        return comp_name, matched, row_count

    def configure_and_update_stealth_mode(
        self,
        name: str | None = None,
        brightness_level: str | None = None,
        media_volume: str | None = None,
    ) -> tuple[str, dict[str, str]]:
        """Open Security component `name`, enable Stealth Mode, apply profile changes, Update, and verify persistence."""
        name = self._open_security_component(name)
        self.expect_visible(self.stealth_mode_section, "Stealth Mode section")
        self.toggle_switch_on(self.stealth_enable_by_default, "Enable Stealth Mode by Default")
        self.toggle_switch_off(self.stealth_enable_display_off, "Enable Display Off")

        self.expect_visible(self.stealth_brightness_level, "Stealth Mode Brightness Level slider")
        current_brightness = (self.stealth_brightness_level.input_value() or "50").strip()
        target_brightness = (
            brightness_level.strip()
            if brightness_level
            else str(random.choice([v for v in (10, 20, 30, 40, 50, 60, 70, 80, 90) if str(v) != current_brightness]))
        )
        self.stealth_brightness_level.fill(target_brightness)
        expect(self.stealth_brightness_level).to_have_value(target_brightness, timeout=5000)

        self.expect_visible(self.stealth_media_volume, "Stealth Mode Media Volume slider")
        current_media = (self.stealth_media_volume.input_value() or "0").strip()
        target_media = (
            media_volume.strip()
            if media_volume
            else str(random.choice([v for v in (0, 10, 20, 30) if str(v) != current_media]))
        )
        self.stealth_media_volume.fill(target_media)
        expect(self.stealth_media_volume).to_have_value(target_media, timeout=5000)

        self.toggle_switch_on(self.stealth_vibration_for_calls, "Enable Vibration for Calls")
        self.toggle_switch_on(self.stealth_vibrate_on_toggle, "Enable Vibrate On Stealth Mode Toggle")
        self.check_if_unchecked(
            self.stealth_allow_user_to_change,
            "Stealth Mode 'Allow user to change profile and lock settings'",
        )
        log.info(
            f"Stealth Mode updated on {name!r}: Brightness {current_brightness}->{target_brightness}, "
            f"MediaVolume {current_media}->{target_media}"
        )

        self.screenshot("stealth_mode_configured")
        self._save_and_reopen_security_component(name, "Stealth Mode settings", verify_safeguard=False)

        self.expect_visible(self.stealth_mode_section, "Stealth Mode section")
        expect(self.stealth_enable_by_default.locator("[role='switch']")).to_have_attribute(
            "aria-checked", "true", timeout=5000
        )
        expect(self.stealth_brightness_level).to_have_value(target_brightness, timeout=5000)
        expect(self.stealth_media_volume).to_have_value(target_media, timeout=5000)
        expect(self.stealth_vibration_for_calls.locator("[role='switch']")).to_have_attribute(
            "aria-checked", "true", timeout=5000
        )
        expect(self.stealth_vibrate_on_toggle.locator("[role='switch']")).to_have_attribute(
            "aria-checked", "true", timeout=5000
        )
        expect(self.stealth_allow_user_to_change.locator("span[class*='_checked_']")).to_have_count(1, timeout=5000)
        self.screenshot("stealth_mode_persisted")
        return name, {
            "brightness": target_brightness,
            "media_volume": target_media,
            "vibration_for_calls": "ON",
            "vibrate_on_toggle": "ON",
            "allow_user_change": "ON",
        }

    def _set_stealth_slider_value(
        self,
        slider,
        label: str,
        candidates: tuple[int, ...],
        override: str | None = None,
    ) -> str:
        """Set a Stealth Mode range slider to `override` or a random value in `candidates` != current value."""
        self.expect_visible(slider, label)
        current_val = (slider.input_value() or "0").strip()
        target_val = (
            override.strip()
            if override
            else str(random.choice([v for v in candidates if str(v) != current_val]))
        )
        slider.fill(target_val)
        expect(slider).to_have_value(target_val, timeout=5000)
        log.info(f"{label}: {current_val} -> {target_val}")
        return target_val

    def update_stealth_mode_profile(
        self,
        name: str | None = None,
        slider_overrides: dict[str, str] | None = None,
    ) -> tuple[str, dict[str, str]]:
        """Update Stealth Mode Profile sliders & switches on Security component `name`, save, and verify persistence."""
        overrides = slider_overrides or {}
        name = self._open_security_component(name)
        self.expect_visible(self.stealth_mode_section, "Stealth Mode section")
        self.toggle_switch_on(self.stealth_enable_by_default, "Enable Stealth Mode by Default")
        self.toggle_switch_off(self.stealth_enable_display_off, "Enable Display Off")

        slider_specs = (
            ("media_volume", self.stealth_media_volume, "Media Volume", (0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100)),
            ("alarm_volume", self.stealth_alarm_volume, "Alarm Volume", (0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100)),
            ("ring_volume", self.stealth_ring_volume, "Ring Volume", (0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100)),
            (
                "notification_volume",
                self.stealth_notification_volume,
                "Notification Volume",
                (0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100),
            ),
            ("brightness", self.stealth_brightness_level, "Brightness Level", (10, 20, 30, 40, 50, 60, 70, 80, 90)),
        )
        results: dict[str, str] = {}
        for key, slider, label, choices in slider_specs:
            results[key] = self._set_stealth_slider_value(slider, label, choices, overrides.get(key))

        switch_specs = (
            ("Enable Vibration for Calls", self.stealth_vibration_for_calls),
            ("Enable LED", self.stealth_led),
            ("Enable Keypad Sounds", self.stealth_keypad_sounds),
            ("Enable Dial Pad Sounds", self.stealth_dialpad_sounds),
            ("Enable Screen Locking Sounds", self.stealth_screen_lock_sounds),
            ("Enable Touch Sounds", self.stealth_touch_sounds),
            ("Enable Vibrate On Tap", self.stealth_vibrate_on_tap),
            ("Enable Vibrate On Stealth Mode Toggle", self.stealth_vibrate_on_toggle),
        )
        expected_states: dict[str, str] = {}
        for label, container in switch_specs:
            switch = container.locator("[role='switch']")
            self.expect_visible(switch, label)
            was_on = switch.get_attribute("aria-checked") == "true"
            if was_on:
                self.toggle_switch_off(container, label)
                expected_states[label] = "false"
            else:
                self.toggle_switch_on(container, label)
                expected_states[label] = "true"
            results[label] = "ON" if expected_states[label] == "true" else "OFF"

        self.check_if_unchecked(
            self.stealth_allow_user_to_change,
            "Stealth Mode 'Allow user to change profile and lock settings'",
        )

        self.screenshot("stealth_mode_profile_updated")
        self._save_and_reopen_security_component(name, "Stealth Mode Profile settings", verify_safeguard=False)

        self.expect_visible(self.stealth_mode_section, "Stealth Mode section")
        expect(self.stealth_enable_by_default.locator("[role='switch']")).to_have_attribute(
            "aria-checked", "true", timeout=5000
        )
        for key, slider, _label, _choices in slider_specs:
            expect(slider).to_have_value(results[key], timeout=5000)
        for label, container in switch_specs:
            expect(container.locator("[role='switch']")).to_have_attribute(
                "aria-checked", expected_states[label], timeout=5000
            )
        expect(self.stealth_allow_user_to_change.locator("span[class*='_checked_']")).to_have_count(1, timeout=5000)
        self.screenshot("stealth_mode_profile_persisted")
        return name, results

    def enable_locked_stealth_mode(self, name: str | None = None) -> str:
        """Open Security component `name`, enable Safe Guard + Stealth Mode + Lock Stealth Mode, Update, and verify."""
        name = self._open_security_component(name)
        self.expect_visible(self.safeguard_section, "Safe Guard Settings section")
        self.toggle_switch_on(self.safeguard_enable_by_default, "Enable Safe Guard by Default")

        self.expect_visible(self.stealth_mode_section, "Stealth Mode section")
        self.toggle_switch_on(self.stealth_enable_by_default, "Enable Stealth Mode by Default")
        self.toggle_switch_on(self.stealth_lock, "Lock Stealth Mode")

        self.screenshot("stealth_mode_locked_configured")
        self._save_and_reopen_security_component(name, "Locked Stealth Mode settings", verify_safeguard=True)

        self.expect_visible(self.stealth_mode_section, "Stealth Mode section")
        expect(self.stealth_enable_by_default.locator("[role='switch']")).to_have_attribute(
            "aria-checked", "true", timeout=5000
        )
        expect(self.stealth_lock.locator("[role='switch']")).to_have_attribute(
            "aria-checked", "true", timeout=5000
        )
        self.screenshot("stealth_mode_locked_persisted")
        return name

    def _get_dropdown_options(self, wrapper: Locator, label: str) -> list[str]:
        """Open a custom `_dropdown_` control, read all visible option labels, and close it cleanly."""
        trigger = wrapper.locator("div[class*='_dropdown_']").first
        trigger.scroll_into_view_if_needed()
        self.expect_visible(trigger, f"{label} dropdown")
        trigger.click()
        popover = self.page.locator("div[class*='_dropdownOptions_']").last
        popover.wait_for(state="visible", timeout=self.timeout)
        option_els = popover.locator("div[class*='_option_']")
        count = option_els.count()
        assert count > 0, f"No options found in '{label}' dropdown."
        options = [option_els.nth(i).inner_text().strip() for i in range(count)]
        # Close popover by re-clicking the currently selected option (or trigger)
        selected_opt = popover.locator("div[class*='_selected_']").first
        if selected_opt.count() > 0:
            selected_opt.click()
        else:
            option_els.first.click()
        popover.wait_for(state="hidden", timeout=self.timeout)
        return options

    def _select_custom_dropdown_option(self, wrapper: Locator, label: str, option_text: str) -> str:
        """Open a custom `_dropdown_` control, verify `option_text` is accessible, select it, and verify label."""
        trigger = wrapper.locator("div[class*='_dropdown_']").first
        trigger.scroll_into_view_if_needed()
        trigger.click()
        popover = self.page.locator("div[class*='_dropdownOptions_']").last
        popover.wait_for(state="visible", timeout=self.timeout)
        option_el = popover.locator("div[class*='_option_']").filter(has_text=re.compile(f"^{re.escape(option_text)}$")).first
        self.expect_visible(option_el, f"{label} option '{option_text}'")
        option_el.click()
        popover.wait_for(state="hidden", timeout=self.timeout)
        selected_label = wrapper.locator("span[class*='_selectedLabel_']").first
        expect(selected_label).to_have_text(option_text, timeout=5000)
        log.info("%s -> selected '%s'", label, option_text)
        return option_text

    def verify_and_select_incoming_call_screening_options(
        self,
        name: str | None = None,
    ) -> tuple[str, dict[str, object]]:
        """
        TC-71 (Web): Open target Security component (without deleting it), expand
        `Call and Message Screening`, ensure `Screen Incoming Calls` is enabled, verify and
        select every option under `Voicemail Settings Rules` and `Incoming Call Restrictions`
        (plus conditional `Upload Incoming Call List*` controls for list-based restrictions),
        save via Update, and verify persistence on reopen.
        """
        name = self._open_security_component(name)
        self.call_screening_section.scroll_into_view_if_needed()
        self.expect_visible(self.call_screening_section, "Call and Message Screening section")

        if not self.call_screening_incoming_switch.is_visible():
            self.click(self.call_screening_section_header, "Call and Message Screening header")

        self.call_screening_incoming_switch.scroll_into_view_if_needed()
        self.expect_visible(self.call_screening_incoming_switch, "Screen Incoming Calls switch")
        self.toggle_switch_on(self.call_screening_incoming_switch, "Screen Incoming Calls")

        self.expect_visible(self.call_screening_incoming_voicemail, "Voicemail Settings Rules field")
        self.expect_visible(self.call_screening_incoming_restriction, "Incoming Call Restrictions field")

        # 1. Inspect and cycle through every Voicemail Settings Rules option
        initial_vm = (
            self.call_screening_incoming_voicemail.locator("span[class*='_selectedLabel_']").first.inner_text().strip()
        )
        vm_options = self._get_dropdown_options(self.call_screening_incoming_voicemail, "Voicemail Settings Rules")
        for opt in vm_options:
            self._select_custom_dropdown_option(self.call_screening_incoming_voicemail, "Voicemail Settings Rules", opt)

        # Pick an alternate valid Voicemail option (or restore/keep valid) so Update persists cleanly
        saved_vm = next((o for o in vm_options if o != initial_vm), initial_vm)
        self._select_custom_dropdown_option(self.call_screening_incoming_voicemail, "Voicemail Settings Rules", saved_vm)

        # 2. Inspect and cycle through every Incoming Call Restrictions option + conditional upload controls
        rc_options = self._get_dropdown_options(self.call_screening_incoming_restriction, "Incoming Call Restrictions")
        conditional_controls_verified: dict[str, list[str]] = {}
        for opt in rc_options:
            self._select_custom_dropdown_option(self.call_screening_incoming_restriction, "Incoming Call Restrictions", opt)
            if "list" in opt.lower():
                upload_label = self.call_screening_incoming_section.get_by_text("Upload Incoming Call List").first
                select_files = self.call_screening_incoming_section.get_by_text("Select Files").first
                download_sample = self.call_screening_incoming_section.get_by_role(
                    "button", name="Download sample template"
                ).first
                self.expect_visible(upload_label, f"Upload Incoming Call List label ({opt})")
                self.expect_visible(select_files, f"Select Files control ({opt})")
                self.expect_visible(download_sample, f"Download sample template button ({opt})")
                conditional_controls_verified[opt] = [
                    "Upload Incoming Call List*",
                    "Select Files",
                    "Download sample template",
                ]

        # Select non-file-required option so Update saves cleanly without missing CSV attachment
        saved_rc = next((o for o in rc_options if "contacts" in o.lower()), rc_options[0])
        self._select_custom_dropdown_option(
            self.call_screening_incoming_restriction, "Incoming Call Restrictions", saved_rc
        )

        self.screenshot("call_screening_incoming_options_verified")
        self._save_and_reopen_security_component(name, "Call Screening Incoming Calls", verify_safeguard=False)

        self.call_screening_incoming_switch.scroll_into_view_if_needed()
        expect(self.call_screening_incoming_switch.locator("[role='switch']")).to_have_attribute(
            "aria-checked", "true", timeout=5000
        )
        expect(self.call_screening_incoming_voicemail.locator("span[class*='_selectedLabel_']").first).to_have_text(
            saved_vm, timeout=5000
        )
        expect(self.call_screening_incoming_restriction.locator("span[class*='_selectedLabel_']").first).to_have_text(
            saved_rc, timeout=5000
        )
        self.screenshot("call_screening_incoming_options_persisted")
        return name, {
            "voicemail_options": vm_options,
            "restriction_options": rc_options,
            "conditional_controls": conditional_controls_verified,
            "saved_voicemail": saved_vm,
            "saved_restriction": saved_rc,
        }

    def verify_incoming_call_restriction_rule_options(
        self,
        name: str | None = None,
        expected_options: tuple[str, ...] = (
            "Allow calls only from contacts",
            "Block call list",
            "Allow call list",
        ),
    ) -> tuple[str, list[str]]:
        """
        Open target Security component (without deleting it), navigate to
        `Call and Message Screening` -> `Screen Incoming Calls` -> `Incoming Call Restrictions`,
        click the dropdown trigger, capture all options in the popup, and assert the three
        expected restriction rules are offered.
        """
        name = self._open_security_component(name)
        self.call_screening_section.scroll_into_view_if_needed()
        self.expect_visible(self.call_screening_section, "Call and Message Screening section")

        if not self.call_screening_incoming_switch.is_visible():
            self.click(self.call_screening_section_header, "Call and Message Screening header")

        if not self.call_screening_incoming_restriction.is_visible():
            self.toggle_switch_on(self.call_screening_incoming_switch, "Screen Incoming Calls")

        self.call_screening_incoming_restriction.scroll_into_view_if_needed()
        self.expect_visible(self.call_screening_incoming_restriction, "Incoming Call Restrictions field")

        trigger_span = self.call_screening_incoming_restriction.locator(
            "div[class*='_dropdown_'] span[class*='_selectedLabel_']"
        ).first
        trigger_span.scroll_into_view_if_needed()
        self.expect_visible(trigger_span, "Incoming Call Restrictions rule selector")
        trigger_span.click()

        popover = self.page.locator("div[class*='_dropdownOptions_']").last
        popover.wait_for(state="visible", timeout=self.timeout)
        option_els = popover.locator("div[class*='_option_']")
        count = option_els.count()
        found_options: list[str] = []
        for idx in range(count):
            opt_el = option_els.nth(idx)
            self.expect_visible(opt_el, f"Incoming Call Restrictions popup option #{idx + 1}")
            found_options.append(opt_el.inner_text().strip())

        self.screenshot("call_screening_restriction_rules_popup")

        # Close popup cleanly by clicking the currently highlighted/first option
        selected_opt = popover.locator("div[class*='_selected_']").first
        if selected_opt.count() > 0:
            selected_opt.click()
        else:
            option_els.first.click()
        popover.wait_for(state="hidden", timeout=self.timeout)

        missing = [opt for opt in expected_options if opt not in found_options]
        assert not missing, (
            f"Incoming Call Restrictions popup missing expected options {missing}; found={found_options}"
        )
        assert len(found_options) == len(expected_options), (
            f"Expected {len(expected_options)} rule options {list(expected_options)}, got {found_options}"
        )
        log.info("Verified Incoming Call Restrictions popup options on '%s': %s", name, found_options)
        return name, found_options

    def _expand_call_screening_incoming(self) -> None:
        """Scroll to `Call and Message Screening`, expand it if collapsed, and reveal `Screen Incoming Calls`."""
        self.call_screening_section.scroll_into_view_if_needed()
        self.expect_visible(self.call_screening_section, "Call and Message Screening section")
        if not self.call_screening_incoming_switch.is_visible():
            self.click(self.call_screening_section_header, "Call and Message Screening header")
        self.call_screening_incoming_switch.scroll_into_view_if_needed()
        self.expect_visible(self.call_screening_incoming_switch, "Screen Incoming Calls switch")

    def verify_default_incoming_call_restriction(
        self,
        expected_default: str = "Allow calls only from contacts",
    ) -> str:
        """
        On a newly created Security component edit page, open `Call and Message Screening`,
        enable `Screen Incoming Calls`, and verify that `Incoming Call Restrictions` defaults
        to `'Allow calls only from contacts'`.
        """
        self._expand_call_screening_incoming()
        self.toggle_switch_on(self.call_screening_incoming_switch, "Screen Incoming Calls")
        self.call_screening_incoming_restriction.scroll_into_view_if_needed()
        self.expect_visible(self.call_screening_incoming_restriction, "Incoming Call Restrictions field")

        selected_label = self.call_screening_incoming_restriction.locator("span[class*='_selectedLabel_']").first
        self.expect_visible(selected_label, "Default Incoming Call Restrictions value")
        actual_default = selected_label.inner_text().strip()
        self.screenshot("call_screening_default_incoming_restriction")
        assert actual_default == expected_default, (
            f"Expected default Incoming Call Restrictions rule to be {expected_default!r}, got {actual_default!r}"
        )
        log.info("Verified default Incoming Call Restrictions rule is '%s'.", actual_default)
        return actual_default

    def verify_outgoing_calls_toggle_and_options(
        self,
        name: str | None = None,
    ) -> tuple[str, dict[str, object]]:
        """
        TC-75 (Web): Open target Security component (without deleting it), expand
        `Call and Message Screening` -> `Screen Outgoing Calls`, verify enabling and
        disabling the `Screen Outgoing Calls` switch (including hiding/showing
        `Outgoing Call Restrictions`), verify every option in `Outgoing Call Restrictions`
        is accessible (`Allow calls only from contacts`, `Block call list`, `Allow call list`)
        plus conditional `Upload Outgoing Call List*` controls, and restore initial switch state.
        """
        name = self._open_security_component(name)
        self.call_screening_section.scroll_into_view_if_needed()
        self.expect_visible(self.call_screening_section, "Call and Message Screening section")
        if not self.call_screening_outgoing_section.is_visible():
            self.click(self.call_screening_section_header, "Call and Message Screening header")

        self.call_screening_outgoing_section.scroll_into_view_if_needed()
        self.expect_visible(self.call_screening_outgoing_section, "Screen Outgoing Calls section")
        if not self.call_screening_outgoing_switch.is_visible():
            self.click(self.call_screening_outgoing_section_header, "Screen Outgoing Calls header")

        self.call_screening_outgoing_switch.scroll_into_view_if_needed()
        self.expect_visible(self.call_screening_outgoing_switch, "Screen Outgoing Calls switch")
        switch_role = self.call_screening_outgoing_switch.locator("[role='switch']")
        initial_enabled = switch_role.get_attribute("aria-checked") == "true"

        # 1. Verify disable
        self.toggle_switch_off(self.call_screening_outgoing_switch, "Screen Outgoing Calls")
        expect(switch_role).to_have_attribute("aria-checked", "false", timeout=5000)
        expect(self.call_screening_outgoing_restriction).not_to_be_visible(timeout=5000)

        # 2. Verify enable
        self.toggle_switch_on(self.call_screening_outgoing_switch, "Screen Outgoing Calls")
        expect(switch_role).to_have_attribute("aria-checked", "true", timeout=5000)
        self.call_screening_outgoing_restriction.scroll_into_view_if_needed()
        self.expect_visible(self.call_screening_outgoing_restriction, "Outgoing Call Restrictions field")

        # 3. Verify all Outgoing Call Restrictions options are accessible
        rc_options = self._get_dropdown_options(self.call_screening_outgoing_restriction, "Outgoing Call Restrictions")
        conditional_controls_verified: dict[str, list[str]] = {}
        for opt in rc_options:
            self._select_custom_dropdown_option(
                self.call_screening_outgoing_restriction, "Outgoing Call Restrictions", opt
            )
            if "list" in opt.lower():
                upload_label = self.call_screening_outgoing_section.get_by_text("Upload Outgoing Call List").first
                select_files = self.call_screening_outgoing_section.get_by_text("Select Files").first
                download_sample = self.call_screening_outgoing_section.get_by_role(
                    "button", name="Download sample template"
                ).first
                self.expect_visible(upload_label, f"Upload Outgoing Call List label ({opt})")
                self.expect_visible(select_files, f"Select Files control ({opt})")
                self.expect_visible(download_sample, f"Download sample template button ({opt})")
                conditional_controls_verified[opt] = [
                    "Upload Outgoing Call List*",
                    "Select Files",
                    "Download sample template",
                ]

        restored_rc = next((o for o in rc_options if "contacts" in o.lower()), rc_options[0])
        self._select_custom_dropdown_option(
            self.call_screening_outgoing_restriction, "Outgoing Call Restrictions", restored_rc
        )
        self.screenshot("call_screening_outgoing_toggle_and_options")

        if not initial_enabled:
            self.toggle_switch_off(self.call_screening_outgoing_switch, "Screen Outgoing Calls (restore OFF)")
            expect(switch_role).to_have_attribute("aria-checked", "false", timeout=5000)

        return name, {
            "initial_enabled": initial_enabled,
            "disable_verified": True,
            "enable_verified": True,
            "restriction_options": rc_options,
            "conditional_controls": conditional_controls_verified,
        }

    def configure_outgoing_call_allow_contacts_only(
        self,
        name: str | None = None,
        rule_text: str = "Allow calls only from contacts",
    ) -> tuple[str, str]:
        """
        Open target Security component (without deleting it), expand `Call and Message Screening` ->
        `Screen Outgoing Calls`, enable `Screen Outgoing Calls`, select `'Allow calls only from contacts'`
        under `Outgoing Call Restrictions`, click Update, reopen, and verify persistence so user can
        manually verify automatic rejection of non-contact outgoing calls on the device.
        """
        name = self._open_security_component(name)
        self.call_screening_section.scroll_into_view_if_needed()
        self.expect_visible(self.call_screening_section, "Call and Message Screening section")
        if not self.call_screening_outgoing_section.is_visible():
            self.click(self.call_screening_section_header, "Call and Message Screening header")

        self.call_screening_outgoing_section.scroll_into_view_if_needed()
        self.expect_visible(self.call_screening_outgoing_section, "Screen Outgoing Calls section")
        if not self.call_screening_outgoing_switch.is_visible():
            self.click(self.call_screening_outgoing_section_header, "Screen Outgoing Calls header")

        self.call_screening_outgoing_switch.scroll_into_view_if_needed()
        self.expect_visible(self.call_screening_outgoing_switch, "Screen Outgoing Calls switch")
        self.toggle_switch_on(self.call_screening_outgoing_switch, "Screen Outgoing Calls")

        self.call_screening_outgoing_restriction.scroll_into_view_if_needed()
        self.expect_visible(self.call_screening_outgoing_restriction, "Outgoing Call Restrictions field")

        # If Update stays disabled when already on the target rule, briefly pick an alternate option first
        if not self.update_button.is_enabled():
            opts = self._get_dropdown_options(self.call_screening_outgoing_restriction, "Outgoing Call Restrictions")
            alt = next((o for o in opts if o != rule_text), None)
            if alt:
                self._select_custom_dropdown_option(
                    self.call_screening_outgoing_restriction, "Outgoing Call Restrictions", alt
                )

        selected_rule = self._select_custom_dropdown_option(
            self.call_screening_outgoing_restriction, "Outgoing Call Restrictions", rule_text
        )
        self.screenshot("call_screening_outgoing_allow_contacts_configured")
        self._save_and_reopen_security_component(
            name, "Outgoing Call Screening Contacts Only", verify_safeguard=False
        )

        self.call_screening_section.scroll_into_view_if_needed()
        if not self.call_screening_outgoing_switch.is_visible():
            if not self.call_screening_outgoing_section.is_visible():
                self.click(self.call_screening_section_header, "Call and Message Screening header")
            if not self.call_screening_outgoing_switch.is_visible():
                self.click(self.call_screening_outgoing_section_header, "Screen Outgoing Calls header")

        expect(self.call_screening_outgoing_switch.locator("[role='switch']")).to_have_attribute(
            "aria-checked", "true", timeout=5000
        )
        expect(self.call_screening_outgoing_restriction.locator("span[class*='_selectedLabel_']").first).to_have_text(
            selected_rule, timeout=5000
        )
        self.screenshot("call_screening_outgoing_allow_contacts_persisted")
        log.info("Configured and saved Outgoing Call Restrictions='%s' on '%s'.", selected_rule, name)
        return name, selected_rule

    # def disable_usb_connection_settings(self) -> None:
    #     self.expect_visible(self.usb_connection_settings, "USB Connection Settings")
    #     self.toggle_switch_off(self.usb_connection_settings, "USB Connection Settings disabled")
    #     self.uncheck_if_checked(self.usb_connection_enable_by_default, "USB Connection Settings change allowed")
   