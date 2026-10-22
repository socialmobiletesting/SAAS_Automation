"""All Appium/device activity for the Android Settings app lives here:
low-level element helpers, the About phone -> Build Number tap sequence that
unlocks Developer Options, and navigation into System -> Developer options.

Developer Options / USB Debugging state checks go through `mobile.adb_helpers`
(reads the real `global` settings values via `adb shell settings get`) rather
than scraping a Settings-app switch widget — more reliable across OEM UI
differences and doesn't depend on any UI locators at all.
"""

import time

import allure
from appium.webdriver.common.appiumby import AppiumBy
from appium.webdriver.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config import settings
from mobile import adb_helpers
from utils.logger import get_logger

log = get_logger("mobile.pages")

ABOUT_PHONE_SELECTOR = 'new UiSelector().text("About phone")'
SOFTWARE_INFO_SELECTOR = 'new UiSelector().text("Software information")'
BUILD_NUMBER_SELECTOR = 'new UiSelector().text("Build number")'

SYSTEM_SELECTOR = 'new UiSelector().text("System")'
DEVELOPER_OPTIONS_SELECTOR = 'new UiSelector().text("Developer options")'
USB_DEBUGGING_SELECTOR = 'new UiSelector().text("USB debugging")'


class SettingsPage:
    def __init__(self, driver: WebDriver, device_id: str):
        self.driver = driver
        self.device_id = device_id
        self.wait = WebDriverWait(driver, settings.mobile.explicit_wait_s)

    # -- low-level element helpers ---------------------------------------
    def find(self, by: str, value: str):
        return self.driver.find_element(by, value)

    def find_with_scroll(self, uiautomator_selector: str):
        """Scroll a scrollable container until the given UiSelector is
        visible and return it, without tapping it."""
        scrollable_selector = (
            f"new UiScrollable(new UiSelector().scrollable(true))"
            f".scrollIntoView({uiautomator_selector})"
        )
        return self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, scrollable_selector)

    def tap_with_scroll(self, uiautomator_selector: str, description: str):
        """Scroll to the given UiSelector and tap it. Returns the element so
        callers can act on it again (e.g. repeated taps on Build number)."""
        with allure.step(f"Scroll to and tap (mobile): {description}"):
            element = self.find_with_scroll(uiautomator_selector)
            element.click()
            log.info(f"Scrolled to and tapped: {description}")
            return element

    def is_text_present(self, text: str) -> bool:
        try:
            self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, f'new UiSelector().text("{text}")')
            return True
        except Exception:
            return False

    def wait_visible(self, by: str, value: str, description: str):
        with allure.step(f"Verify visible (mobile): {description}"):
            element = self.wait.until(EC.visibility_of_element_located((by, value)))
            log.info(f"Verified visible on device: {description}")
            return element

    def tap(self, by: str, value: str, description: str) -> None:
        with allure.step(f"Tap (mobile): {description}"):
            element = self.wait_visible(by, value, description)
            element.click()
            log.info(f"Tapped on device: {description}")

    def screenshot(self, name: str) -> str:
        import os
        from datetime import datetime

        os.makedirs(settings.screenshot_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        path = os.path.join(settings.screenshot_dir, f"mobile_{name}_{timestamp}.png")
        self.driver.get_screenshot_as_file(path)
        allure.attach.file(path, name=name, attachment_type=allure.attachment_type.PNG)
        log.info(f"Mobile screenshot saved: {path}")
        return path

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
