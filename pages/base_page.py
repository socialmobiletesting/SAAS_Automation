"""Base class for all web Page Objects.

Wraps a Playwright `Page` with logged, consistently-timed actions so
individual page objects stay declarative (locators + intent methods) instead
of repeating `expect(...).to_be_visible(timeout=...)` boilerplate everywhere.
"""

import allure
from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import Locator, Page, expect

from config import settings
from utils.logger import get_logger
from utils.screenshot import capture

log = get_logger("pages")


class BasePage:
    def __init__(self, page: Page):
        self.page = page
        self.timeout = settings.web.action_timeout_ms
        self.nav_timeout = settings.web.navigation_timeout_ms
        self.search_input = page.locator("input[placeholder='Search']")
        self.update_button = page.get_by_role("button", name="Update")

    # -- navigation -----------------------------------------------------
    def goto(self, url: str) -> None:
        log.info(f"Navigating to {url}")
        self.page.goto(url, wait_until="networkidle")

    def wait_for_url(self, pattern: str) -> None:
        self.page.wait_for_url(pattern, timeout=self.nav_timeout)
        log.info(f"Navigated to: {self.page.url}")

    # -- actions ----------------------------------------------------------
    def click(self, locator: Locator, description: str) -> None:
        with allure.step(f"Click {description}"):
            for attempt in range(3):
                try:
                    locator.scroll_into_view_if_needed()
                    expect(locator).to_be_visible(timeout=self.timeout)
                    locator.click()
                    log.info(f"Clicked: {description}")
                    return
                except PlaywrightError as exc:
                    if "not attached to the DOM" in str(exc) and attempt < 2:
                        self.page.wait_for_timeout(250)
                        continue
                    raise

    def fill(self, locator: Locator, value: str, description: str, *, redact: bool = False) -> None:
        shown = "***" if redact else value
        with allure.step(f"Fill {description}"):
            locator.click()
            locator.fill(value)
            log.info(f"Filled {description} with: {shown}")

    def expect_visible(self, locator: Locator, description: str) -> None:
        with allure.step(f"Verify visible: {description}"):
            expect(locator).to_be_visible(timeout=self.timeout)
            log.info(f"Verified visible: {description}")

    def search(self, value: str, description: str = "search box") -> None:
        """Fill the shared table-filter search box (name, IMEI/UDID, etc.)."""
        self.fill(self.search_input, value, description)

    def toggle_switch_on(self, container: Locator, description: str) -> None:
        """Click a `role=switch` element inside `container` only if it is
        currently `aria-checked=false`. Idempotent — safe to call regardless
        of current state."""
        switch = container.locator("[role='switch']")
        container.scroll_into_view_if_needed()
        expect(switch).to_be_visible(timeout=self.timeout)

        if switch.get_attribute("aria-checked") == "false":
            switch.click()
            expect(switch).to_have_attribute("aria-checked", "true", timeout=self.timeout)
            log.info(f"{description}: was OFF — toggled ON.")
        else:
            log.info(f"{description}: already ON — no action needed.")

    def check_if_unchecked(self, container: Locator, description: str) -> None:
        """Click a custom checkbox-like element inside `container` only if
        its `_unchecked_` state class is present. Idempotent."""
        clickable = container.locator("span[tabindex='0']")
        container.scroll_into_view_if_needed()
        expect(clickable).to_be_visible(timeout=self.timeout)

        unchecked_icon = container.locator("span[class*='_unchecked_']")
        if unchecked_icon.count() > 0:
            clickable.click()
            log.info(f"{description}: was unchecked — now checked.")
        else:
            log.info(f"{description}: already checked — no action needed.")

    def toggle_switch_off(self, container: Locator, description: str) -> None:
        """Click a `role=switch` element inside `container` only if it is
        currently `aria-checked=true`. Idempotent — safe to call regardless
        of current state."""
        switch = container.locator("[role='switch']")
        container.scroll_into_view_if_needed()
        expect(switch).to_be_visible(timeout=self.timeout)

        if switch.get_attribute("aria-checked") == "true":
            switch.click()
            expect(switch).to_have_attribute("aria-checked", "false", timeout=self.timeout)
            log.info(f"{description}: was ON — toggled OFF.")
        else:
            log.info(f"{description}: already OFF — no action needed.")

    def uncheck_if_checked(self, container: Locator, description: str) -> None:
        """Click a custom checkbox-like element inside `container` only if
        its `_checked_` state class is present. Idempotent."""
        clickable = container.locator("span[tabindex='0']")
        container.scroll_into_view_if_needed()
        expect(clickable).to_be_visible(timeout=self.timeout)

        checked_icon = container.locator("span[class*='_checked_']")
        if checked_icon.count() > 0:
            clickable.click()
            log.info(f"{description}: was checked — now unchecked.")
        else:
            log.info(f"{description}: already unchecked — no action needed.")

    def screenshot(self, name: str) -> str:
        path = capture(self.page, name)
        allure.attach.file(path, name=name, attachment_type=allure.attachment_type.PNG)
        log.info(f"Screenshot saved: {path}")
        return path



