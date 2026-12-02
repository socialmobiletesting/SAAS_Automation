"""All Appium/device activity for the Scout app lives here.

Mirrors `mobile.pages.X530.settings.settings_page.SettingsPage`'s structure:
one page object per app, built on `MobileBasePage`. The UI selectors below
are placeholders — capture the real ones with Appium Inspector once Scout
is running on-device and its actual screen hierarchy is known.
"""

import re
import time
from datetime import datetime, timedelta

from appium.webdriver.common.appiumby import AppiumBy
from mobile.pages.mobile_base_page import MobileBasePage
from utils.logger import get_logger

log = get_logger("mobile.pages")

SCOUT_PACKAGE = "com.sonim.scout"


class ScoutPage(MobileBasePage):
    # Left-to-right order of the Scout home tabs. dpad_right moves toward
    # the end of this list, dpad_left moves toward the start.
    SCOUT_PAGE_ORDER = ["setup", "utilities", "support"]

    def __init__(self, driver, device_id: str):
        super().__init__(driver, device_id)
        self.scout_user_sync = 'new UiSelector().text("Sync")'
        self.scout_support_tab = 'new UiSelector().resourceId("com.sonim.scout:id/support")'
        self.scout_information = 'new UiSelector().text("SCOUT Information")'
        self.scout_information_policy_version = 'new UiSelector().text("Policy Version")'
        self.scout_information_policy_name = 'new UiSelector().text("Policy Name")'
        # self.scout_information_policy_name_sibling = "//android.widget.TextView[@text='Policy Name']/following-sibling::android.widget.TextView"
        self.scout_information_policy_name_value = 'new UiSelector().resourceId("com.sonim.scout:id/tvIotPolicyName")'
        
        # Unique reference locators used only to identify which Scout home
        # tab (Setup / Utilities / Support) is currently on screen — each
        # text is unique to its tab, so whichever one is present tells you
        # where you are.
        # self.scout_setup_menu_ref = 'new UiSelector().text("SafeGuard")'
        # self.scout_utilities_menu_ref = 'new UiSelector().text("Contact Transfer")'
        # self.scout_support_menu_ref = 'new UiSelector().text("Remote Support")'
        self.scout_setup_safeguard_option = 'new UiSelector().text("SafeGuard")'
        self.scout_setup_appupdater_option = 'new UiSelector().text("App Updater")'
        self.scout_appupdater_last_checked_timestamp = 'new UiSelector().textContains("Last checked on:")'
        self.scout_appupdater_check_for_updates_option = 'new UiSelector().text("CHECK FOR UPDATES")'
        self.scout_appupdater_checking_text = (
            'new UiSelector().textMatches("(?is).*(checking for updates|scout sync will be performed).*")'
        )
        self.scout_appupdater_no_updates_text = (
            'new UiSelector().textMatches("(?is).*no updates?\\s+available.*")'
        )
        self.scout_appupdater_update_available_text = (
            'new UiSelector().textMatches("(?is).*(updates? available|available updates?|'
            'new version available|download update|install update).*")'
        )
        self.scout_setup_kiosk_option = 'new UiSelector().text("Kiosk Mode")'
        self.kiosk_parent_layout = 'new UiSelector().resourceId("com.sonim.kiosk:id/parentLayout")'
        self.kiosk_exit_icon = 'new UiSelector().resourceId("com.sonim.kiosk:id/exitKioskModeIV")'
        self.kiosk_pin_input = 'new UiSelector().resourceId("com.sonim.kiosk:id/dialogExitPinET")'
        self.kiosk_pin_exit_button = 'new UiSelector().textMatches("(?i)exit")'
        self.kiosk_notification_icon = 'new UiSelector().resourceId("com.sonim.kiosk:id/notificationIV")'
        self.kiosk_notification_shade = (
            'new UiSelector().resourceIdMatches('
            '"com\\\\.android\\\\.systemui:id/(notification_stack_scroller|notification_panel|qs_frame|empty_shade_view)")'
        )
        self.kiosk_notification_text = (
            'new UiSelector().textMatches("(?is).*(no notifications?|clear all|notifications?).*")'
        )
        self.scout_setup_mdmhelper_option = 'new UiSelector().text("MDM Helper")'
        self.scout_utilities_contacttransfer_option ='new UiSelector().text("Contact Transfer")'
        self.scout_utilities_nexableconnect_option = 'new UiSelector().text("NEXA BLE Connect")'
        self.scout_utilities_callscreening_option = 'new UiSelector().text("Call Screening")'
        self.scout_utilities_stealthmode_option = 'new UiSelector().text("Stealth Mode")'
        self.scout_utilities_devicesettings_option = 'new UiSelector().text("Device Settings")'
        self.scout_utilities_repeatnotifications_option = 'new UiSelector().text("Repeat Notifications")'
        self.scout_utilities_usbcconnect_option = 'new UiSelector().text("USB-C Connect")'
        self.scout_utilities_messages_option = 'new UiSelector().text("Messages")'
        self.scout_support_remotesupport_option = 'new UiSelector().text("Remote Support")'
        self.scout_support_nexacare_option = 'new UiSelector().text("NEXA Care")'
        self.scout_support_warranty_registration_option = 'new UiSelector().text("Warranty Registration")'
        self.scout_support_srlc_option = 'new UiSelector().text("Remote Log Capture")'
        self.scout_support_deviceinformation_option = 'new UiSelector().text("Device Information")'
        self.scout_support_scoutinformation_option = 'new UiSelector().text("SCOUT Information")'
        self.scout_support_supportcontact_option = 'new UiSelector().text("Support Contact")'


        # Locators (UiAutomator2 selectors) — fill in as real screens/options
        # are captured. e.g. self.some_option = 'new UiSelector().text("Some Option")'

    # -- Scout app navigation ------------------------------------------
    def open_scout(self) -> None:
        """Launch the Scout app via its launcher activity.

        Uses `monkey -c android.intent.category.LAUNCHER` instead of
        `am start -n <package>/<activity>` since the launch activity class
        name isn't known yet — this only needs the package name.
        """
        self.adb.force_stop(SCOUT_PACKAGE)
        self.adb.run("shell", "monkey", "-p", SCOUT_PACKAGE, "-c", "android.intent.category.LAUNCHER", "1")

    def is_installed(self) -> bool:
        """Confirm Scout is actually installed on the connected device."""
        return SCOUT_PACKAGE in self.adb.run("shell", "pm", "list", "packages", SCOUT_PACKAGE)

    def device_sync(self) -> None:
        self.adb.press_key("menu")

        # TAG: if-style (tolerant) — silently does nothing when "Sync" isn't
        # visible, instead of failing the test. Useful when the menu state
        # is uncertain and you don't want a missing option to be an error:
        #
        #   if self.is_text_present("Sync"):
        #       self.tap_uiautomator(self.scout_user_sync, "Sync")

        # TAG: assert-style (strict, active) — fails the test immediately
        # with a clear message if "Sync" isn't visible, rather than tapping
        # blind or silently skipping.
        assert self.is_text_present("Sync"), "Sync option is not visible"
        self.tap_uiautomator(self.scout_user_sync, "Sync")
        

    def policy_name_check(self, policy_name) -> None:
        # policy_name_value_expected = "test dub"

        assert self.is_element_present(self.scout_support_tab), "Scout Support option not visible"
        # self.tap(AppiumBy.ANDROID_UIAUTOMATOR, self.scout_support_tab, "On scout support page")


        # DEBUG: did the tap actually navigate away from this screen?
        # Expect False here if navigation succeeded (the tab shouldn't
        # still be on-screen after tapping into Support).
        log.info(f"DEBUG scout_support_tab still present after tap: {self.is_element_present(self.scout_support_tab)}")

        # DEBUG: is "SCOUT Information" there at all, immediately after the
        # tap (no wait)? If this logs False right after a True once you add
        # a short sleep before it, that confirms it's a transition-timing
        # issue, not a wrong locator.
        log.info(f"DEBUG scout_information present immediately: {self.is_element_present(self.scout_information)}")

        self.tap_with_scroll(self.scout_information, "Clicks scout information")
        self.find_with_scroll(self.scout_information_policy_name, "Policy name is visible")

        policy_name_element = self.find_with_scroll(self.scout_information_policy_name_value)
        actual_policy_name = policy_name_element.text
        log.info(f"Policy name populating: {actual_policy_name}")
        assert actual_policy_name == policy_name, (
            f"Expected policy name '{policy_name}' but found '{actual_policy_name}'"
        )

    def get_current_scout_menu(self) -> str:
        """Identify which Scout home tab (Setup, Utilities, or Support) is
        currently displayed, using each tab's unique reference element."""

        if self.is_element_present(self.scout_setup_safeguard_option) or self.is_element_present(self.scout_setup_mdmhelper_option):
            return "setup"
        if self.is_element_present(self.scout_utilities_contacttransfer_option) or self.is_element_present(self.scout_utilities_messages_option) or self.is_element_present(self.scout_utilities_usbcconnect_option):
            return "utilities"
        if self.is_element_present(self.scout_support_remotesupport_option) or self.is_element_present(self.scout_support_supportcontact_option):
            return "support"
        raise AssertionError("Could not determine which Scout page is currently displayed")

    def navigate_to_scout_menu(self, target_page: str) -> None:
        """Move left/right across the Setup / Utilities / Support tabs to
        land on `target_page`.

        The current tab's index vs. the target tab's index in
        `SCOUT_PAGE_ORDER` gives the direction only (e.g. setup -> support
        is dpad_right). Instead of trusting a computed press count, this
        presses one step at a time (up to `max_presses`), checking the
        current page after each press and stopping as soon as it matches
        `target_page` — more tolerant of a press not landing cleanly.
        """
        assert target_page in self.SCOUT_PAGE_ORDER, f"Unknown Scout page: {target_page}"

        current_page = self.get_current_scout_menu()
        if current_page == target_page:
            return

        presses = self.SCOUT_PAGE_ORDER.index(target_page) - self.SCOUT_PAGE_ORDER.index(current_page)
        key = "dpad_right" if presses > 0 else "dpad_left"
        log.info(f"key to press: {key}")

        max_presses = 5
        for attempt in range(1, max_presses + 1):
            self.adb.press_key(key)

            current_page = self.get_current_scout_menu()
            log.info(f"After press {attempt}/{max_presses}: current page is '{current_page}'")

            if current_page == target_page:
                break

        assert current_page == target_page, (
            f"Expected to land on '{target_page}' but found '{current_page}' after {max_presses} presses"
        )

    ############ -- SafeGuard methods -- #############
    def scout_setup_safeguard_option_available(self):
        assert self.find_with_scroll(self.scout_setup_safeguard_option, "Scout Safeguard option not visible")
        log.info(f"DEBUG safeguard_information present immediately: {self.is_element_present(self.scout_setup_safeguard_option)}")

    ############ -- AppUpdater methods -- #############
    def scout_setup_appupdater_option_available(self):
        assert self.find_with_scroll(self.scout_setup_appupdater_option, "Scout AppUpdater option not visible")
        log.info(f"DEBUG appupdater_information present immediately: {self.is_element_present(self.scout_setup_appupdater_option)}")

    def open_scout_appupdater(self) -> None:
        self.tap_with_scroll(self.scout_setup_appupdater_option, "Scout App Updater")

    def scout_appupdater_check_for_updates(self) -> None:
        self.tap_uiautomator(self.scout_appupdater_check_for_updates_option, "Check for Updates")

    def scout_appupdater_last_checked_time(self) -> datetime:
        text = self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR,
            self.scout_appupdater_last_checked_timestamp,
            "App Updater last checked timestamp",
        ).text
        raw = " ".join(re.sub(r"^Last checked on:\s*", "", text, flags=re.IGNORECASE).split())
        for month in ("%B", "%b"):
            for time_fmt in ("%I:%M:%S %p", "%I:%M %p", "%H:%M:%S %p", "%H:%M %p", "%H:%M:%S", "%H:%M"):
                try:
                    return datetime.strptime(raw, f"{month} %d, %Y {time_fmt}")
                except ValueError:
                    continue
        raise AssertionError(f"Could not parse App Updater timestamp: {text!r}")
    

    def wait_for_scout_appupdater_check(self, previous_timestamp: datetime) -> datetime:
        def _completed(_):
            if not self.is_element_present(self.scout_appupdater_last_checked_timestamp):
                return False
            current = self.scout_appupdater_last_checked_time()
            if current > previous_timestamp and not self.is_element_present(self.scout_appupdater_checking_text):
                return current
            return False

        return self.wait.until(_completed)

    def scout_appupdater_update_available(self) -> bool:
        if self.is_element_present(self.scout_appupdater_no_updates_text):
            return False
        return self.is_element_present(self.scout_appupdater_update_available_text)



    ############ -- Kiosk methods -- #############
    def scout_setup_kiosk_option_available(self):
        assert self.find_with_scroll(self.scout_setup_kiosk_option, "Scout Kiosk option not visible")
        log.info(f"DEBUG kiosk_information present immediately: {self.is_element_present(self.scout_setup_kiosk_option)}")

    def is_kiosk_applied(self) -> bool:
        """Return True when the Kiosk layout is visible on the device, else False."""
        self.adb.press_key("home")
        in_kiosk = self.is_element_present(self.kiosk_parent_layout)
        log.info(f"Device Kiosk mode applied: {in_kiosk}")
        return in_kiosk

    def is_kiosk_app_displayed(self, app_name: str) -> bool:
        """Return True if `app_name` (or its ellipsized/variant label) is displayed on the Kiosk homescreen."""
        words = [re.escape(word).replace("\\", "\\\\") for word in app_name.split()]
        exact_pattern = "\\\\s+".join(words)
        if len(words) > 1:
            pattern = f"({exact_pattern}|{words[0]}.*)"
        else:
            pattern = f"{exact_pattern}(\\\\s*(\\\\.\\\\.\\\\.|…))?"
        selector = f'new UiSelector().textMatches("(?is){pattern}")'
        if self.is_element_present(selector):
            return True
        try:
            return self.find_with_scroll(selector).is_displayed()
        except Exception:
            return False

    def verify_kiosk_whitelisted_apps(self, expected_apps: list[str]) -> None:
        """Verify Kiosk mode is active and all `expected_apps` appear on the homescreen."""
        assert self.is_kiosk_applied(), "Device is not in Kiosk mode"
        missing_apps = [app for app in expected_apps if not self.is_kiosk_app_displayed(app)]
        assert not missing_apps, (
            f"Whitelisted apps not displayed on Kiosk homescreen: {missing_apps}"
        ) 
        log.info(f"All whitelisted apps displayed on Kiosk homescreen: {expected_apps}")

    def is_kiosk_notification_icon_present(self) -> bool:
        """Return True if the Kiosk notification icon is visible on the Kiosk homescreen."""
        return self.is_element_present(self.kiosk_notification_icon)

    def open_and_verify_kiosk_notifications(self) -> None:
        """Verify Kiosk mode is active, tap the notification icon, and confirm notifications open."""
        assert self.is_kiosk_applied(), "Device is not in Kiosk mode"
        assert self.is_kiosk_notification_icon_present(), (
            "Kiosk notification icon (com.sonim.kiosk:id/notificationIV) is not visible"
        )
        self.tap_uiautomator(self.kiosk_notification_icon, "Kiosk Notification icon")

        opened = (
            self.is_element_present(self.kiosk_notification_shade)
            or self.is_element_present(self.kiosk_notification_text)
            or not self.is_element_present(self.kiosk_notification_icon)
        )
        assert opened, "Notification panel did not open after tapping Kiosk notification icon"
        log.info("Kiosk notification panel opened and verified.")

    @staticmethod
    def _parse_schedule_time(time_str: str, reference: datetime) -> datetime:
        cleaned = " ".join(time_str.strip(" <>\"'").split()).upper()
        for fmt in ("%H:%M:%S", "%H:%M", "%I:%M:%S %p", "%I:%M %p", "%I:%M%p"):
            try:
                parsed = datetime.strptime(cleaned, fmt).time()
                return reference.replace(
                    hour=parsed.hour,
                    minute=parsed.minute,
                    second=parsed.second,
                    microsecond=0,
                )
            except ValueError:
                continue
        raise ValueError(f"Unsupported schedule time format: {time_str!r} (expected e.g. '15:35' or '03:35 PM')")

    def _wait_until_device_time(self, target_dt: datetime, label: str) -> None:
        last_keepalive = time.monotonic()
        while True:
            remaining = (target_dt - self.adb.get_device_time()).total_seconds()
            if remaining <= 0:
                return
            log.info(f"Waiting {int(remaining)}s for Kiosk {label} ({target_dt:%H:%M:%S})")
            time.sleep(min(10, remaining))
            if time.monotonic() - last_keepalive >= 60:
                self.is_element_present(self.kiosk_parent_layout)
                last_keepalive = time.monotonic()

    def _wait_for_kiosk_state(self, expected_state: bool, timeout_s: int = 45) -> bool:
        deadline = time.monotonic() + timeout_s
        while True:
            if self.is_kiosk_applied() is expected_state:
                return True
            if time.monotonic() >= deadline:
                return False
            time.sleep(2)

    def verify_kiosk_schedule(
        self,
        start_time: str,
        end_time: str,
        expected_apps: list[str] | None = None,
        grace_s: int = 45,
    ) -> None:
        """Verify Kiosk mode is active at `start_time` and exits at `end_time` using the device clock."""
        device_now = self.adb.get_device_time()
        start_dt = self._parse_schedule_time(start_time, device_now)
        end_dt = self._parse_schedule_time(end_time, device_now)
        if end_dt <= start_dt:
            end_dt += timedelta(days=1)

        assert device_now < end_dt, (
            f"Scheduled End Time {end_time!r} ({end_dt:%Y-%m-%d %H:%M:%S}) already passed "
            f"on device ({device_now:%Y-%m-%d %H:%M:%S})"
        )

        if device_now < start_dt:
            log.info(f"Pre-start Kiosk state before {start_time}: {self.is_kiosk_applied()}")

        self._wait_until_device_time(start_dt, "Start Time")
        start_grace = min(grace_s, max(10, int((end_dt - self.adb.get_device_time()).total_seconds()) - 5))
        assert self._wait_for_kiosk_state(True, timeout_s=start_grace), (
            f"Kiosk mode did not apply at scheduled Start Time {start_time!r}"
        )
        log.info(f"Kiosk mode applied at scheduled Start Time ({start_time}).")

        if expected_apps:
            self.verify_kiosk_whitelisted_apps(expected_apps)

        self._wait_until_device_time(end_dt, "End Time")
        assert self._wait_for_kiosk_state(False, timeout_s=grace_s), (
            f"Kiosk mode did not exit at scheduled End Time {end_time!r}"
        )
        log.info(f"Kiosk mode exited at scheduled End Time ({end_time}).")

    def exit_kiosk_mode(self, pin: str = "1234") -> None:
        """Tap the Kiosk exit icon, enter `pin`, submit, and verify Kiosk mode exits."""
        assert self.is_kiosk_applied(), "Device is not in Kiosk mode"
        assert self.is_element_present(self.kiosk_exit_icon), (
            "Kiosk exit icon (com.sonim.kiosk:id/exitKioskModeIV) is not visible"
        )
        self.tap_uiautomator(self.kiosk_exit_icon, "Exit Kiosk Mode icon")

        pin_field = self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR,
            self.kiosk_pin_input,
            "Kiosk Exit PIN input",
        )
        pin_field.click()
        pin_field.send_keys(pin)
        self.tap_uiautomator(self.kiosk_pin_exit_button, "Exit button")

        assert self._wait_for_kiosk_state(False, timeout_s=20), (
            "Device did not exit Kiosk mode after entering PIN"
        )
        log.info("Exited Kiosk mode successfully.")
        

    ############ -- MDM Helper methods -- #############
    def scout_setup_mdmhelper_option_available(self):
        assert self.find_with_scroll(self.scout_setup_mdmhelper_option, "Scout Kiosk option not visible")
        log.info(f"DEBUG mdmhelper_information present immediately: {self.is_element_present(self.scout_setup_mdmhelper_option)}")

    ############ -- Contact Transfer methods -- #############
    def scout_utilities_contacttransfer_option_available(self):
        assert self.find_with_scroll(self.scout_utilities_contacttransfer_option, "Scout Contact Transfer option not visible")
        log.info(f"DEBUG contacttransfer_information present immediately: {self.is_element_present(self.scout_utilities_contacttransfer_option)}")

    ############ -- NEXA BLE Connect methods -- #############
    def scout_utilities_nexableconnect_option_available(self):
        assert self.find_with_scroll(self.scout_utilities_nexableconnect_option, "Scout NEXA BLE Connect option not visible")
        log.info(f"DEBUG nexableconnect_information present immediately: {self.is_element_present(self.scout_utilities_nexableconnect_option)}")

    ############ -- Call Screening methods -- #############
    def scout_utilities_callscreening_option_available(self):
        assert self.find_with_scroll(self.scout_utilities_callscreening_option, "Scout Call Screening option not visible")
        log.info(f"DEBUG callscreening_information present immediately: {self.is_element_present(self.scout_utilities_callscreening_option)}")

    ############ -- Stealth Mode methods -- #############
    def scout_utilities_stealthmode_option_available(self):
        assert self.find_with_scroll(self.scout_utilities_stealthmode_option, "Scout Stealth Mode option not visible")
        log.info(f"DEBUG stealthmode_information present immediately: {self.is_element_present(self.scout_utilities_stealthmode_option)}")

    ############ -- Device Settings methods -- #############
    def scout_utilities_devicesettings_option_available(self):
        assert self.find_with_scroll(self.scout_utilities_devicesettings_option, "Scout Device Settings option not visible")
        log.info(f"DEBUG devicesettings_information present immediately: {self.is_element_present(self.scout_utilities_devicesettings_option)}")

    ############ -- Repeat Notifications methods -- #############
    def scout_utilities_repeatnotifications_option_available(self):
        assert self.find_with_scroll(self.scout_utilities_repeatnotifications_option, "Scout Repeat Notifications option not visible")
        log.info(f"DEBUG repeatnotifications_information present immediately: {self.is_element_present(self.scout_utilities_repeatnotifications_option)}")

    ############ -- USB-C Connect methods -- #############
    def scout_utilities_usbcconnect_option_available(self):
        assert self.find_with_scroll(self.scout_utilities_usbcconnect_option, "Scout USB-C Connect option not visible")
        log.info(f"DEBUG usbcconnect_information present immediately: {self.is_element_present(self.scout_utilities_usbcconnect_option)}")

    ############ -- Messages methods -- #############
    """
    This option not scrollable by appium driver, need to debug
    """
    # def scout_utilities_messages_option_available(self):
    #     assert self.find_with_scroll(self.scout_utilities_messages_option, "Scout Messages option not visible")
    #     log.info(f"DEBUG messages_information present immediately: {self.is_element_present(self.scout_utilities_messages_option)}")

    ############ -- Remote Support methods -- #############
    def scout_support_remotesupport_option_available(self):
        assert self.find_with_scroll(self.scout_support_remotesupport_option, "Scout Remote Support option not visible")
        log.info(f"DEBUG remotesupport_information present immediately: {self.is_element_present(self.scout_support_remotesupport_option)}")

    ############ -- NEXA Care methods -- #############
    def scout_support_nexacare_option_available(self):
        assert self.find_with_scroll(self.scout_support_nexacare_option, "Scout NEXA Care option not visible")
        log.info(f"DEBUG nexacare_information present immediately: {self.is_element_present(self.scout_support_nexacare_option)}")

    ############ -- Warranty Registration methods -- #############
    def scout_support_warranty_registration_option_available(self):
        assert self.find_with_scroll(self.scout_support_warranty_registration_option, "Scout Warranty Registration option not visible")
        log.info(f"DEBUG warranty_registration_information present immediately: {self.is_element_present(self.scout_support_warranty_registration_option)}")

    ############ -- Remote Log Capture methods -- #############
    def scout_support_srlc_option_available(self):
        assert self.find_with_scroll(self.scout_support_srlc_option, "Scout Remote Log Capture option not visible")
        log.info(f"DEBUG srlc_information present immediately: {self.is_element_present(self.scout_support_srlc_option)}")

    ############ -- Device Information methods -- #############
    def scout_support_deviceinformation_option_available(self):
        assert self.find_with_scroll(self.scout_support_deviceinformation_option, "Scout Device Information option not visible")
        log.info(f"DEBUG deviceinformation_information present immediately: {self.is_element_present(self.scout_support_deviceinformation_option)}")

    ############ -- SCOUT Information methods -- #############
    def scout_support_scoutinformation_option_available(self):
        assert self.find_with_scroll(self.scout_support_scoutinformation_option, "Scout SCOUT Information option not visible")
        log.info(f"DEBUG scoutinformation_information present immediately: {self.is_element_present(self.scout_support_scoutinformation_option)}")

    ############ -- Support Contact methods -- #############
    def scout_support_supportcontact_option_available(self):
        assert self.find_with_scroll(self.scout_support_supportcontact_option, "Scout Support Contact option not visible")
        log.info(f"DEBUG supportcontact_information present immediately: {self.is_element_present(self.scout_support_supportcontact_option)}")


    def kiosk_view_design(self):
        """
        Step-1: Validate your device kiosk mode label set as custom
        Step-2: Validate your device kiosk mode label set as no label
        Step-3: Validate your device kiosk mode label set as IMEI
        Step-4: Validate your device kiosk mode label set as CLOUD Device Name
        """
        
        pass

