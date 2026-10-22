"""All Appium/device activity for the Android Settings app lives here:
the About phone -> Build Number tap sequence that unlocks Developer
Options, and navigation into System -> Developer options.

Developer Options / USB Debugging state checks go through `mobile.adb_helpers`
(reads the real `global` settings values via `adb shell settings get`) rather
than scraping a Settings-app switch widget — more reliable across OEM UI
differences and doesn't depend on any UI locators at all.
"""

import time

from mobile import adb_helpers
from mobile.pages.mobile_base_page import MobileBasePage
from utils.logger import get_logger

log = get_logger("mobile.pages")

ABOUT_PHONE_SELECTOR = 'new UiSelector().text("About phone")'
SOFTWARE_INFO_SELECTOR = 'new UiSelector().text("Software information")'
BUILD_NUMBER_SELECTOR = 'new UiSelector().text("Build number")'

SYSTEM_SELECTOR = 'new UiSelector().text("System")'
DEVELOPER_OPTIONS_SELECTOR = 'new UiSelector().text("Developer options")'
USB_DEBUGGING_SELECTOR = 'new UiSelector().text("USB debugging")'


class SettingsPage(MobileBasePage):
    # -- Settings app navigation ------------------------------------------
    def open_settings(self) -> None:
        """Launch the Android Settings app at its home screen."""
        adb_helpers.run_adb(self.device_id, "shell", "am", "start", "-n", "com.android.settings/.Settings")

    def open_about_phone(self) -> None:
        """From the Settings home screen, scroll to and open "About phone".

        Some OEMs nest Build Number one level deeper, under a "Software
        information" sub-screen — fall through into it when present.
        """
        self.tap_with_scroll(ABOUT_PHONE_SELECTOR, "About phone")

        if not self.is_text_present("Build number") and self.is_text_present("Software information"):
            self.tap_with_scroll(SOFTWARE_INFO_SELECTOR, "Software information")

    def tap_build_number(self, times: int = 7) -> None:
        """Tap "Build number" `times` times to unlock Developer Options."""
        build_number = self.tap_with_scroll(BUILD_NUMBER_SELECTOR, "Build number (1st tap)")

        for _ in range(times - 1):
            build_number.click()
            time.sleep(0.3)

        log.info(f"Build Number tapped {times} times")

    def open_system_developer_options(self) -> None:
        """From the Settings home screen, navigate System -> Developer
        options, and confirm the USB debugging row is present."""
        self.tap_with_scroll(SYSTEM_SELECTOR, "System")
        self.tap_with_scroll(DEVELOPER_OPTIONS_SELECTOR, "Developer options")

        usb_debugging_row = self.find_with_scroll(USB_DEBUGGING_SELECTOR)
        assert usb_debugging_row.is_displayed(), "USB Debugging option is not visible"

    # -- state checks (ADB ground truth) ----------------------------------
    def is_developer_options_enabled(self) -> bool:
        return adb_helpers.is_developer_options_enabled(self.device_id)

    def is_usb_debugging_enabled(self) -> bool:
        return adb_helpers.is_usb_debugging_enabled(self.device_id)
