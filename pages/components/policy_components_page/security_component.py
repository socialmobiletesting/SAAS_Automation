import os
import random

from playwright.sync_api import expect

from config import settings
from pages.base_page import log


class SecurityComponentMixin:
    @staticmethod
    def _resolve_safeguard_pin(pin: str | None = None) -> str:
        resolved = (
            (pin or "").strip()
            or os.getenv("SAFEGUARD_PIN", "").strip()
            or os.getenv("SAFEGUARD_DEFAULT_PIN", "").strip()
            or settings.test_data.safeguard_pin
            or settings.test_data.safeguard_default_pin
        )
        assert resolved, "Set SAFEGUARD_PIN or SAFEGUARD_DEFAULT_PIN in .env."
        return resolved
    def _init_security_locators(self, page) -> None:
        self.developer_options_section = page.locator("//div[text()='Developer Options Settings']")
        self.dev_enable_by_default = page.get_by_test_id("developerOptionsSettings.enableByDefault")
        self.dev_allow_user_to_change = page.get_by_test_id("developerOptionsSettings.allowUserToChange")
        self.usb_enable_by_default = page.get_by_test_id(
            "developerOptionsSettings.usbDebuggingSettings.enableByDefault"
        )
        self.usb_allow_user_to_change = page.get_by_test_id(
            "developerOptionsSettings.usbDebuggingSettings.allowUserToChange"
        )
        self.usb_connection_settings = page.get_by_text("USB Connection Settings", exact=True)
        self.usb_connection_enable_by_default = page.get_by_test_id("usbConnectionSettings.enableByDefault")
        self.usb_connection_allow_user_to_change = page.get_by_test_id("usbConnectionSettings.allowUserToChange")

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
            "div[class*='_accordionItem_']:has(> div[class*='_header_']:has-text('Call and Message Screening'))"
        ).first
        self.call_screening_section_header = self.call_screening_section.locator(
            "> div[class*='_header_']"
        ).first
        self.call_screening_incoming_section = self.call_screening_section.locator(
            "div[class*='_accordionItem_']:has(> div[class*='_header_']:has-text('Screen Incoming Calls'))"
        ).first
        self.call_screening_incoming_section_header = self.call_screening_incoming_section.locator(
            "> div[class*='_header_']"
        ).first
        self.call_screening_incoming_switch = page.get_by_test_id("callScreening.incomingCalls.enabled")
        self.call_screening_incoming_voicemail = page.get_by_test_id("callScreening.incomingCalls.voiceMailRule")
        self.call_screening_incoming_restriction = page.get_by_test_id("callScreening.incomingCalls.restrictionType")
        self.call_screening_outgoing_section = self.call_screening_section.locator(
            "div[class*='_accordionItem_']:has(> div[class*='_header_']:has-text('Screen Outgoing Calls'))"
        ).first
        self.call_screening_outgoing_section_header = self.call_screening_outgoing_section.locator(
            "> div[class*='_header_']"
        ).first
        self.call_screening_outgoing_switch = page.get_by_test_id("callScreening.outgoingCalls.enabled")
        self.call_screening_outgoing_restriction = page.get_by_test_id("callScreening.outgoingCalls.restrictionType")

    def create_security_component(self, name: str) -> None:
        self._create_component(self.dropdown_security_option, "Security", name)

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
        pin: str | None = None,
        rotate_timeout: bool = False,
    ) -> list[str]:
        """Enable Safe Guard and verify every Safe Guard setting and profile checkbox is accessible, save, and verify."""
        resolved_pin = self._resolve_safeguard_pin(pin)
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
        self.fill(self.safeguard_pin_input, resolved_pin, "Safe Guard PIN")
        expect(self.safeguard_pin_input).to_have_value(resolved_pin, timeout=5000)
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
            expect(self.safeguard_pin_input).to_have_value(resolved_pin, timeout=5000)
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
        pin: str | None = None,
    ) -> tuple[str, list[str], str]:
        """Open existing Security component `name` (or newest), enable all Safe Guard options, rotate PIN timeout, and Update."""
        resolved_pin = self._resolve_safeguard_pin(pin)
        name = self._open_security_component(name)
        verified = self.verify_safeguard_options_accessible(name=name, pin=resolved_pin, rotate_timeout=True)
        applied_timeout = self.safeguard_pin_timeout_slider.input_value().strip()
        return name, verified, applied_timeout

    def enable_safeguard_profile_option(
        self,
        option_label: str,
        name: str | None = None,
        pin: str | None = None,
    ) -> str:
        """Open Security component `name`, ensure Safe Guard + `option_label` ON with `pin`, Update, and verify persistence."""
        comp_name, _ = self.enable_safeguard_profile_options([option_label], name=name, pin=pin)
        return comp_name

    def enable_safeguard_profile_options(
        self,
        option_labels: list[str] | tuple[str, ...],
        name: str | None = None,
        pin: str | None = None,
        pin_timeout: str | None = None,
    ) -> tuple[str, list[str]]:
        """Open Security component `name`, ensure Safe Guard + all `option_labels` ON (optionally setting `pin_timeout`), Update, and verify."""
        resolved_pin = self._resolve_safeguard_pin(pin)
        labels = list(option_labels)
        unknown = [label for label in labels if label not in self.safeguard_profile_options]
        assert not unknown, (
            f"Unknown Safe Guard profile option(s) {unknown!r}; valid options: {list(self.safeguard_profile_options)}"
        )

        name = self._open_security_component(name)
        self.toggle_switch_on(self.safeguard_enable_by_default, "Enable Safe Guard by Default")
        self.expect_visible(self.safeguard_pin_input, "Safe Guard PIN input")
        self.fill(self.safeguard_pin_input, resolved_pin, "Safe Guard PIN")
        expect(self.safeguard_pin_input).to_have_value(resolved_pin, timeout=5000)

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

        expect(self.safeguard_pin_input).to_have_value(resolved_pin, timeout=5000)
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
        pin: str | None = None,
        enable_pin_protection: bool = True,
    ) -> str:
        """Open Security component `name`, enable Factory Reset (and PIN protection if requested), Update, and verify."""
        resolved_pin = (
            (pin or "").strip()
            or os.getenv("FACTORY_RESET_PIN", "").strip()
            or settings.test_data.factory_reset_pin
            or self._resolve_safeguard_pin()
        )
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
            self.fill(self.factory_reset_pin_input, resolved_pin, "Factory Reset PIN")
            expect(self.factory_reset_pin_input).to_have_value(resolved_pin, timeout=5000)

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
            expect(self.factory_reset_pin_input).to_have_value(resolved_pin, timeout=5000)
        self.screenshot("factory_reset_persisted")
        return name

    def set_random_safeguard_pin_timeout(
        self,
        name: str | None = None,
        pin: str | None = None,
    ) -> tuple[str, int]:
        """Open Security component `name`, set Safe Guard ON with `pin` and a random Application PIN Timeout, Update, and verify."""
        resolved_pin = self._resolve_safeguard_pin(pin)
        name = self._open_security_component(name)
        self.expect_visible(self.safeguard_section, "Safe Guard Settings section")
        self.toggle_switch_on(self.safeguard_enable_by_default, "Enable Safe Guard by Default")

        self.expect_visible(self.safeguard_pin_input, "Safe Guard PIN input")
        self.fill(self.safeguard_pin_input, resolved_pin, "Safe Guard PIN")
        expect(self.safeguard_pin_input).to_have_value(resolved_pin, timeout=5000)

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
        expect(self.safeguard_pin_input).to_have_value(resolved_pin, timeout=5000)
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

    def verify_and_select_incoming_call_screening_options(
        self,
        name: str | None = None,
    ) -> tuple[str, dict[str, object]]:
        """
        TC-71 (Web): Open target Security component (without deleting it), expand
        `Call and Message Screening` -> `Screen Incoming Calls`, ensure `Screen Incoming Calls`
        is enabled, verify and select every option under `Voicemail Settings Rules` and
        `Incoming Call Restrictions` (plus conditional `Upload Incoming Call List*` controls
        for list-based restrictions), save via Update, and verify persistence on reopen.
        """
        name = self._open_security_component(name)
        self._expand_call_screening_incoming()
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
        self._expand_call_screening_incoming()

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
        self._expand_call_screening_incoming()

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

    def _expand_call_screening_subsection(self, sub_section, sub_header, sub_switch, label: str) -> None:
        """Scroll to `Call and Message Screening`, expand it if collapsed, and expand `label` if collapsed."""
        self.call_screening_section.scroll_into_view_if_needed()
        self.expect_visible(self.call_screening_section, "Call and Message Screening section")
        if not sub_section.is_visible():
            self.click(self.call_screening_section_header, "Call and Message Screening header")
        sub_section.scroll_into_view_if_needed()
        self.expect_visible(sub_section, f"{label} section")
        if not sub_switch.is_visible():
            self.click(sub_header, f"{label} header")
        sub_switch.scroll_into_view_if_needed()
        self.expect_visible(sub_switch, f"{label} switch")

    def _expand_call_screening_incoming(self) -> None:
        """Scroll to `Call and Message Screening` -> `Screen Incoming Calls`, expanding if collapsed."""
        self._expand_call_screening_subsection(
            self.call_screening_incoming_section,
            self.call_screening_incoming_section_header,
            self.call_screening_incoming_switch,
            "Screen Incoming Calls",
        )

    def _expand_call_screening_outgoing(self) -> None:
        """Scroll to `Call and Message Screening` -> `Screen Outgoing Calls`, expanding if collapsed."""
        self._expand_call_screening_subsection(
            self.call_screening_outgoing_section,
            self.call_screening_outgoing_section_header,
            self.call_screening_outgoing_switch,
            "Screen Outgoing Calls",
        )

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
        self._expand_call_screening_outgoing()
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

    def _configure_call_screening_allow_contacts_only(
        self,
        *,
        name: str | None,
        expand_fn,
        switch_el,
        switch_label: str,
        restriction_el,
        restriction_label: str,
        rule_text: str,
        screenshot_prefix: str,
        save_context: str,
    ) -> tuple[str, str]:
        """Enable `switch_label`, select `rule_text` in `restriction_label`, click Update, and verify persistence."""
        name = self._open_security_component(name)
        expand_fn()
        self.toggle_switch_on(switch_el, switch_label)

        restriction_el.scroll_into_view_if_needed()
        self.expect_visible(restriction_el, f"{restriction_label} field")

        # If Update stays disabled when already on the target rule, briefly pick an alternate option first
        if not self.update_button.is_enabled():
            opts = self._get_dropdown_options(restriction_el, restriction_label)
            alt = next((o for o in opts if o != rule_text), None)
            if alt:
                self._select_custom_dropdown_option(restriction_el, restriction_label, alt)

        selected_rule = self._select_custom_dropdown_option(restriction_el, restriction_label, rule_text)
        self.screenshot(f"{screenshot_prefix}_configured")
        self._save_and_reopen_security_component(name, save_context, verify_safeguard=False)
        expand_fn()

        expect(switch_el.locator("[role='switch']")).to_have_attribute("aria-checked", "true", timeout=5000)
        expect(restriction_el.locator("span[class*='_selectedLabel_']").first).to_have_text(
            selected_rule, timeout=5000
        )
        self.screenshot(f"{screenshot_prefix}_persisted")
        log.info("Configured and saved %s='%s' on '%s'.", restriction_label, selected_rule, name)
        return name, selected_rule

    def configure_incoming_call_allow_contacts_only(
        self,
        name: str | None = None,
        rule_text: str = "Allow calls only from contacts",
    ) -> tuple[str, str]:
        """
        TC-74 (Web): Open Security component `name`, enable `Screen Incoming Calls`, select
        `'Allow calls only from contacts'` under `Incoming Call Restrictions`, Update, and verify.
        """
        return self._configure_call_screening_allow_contacts_only(
            name=name,
            expand_fn=self._expand_call_screening_incoming,
            switch_el=self.call_screening_incoming_switch,
            switch_label="Screen Incoming Calls",
            restriction_el=self.call_screening_incoming_restriction,
            restriction_label="Incoming Call Restrictions",
            rule_text=rule_text,
            screenshot_prefix="call_screening_incoming_allow_contacts",
            save_context="Incoming Call Screening Contacts Only",
        )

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
        return self._configure_call_screening_allow_contacts_only(
            name=name,
            expand_fn=self._expand_call_screening_outgoing,
            switch_el=self.call_screening_outgoing_switch,
            switch_label="Screen Outgoing Calls",
            restriction_el=self.call_screening_outgoing_restriction,
            restriction_label="Outgoing Call Restrictions",
            rule_text=rule_text,
            screenshot_prefix="call_screening_outgoing_allow_contacts",
            save_context="Outgoing Call Screening Contacts Only",
        )

    # def disable_usb_connection_settings(self) -> None:
    #     self.expect_visible(self.usb_connection_settings, "USB Connection Settings")
    #     self.toggle_switch_off(self.usb_connection_settings, "USB Connection Settings disabled")
    #     self.uncheck_if_checked(self.usb_connection_enable_by_default, "USB Connection Settings change allowed")
