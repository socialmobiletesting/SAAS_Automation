"""Base class for all mobile Page Objects (Appium/Android).

Wraps an Appium `WebDriver` with logged, consistently-timed actions so
individual page objects stay declarative (selectors + intent methods)
instead of repeating find/wait/tap boilerplate everywhere. Mirrors
`pages.base_page.BasePage` on the web side.
"""

import os
from datetime import datetime

import allure
from appium.webdriver.common.appiumby import AppiumBy
from appium.webdriver.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config import settings
from mobile.adb_helpers import AdbClient
from utils.logger import get_logger

log = get_logger("mobile.pages")


class MobileBasePage:
    def __init__(self, driver: WebDriver, device_id: str):
        self.driver = driver
        self.device_id = device_id
        self.wait = WebDriverWait(driver, settings.mobile.explicit_wait_s)
        self.adb = AdbClient(device_id)

    # -- low-level element helpers ---------------------------------------
    def find(self, by: str, value: str):
        return self.driver.find_element(by, value)

    def find_with_scroll(self, uiautomator_selector: str, description: str | None = None):
        """Scroll a scrollable container until the given UiSelector is
        visible and return it, without tapping it."""
        scrollable_selector = (
            f"new UiScrollable(new UiSelector().scrollable(true))"
            f".scrollIntoView({uiautomator_selector})"
        )
        return self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, scrollable_selector)

    def tap_with_scroll(self, uiautomator_selector: str, description: str):
        """Scroll to the given UiSelector and tap it. Returns the element so
        callers can act on it again (e.g. repeated taps)."""
        with allure.step(f"Scroll to and tap (mobile): {description}"):
            element = self.find_with_scroll(uiautomator_selector)
            
            log.info(f"text={element.text}")
            log.info(f"class={element.get_attribute('className')}")
            log.info(f"clickable={element.get_attribute('clickable')}")

            element.click()
            log.info(f"Scrolled to and tapped: {description}")
            return element

    def tap_uiautomator(self, uiautomator_selector: str, description: str):
        """Tap an element located via a raw UiAutomator2 selector, without
        scrolling first — use `tap_with_scroll` instead when the element
        might be off-screen. Hardcodes `AppiumBy.ANDROID_UIAUTOMATOR` the
        same way `find_with_scroll`/`tap_with_scroll` do, since that's the
        only strategy this selector syntax is valid under."""
        with allure.step(f"Tap (mobile): {description}"):
            element = self.wait_visible(AppiumBy.ANDROID_UIAUTOMATOR, uiautomator_selector, description)
            element.click()
            log.info(f"Tapped: {description}")
            return element

    def is_text_present(self, text: str) -> bool:
        try:
            self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, f'new UiSelector().text("{text}")')
            return True
        except Exception:
            return False

    def is_element_present(self, uiautomator_selector: str) -> bool:
        """Like `is_text_present`, but for an already-built UiAutomator2
        selector (e.g. a resourceId lookup) instead of a plain text match."""
        try:
            return self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, uiautomator_selector).is_displayed()
        except Exception:
            return False

    def is_element_present_fast(self, uiautomator_selector: str, timeout_s: float = 0.2) -> bool:
        """Non-blocking visibility check using temporary `timeout_s` implicit wait."""
        self.driver.implicitly_wait(timeout_s)
        try:
            return self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, uiautomator_selector).is_displayed()
        except Exception:
            return False
        finally:
            self.driver.implicitly_wait(settings.mobile.implicit_wait_s)

    def is_text_present_fast(self, text: str, timeout_s: float = 0.2) -> bool:
        """Non-blocking text visibility check using temporary `timeout_s` implicit wait."""
        return self.is_element_present_fast(f'new UiSelector().text("{text}")', timeout_s=timeout_s)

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
        os.makedirs(settings.screenshot_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        path = os.path.join(settings.screenshot_dir, f"mobile_{name}_{timestamp}.png")
        self.driver.get_screenshot_as_file(path)
        allure.attach.file(path, name=name, attachment_type=allure.attachment_type.PNG)
        log.info(f"Mobile screenshot saved: {path}")
        return path
