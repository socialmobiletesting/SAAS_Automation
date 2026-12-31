import os
import random
import re

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import expect

from config import settings
from pages.base_page import log


class KioskComponentMixin:
    @staticmethod
    def _resolve_kiosk_pin(pin: str | None = None) -> str:
        resolved = (
            (pin or "").strip()
            or os.getenv("KIOSK_EXIT_PIN", "").strip()
            or os.getenv("KIOSK_DEFAULT_PIN", "").strip()
            or settings.test_data.kiosk_exit_pin
            or settings.test_data.kiosk_default_pin
        )
        assert resolved, "Set KIOSK_EXIT_PIN or KIOSK_DEFAULT_PIN in .env."
        return resolved

    @staticmethod
    def _resolve_kiosk_apps(whitelisted_apps: tuple[str, ...] | list[str] | None = None) -> list[str]:
        if whitelisted_apps is not None:
            return [app.strip() for app in whitelisted_apps if app.strip()]
        raw = os.getenv("KIOSK_WHITELISTED_APPS", "").strip()
        if raw:
            return [app.strip() for app in raw.split(",") if app.strip()]
        return list(settings.test_data.kiosk_whitelisted_apps)
    def _init_kiosk_locators(self, page) -> None:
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
        self.last_kiosk_exit_pin = ""

    def create_kiosk_component(self, name: str) -> None:
        self._create_component(self.dropdown_kiosk_option, "Kiosk", name)

    def _ensure_kiosk_apps_selected(self, whitelisted_apps: tuple[str, ...] | list[str]) -> bool:
        """Open App Icon Order if collapsed, select any missing `whitelisted_apps`, and return True if any were added."""
        if not self.kiosk_select_apps_dropdown.is_visible():
            self.click(self.kiosk_app_icon_order_header, "App Icon Order accordion")
            self.expect_visible(self.kiosk_select_apps_dropdown, "Select apps dropdown")
        added = False
        for app_name in whitelisted_apps:
            if not self._is_whitelisted_app_listed(app_name):
                self._select_kiosk_app_from_dropdown(app_name)
                added = True
        return added

    def _disable_kiosk_schedule_if_on(self) -> bool:
        """Disable Kiosk Schedule switch if visible and currently ON; return True if toggled OFF."""
        if self.kiosk_schedule_switch.count() > 0:
            switch_el = self.kiosk_schedule_switch.locator("[role='switch']")
            if switch_el.is_visible() and switch_el.get_attribute("aria-checked") == "true":
                self.click(switch_el, "Disable Kiosk Schedule switch")
                expect(switch_el).to_have_attribute("aria-checked", "false", timeout=5000)
                return True
        return False

    def enable_kiosk_mode(
        self,
        whitelisted_apps: tuple[str, ...] | list[str] | None = None,
        pin: str | None = None,
        touch_other_settings: bool = True,
        disable_schedule_if_on: bool = False,
    ) -> None:
        """Ensure Kiosk Mode is ON with `pin` (from arg or `.env`). Skips PIN/Update if already ON with matching PIN."""
        resolved_pin = self._resolve_kiosk_pin(pin)
        resolved_apps = self._resolve_kiosk_apps(whitelisted_apps)
        self.expect_visible(self.kiosk_enable_checkbox, "Enable Kiosk checkbox")
        kiosk_was_off = self.kiosk_enable_checkbox.locator("span[class*='_unchecked_']").count() > 0
        if kiosk_was_off:
            self.check_if_unchecked(self.kiosk_enable_checkbox, "Enable Kiosk")

        schedule_changed = self._disable_kiosk_schedule_if_on() if disable_schedule_if_on else False

        self.expect_visible(self.kiosk_pin_input, "Kiosk Mode Exit PIN input")
        current_pin = self.kiosk_pin_input.input_value().strip()
        needs_pin_update = kiosk_was_off or current_pin != resolved_pin or schedule_changed
        if kiosk_was_off or current_pin != resolved_pin:
            self.fill(self.kiosk_pin_input, resolved_pin, "Kiosk Mode Exit PIN")
        else:
            log.info(f"Kiosk Mode Exit PIN is already '{resolved_pin}' — OK, no change needed.")

        if touch_other_settings:
            self._ensure_kiosk_apps_selected(resolved_apps)

        self.screenshot("kiosk_component_configured")
        if needs_pin_update or (touch_other_settings and self.update_button.is_enabled()):
            self.click(self.update_button, "Update button")
            self.page.wait_for_timeout(1000)

            if self.form_error_banner.count() > 0 and self.form_error_banner.first.is_visible():
                if not touch_other_settings and resolved_apps:
                    self._ensure_kiosk_apps_selected(resolved_apps)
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
        if self.kiosk_pin_input.is_visible():
            self.last_kiosk_exit_pin = self.kiosk_pin_input.input_value().strip()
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

    def open_first_kiosk_component(self) -> str:
        """Find the newest Kiosk-type component in the table, open Configure, and return its name."""
        return self._open_first_component_by_type("kiosk")

    def _verify_kiosk_show_notifications_state(
        self,
        name: str | None = None,
        *,
        expected_enabled: bool = True,
    ) -> str:
        """Open Kiosk component `name` (or latest) and assert Show Notifications matches `expected_enabled`."""
        name = self._open_and_assert_kiosk_enabled(name)
        self.expect_visible(self.kiosk_show_notifications_checkbox, "Show Notifications checkbox")
        state_cls = "_checked_" if expected_enabled else "_unchecked_"
        state_label = "ON/checked" if expected_enabled else "OFF/unchecked"
        try:
            expect(
                self.kiosk_show_notifications_checkbox.locator(f"span[class*='{state_cls}']")
            ).to_have_count(1, timeout=5000)
        except AssertionError as exc:
            self.screenshot(f"kiosk_show_notifications_unexpected_{'on' if not expected_enabled else 'off'}")
            raise AssertionError(
                f"Expected Kiosk 'Show Notifications' to be {state_label} in component '{name}'."
            ) from exc

        self.screenshot(f"kiosk_show_notifications_{'on' if expected_enabled else 'off'}")
        return name

    def verify_kiosk_show_notifications_enabled(self, name: str | None = None) -> str:
        """Open Kiosk component `name` (or the latest Kiosk component) and assert Show Notifications is checked."""
        return self._verify_kiosk_show_notifications_state(name, expected_enabled=True)

    def verify_kiosk_show_notifications_disabled(self, name: str | None = None) -> str:
        """Open Kiosk component `name` (or the latest Kiosk component) and assert Show Notifications is unchecked."""
        return self._verify_kiosk_show_notifications_state(name, expected_enabled=False)

    def _open_and_enable_kiosk_if_off(
        self,
        name: str | None = None,
        pin: str | None = None,
        create_if_missing: bool = False,
    ) -> tuple[str, bool]:
        """Open Kiosk component `name` (creating if missing when requested, or newest Kiosk row) and enable Kiosk if OFF."""
        resolved_pin = self._resolve_kiosk_pin(pin)
        if name:
            self.search_security_component_name(name)
            if create_if_missing:
                comp_row = self.page.locator(f"//tr[.//td[@title='{name}']]").first
                try:
                    comp_row.wait_for(state="visible", timeout=3000)
                except PlaywrightTimeoutError:
                    self.create_kiosk_component(name)
            self.open_component_for_configuration(name)
        else:
            name = self.open_first_kiosk_component()
        self.expect_visible(self.kiosk_enable_checkbox, "Enable Kiosk checkbox")
        if self.kiosk_enable_checkbox.locator("span[class*='_unchecked_']").count() > 0:
            self.check_if_unchecked(self.kiosk_enable_checkbox, "Enable Kiosk")
            self.expect_visible(self.kiosk_pin_input, "Kiosk Mode Exit PIN input")
            if not self.kiosk_pin_input.input_value().strip():
                self.fill(self.kiosk_pin_input, resolved_pin, "Kiosk Mode Exit PIN")
            self.last_kiosk_exit_pin = self.kiosk_pin_input.input_value().strip()
            return name, True
        if self.kiosk_pin_input.is_visible():
            self.last_kiosk_exit_pin = self.kiosk_pin_input.input_value().strip()
        return name, False

    def _set_kiosk_show_notifications(
        self,
        *,
        target_enabled: bool | None,
        name: str | None = None,
        enable_kiosk_if_off: bool = False,
        pin: str | None = None,
        whitelisted_apps: tuple[str, ...] | list[str] = (),
        disable_schedule_if_on: bool = False,
        create_if_missing: bool = False,
        ensure_apps: bool = False,
    ) -> tuple[str, bool]:
        """Open Kiosk component `name`, set Show Notifications (`None` toggles current state), save if changed, and verify."""
        if enable_kiosk_if_off:
            name, kiosk_changed = self._open_and_enable_kiosk_if_off(
                name,
                pin,
                create_if_missing=create_if_missing,
            )
        else:
            name = self._open_and_assert_kiosk_enabled(name)
            kiosk_changed = False

        if ensure_apps and whitelisted_apps and self._ensure_kiosk_apps_selected(whitelisted_apps):
            kiosk_changed = True

        if disable_schedule_if_on and self._disable_kiosk_schedule_if_on():
            kiosk_changed = True

        self.expect_visible(self.kiosk_show_notifications_checkbox, "Show Notifications checkbox")
        was_enabled = self.kiosk_show_notifications_checkbox.locator("span[class*='_checked_']").count() > 0
        desired_enabled = (not was_enabled) if target_enabled is None else target_enabled
        self.last_show_notifications_enabled = desired_enabled
        notif_changed = False

        if desired_enabled and not was_enabled:
            self.check_if_unchecked(self.kiosk_show_notifications_checkbox, "Show Notifications")
            expect(
                self.kiosk_show_notifications_checkbox.locator("span[class*='_checked_']")
            ).to_have_count(1, timeout=5000)
            notif_changed = True
        elif not desired_enabled and was_enabled:
            self.uncheck_if_checked(self.kiosk_show_notifications_checkbox, "Show Notifications")
            expect(
                self.kiosk_show_notifications_checkbox.locator("span[class*='_unchecked_']")
            ).to_have_count(1, timeout=5000)
            notif_changed = True
        else:
            log.info(
                "Kiosk 'Show Notifications' in '%s' is already %s — leaving as-is.",
                name,
                "ON" if desired_enabled else "OFF (Show None)",
            )

        self.screenshot(f"kiosk_show_notifications_{'enabled' if desired_enabled else 'disabled'}")
        if kiosk_changed or notif_changed:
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
            self._verify_kiosk_show_notifications_state(name, expected_enabled=desired_enabled)
        else:
            self.menu.open_policy_components()
            self.expect_visible(self.heading, "Policy Components heading (no changes needed)")
        return name, notif_changed

    def toggle_kiosk_provisioning_setting(
        self,
        name: str | None = None,
        pin: str | None = None,
        whitelisted_apps: tuple[str, ...] | list[str] = (),
        disable_schedule_if_on: bool = False,
        create_if_missing: bool = False,
    ) -> tuple[str, bool]:
        """
        TC-51 (Web): Access Kiosk component `name`, enable Kiosk if OFF (else keep ON),
        toggle Show Notifications so a real Update is saved, and return `(component_name, new_notif_state)`.
        """
        comp_name, _ = self._set_kiosk_show_notifications(
            target_enabled=None,
            name=name,
            enable_kiosk_if_off=True,
            pin=pin,
            whitelisted_apps=whitelisted_apps,
            disable_schedule_if_on=disable_schedule_if_on,
            create_if_missing=create_if_missing,
        )
        return comp_name, self.last_show_notifications_enabled

    def enable_kiosk_show_notifications(
        self,
        name: str | None = None,
        enable_kiosk_if_off: bool = False,
        pin: str | None = None,
        whitelisted_apps: tuple[str, ...] | list[str] = (),
        disable_schedule_if_on: bool = False,
        ensure_apps: bool = False,
    ) -> str:
        """Open Kiosk component `name`, turn Show Notifications ON (and Kiosk ON if `enable_kiosk_if_off`), save if changed, and verify."""
        comp_name, _ = self._set_kiosk_show_notifications(
            target_enabled=True,
            name=name,
            enable_kiosk_if_off=enable_kiosk_if_off,
            pin=pin,
            whitelisted_apps=whitelisted_apps,
            disable_schedule_if_on=disable_schedule_if_on,
            ensure_apps=ensure_apps,
        )
        return comp_name

    def disable_kiosk_show_notifications(
        self,
        name: str | None = None,
        enable_kiosk_if_off: bool = False,
        pin: str | None = None,
        whitelisted_apps: tuple[str, ...] | list[str] = (),
        disable_schedule_if_on: bool = False,
        ensure_apps: bool = False,
    ) -> tuple[str, bool]:
        """
        TC-55 (Web): Open Kiosk component `name`, turn Show Notifications OFF ('Show None') if
        currently enabled (and leave it OFF if already disabled), save if changed, and verify.
        Returns `(component_name, was_changed)`.
        """
        return self._set_kiosk_show_notifications(
            target_enabled=False,
            name=name,
            enable_kiosk_if_off=enable_kiosk_if_off,
            pin=pin,
            whitelisted_apps=whitelisted_apps,
            disable_schedule_if_on=disable_schedule_if_on,
            ensure_apps=ensure_apps,
        )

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
        pin: str | None = None,
        whitelisted_apps: tuple[str, ...] | list[str] = (),
        ensure_apps: bool = False,
    ) -> str:
        """Open Kiosk component `name`, enable Kiosk (if `enable_kiosk_if_off`), optionally ensure `whitelisted_apps`, turn Schedule ON, set Start/End times, and verify."""
        if enable_kiosk_if_off:
            name, _ = self._open_and_enable_kiosk_if_off(name, pin)
        else:
            name = self._open_and_assert_kiosk_enabled(name)

        if ensure_apps and whitelisted_apps:
            self._ensure_kiosk_apps_selected(whitelisted_apps)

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
        ensure_apps: bool = False,
    ) -> tuple[str, str, str]:
        """Open Kiosk component, optionally enable Kiosk / ensure apps / disable schedule, set `pin` (or random 4-digit != current), save, and verify."""
        if enable_kiosk_if_off:
            name, _ = self._open_and_enable_kiosk_if_off(name, pin or self._resolve_kiosk_pin())
        else:
            name = self._open_and_assert_kiosk_enabled(name)

        if ensure_apps and whitelisted_apps:
            self._ensure_kiosk_apps_selected(whitelisted_apps)

        if disable_schedule_if_on:
            self._disable_kiosk_schedule_if_on()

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

        if clean_pin == previous_pin and not self.update_button.is_enabled():
            log.info("Kiosk Mode Exit PIN is already %r and Update is disabled — verified.", clean_pin)
            self.screenshot("kiosk_exit_pin_verified")
            return name, previous_pin, clean_pin

        self.fill(self.kiosk_pin_input, clean_pin, "Kiosk Mode Exit PIN")
        self.screenshot("kiosk_exit_pin_filled")
        if self.update_button.is_enabled():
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
        pin: str | None = None,
        name: str | None = None,
        enable_kiosk_if_off: bool = True,
        whitelisted_apps: tuple[str, ...] | list[str] = (),
        disable_schedule_if_on: bool = True,
        ensure_apps: bool = False,
    ) -> tuple[str, str, str]:
        """Check current Exit PIN, ensure Kiosk ON and default `pin` (from `.env`) is set, saved, and verified."""
        resolved_pin = self._resolve_kiosk_pin(pin)
        return self._save_kiosk_exit_pin(
            name=name,
            pin=resolved_pin,
            enable_kiosk_if_off=enable_kiosk_if_off,
            whitelisted_apps=whitelisted_apps,
            disable_schedule_if_on=disable_schedule_if_on,
            ensure_apps=ensure_apps,
        )

    def set_random_kiosk_exit_pin(
        self,
        name: str | None = None,
        enable_kiosk_if_off: bool = True,
        whitelisted_apps: tuple[str, ...] | list[str] = (),
        disable_schedule_if_on: bool = False,
        ensure_apps: bool = False,
    ) -> tuple[str, str, str]:
        """Enable Kiosk if OFF, generate a new random 4-digit Exit PIN != current PIN, Update, and verify."""
        return self._save_kiosk_exit_pin(
            name=name,
            pin=None,
            enable_kiosk_if_off=enable_kiosk_if_off,
            whitelisted_apps=whitelisted_apps,
            disable_schedule_if_on=disable_schedule_if_on,
            ensure_apps=ensure_apps,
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
        pin: str | None = None,
        disable_schedule_if_on: bool = False,
    ) -> str:
        """Ensure Kiosk is ON (enabling if `enable_kiosk_if_off=True`), add any missing `whitelisted_apps`, save, and verify."""
        apps = [app.strip() for app in whitelisted_apps if app.strip()]
        assert apps, "At least one app must be provided in KIOSK_WHITELISTED_APPS."

        if enable_kiosk_if_off:
            name, changed = self._open_and_enable_kiosk_if_off(name, pin)
        else:
            name = self._open_and_assert_kiosk_enabled(name)
            changed = False

        if disable_schedule_if_on and self._disable_kiosk_schedule_if_on():
            changed = True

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
