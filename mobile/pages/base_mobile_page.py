"""Base class for all Appium Page Objects — mirrors pages.base_page.BasePage
so web and mobile page objects feel the same to a test author."""

import allure
from appium.webdriver.webdriver import WebDriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from config import settings
from utils.logger import get_logger

log = get_logger("mobile.pages")


class BaseMobilePage:
    def __init__(self, driver: WebDriver):
        self.driver = driver
        self.wait = WebDriverWait(driver, settings.mobile.explicit_wait_s)

    def find(self, by: str, value: str):
        return self.driver.find_element(by, value)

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
