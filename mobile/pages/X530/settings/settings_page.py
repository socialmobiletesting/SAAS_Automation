"""All Appium/device activity for the Android Settings app lives here:
the About phone -> Build Number tap sequence that unlocks Developer
Options, and navigation into System -> Developer options.

Developer Options / USB Debugging state checks go through `mobile.adb_helpers`
(reads the real `global` settings values via `adb shell settings get`) rather
than scraping a Settings-app switch widget — more reliable across OEM UI
differences and doesn't depend on any UI locators at all.
"""

import time

from mobile.pages.mobile_base_page import MobileBasePage
from utils.logger import get_logger

log = get_logger("mobile.pages")


class SettingsPage(MobileBasePage):
    def __init__(self, driver, device_id: str):
        super().__init__(driver, device_id)

        # Locators (UiAutomator2 selectors)
        self.about_phone = 'new UiSelector().text("About phone")'
        self.software_information = 'new UiSelector().text("Software information")'
        self.build_number = 'new UiSelector().text("Build number")'
        self.system = 'new UiSelector().text("System")'
        self.developer_options = 'new UiSelector().text("Developer options")'
        self.usb_debugging = 'new UiSelector().text("USB debugging")'


    # -- Settings app navigation ------------------------------------------
    def open_settings(self) -> None:
        """Launch the Android Settings app at its home screen."""
        self.adb.run("shell", "am", "start", "-n", "com.android.settings/.Settings")

    def open_about_phone(self) -> None:
        """From the Settings home screen, scroll to and open "About phone".

        Some OEMs nest Build Number one level deeper, under a "Software
        information" sub-screen — fall through into it when present.
        """
        self.tap_with_scroll(self.about_phone, "About phone")

        if not self.is_text_present("Build number") and self.is_text_present("Software information"):
            self.tap_with_scroll(self.software_information, "Software information")

    def tap_build_number(self, times: int = 7) -> None:
        """Tap "Build number" `times` times to unlock Developer Options."""
        build_number = self.tap_with_scroll(self.build_number, "Build number (1st tap)")

        for _ in range(times - 1):
            build_number.click()
            time.sleep(0.3)

        log.info(f"Build Number tapped {times} times")

    def open_system_developer_options(self) -> None:
        """From the Settings home screen, navigate System -> Developer
        options, and confirm the USB debugging row is present."""
        self.tap_with_scroll(self.system, "System")
        self.tap_with_scroll(self.developer_options, "Developer options")

        usb_debugging_row = self.find_with_scroll(self.usb_debugging)
        assert usb_debugging_row.is_displayed(), "USB Debugging option is not visible"

    # -- state checks (ADB ground truth) ----------------------------------
    def is_developer_options_enabled(self) -> bool:
        return self.adb.is_developer_options_enabled()

    def is_usb_debugging_enabled(self) -> bool:
        return self.adb.is_usb_debugging_enabled()

    def open_connection_option(self):
        """
        Step-1:
        Step-2:
        """
        pass



