"""Shared fixtures for the whole suite: Playwright browser/context/page,
page-object factories, the Appium mobile driver, and the failure-capture
hook that attaches screenshots + traces to Allure automatically.
"""

import os

import allure
import pytest
from playwright.sync_api import sync_playwright

from config import settings
from pages.dashboard_page import DashboardPage
from pages.devices_page import DevicesPage
from pages.login_page import LoginPage
from pages.management_page import ManagementPage
from pages.policies_page import PoliciesPage
from pages.policy_components_page import PolicyComponentsPage
from utils.logger import get_logger

log = get_logger("conftest")


# ---------------------------------------------------------------------------
# pytest configuration
# ---------------------------------------------------------------------------
def pytest_configure(config):
    for path in (settings.screenshot_dir, settings.trace_dir, settings.log_dir):
        os.makedirs(path, exist_ok=True)


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_makereport(item, call):
    """Stash the test outcome on the item so function-scoped fixtures can
    tell, during their own teardown, whether the test failed."""
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)


# ---------------------------------------------------------------------------
# Playwright (web) fixtures
# ---------------------------------------------------------------------------
@pytest.fixture(scope="session")
def playwright_instance():
    with sync_playwright() as p:
        yield p


@pytest.fixture(scope="session")
def browser(playwright_instance):
    browser_type = getattr(playwright_instance, settings.web.browser)
    browser = browser_type.launch(headless=settings.web.headless, slow_mo=settings.web.slow_mo)
    yield browser
    browser.close()


@pytest.fixture
def context(browser):
    context = browser.new_context(
        viewport={"width": settings.web.viewport_width, "height": settings.web.viewport_height},
        ignore_https_errors=settings.web.ignore_https_errors,
    )
    context.set_default_timeout(settings.web.action_timeout_ms)
    context.set_default_navigation_timeout(settings.web.navigation_timeout_ms)
    context.tracing.start(screenshots=True, snapshots=True, sources=True)
    yield context
    context.close()


@pytest.fixture
def page(context, request):
    page = context.new_page()
    yield page

    failed = getattr(request.node, "rep_call", None) and request.node.rep_call.failed
    trace_name = f"{request.node.name}_trace.zip"
    trace_path = os.path.join(settings.trace_dir, trace_name)

    if failed:
        context.tracing.stop(path=trace_path)
        if os.path.exists(trace_path):
            allure.attach.file(trace_path, name="trace", attachment_type=allure.attachment_type.ZIP)
        try:
            from utils.screenshot import capture

            screenshot_path = capture(page, f"FAILURE_{request.node.name}")
            allure.attach.file(screenshot_path, name="failure_screenshot", attachment_type=allure.attachment_type.PNG)
        except Exception as exc:  # pragma: no cover - best-effort diagnostics only
            log.warning(f"Could not capture failure screenshot: {exc}")
    else:
        context.tracing.stop()


# ---------------------------------------------------------------------------
# Page-object fixtures (web)
# ---------------------------------------------------------------------------
@pytest.fixture
def login_page(page):
    return LoginPage(page)


@pytest.fixture
def dashboard_page(page):
    return DashboardPage(page)


@pytest.fixture
def management_page(page):
    return ManagementPage(page)


@pytest.fixture
def devices_page(page):
    return DevicesPage(page)


@pytest.fixture
def policy_components_page(page):
    return PolicyComponentsPage(page)


@pytest.fixture
def policies_page(page):
    return PoliciesPage(page)


@pytest.fixture
def logged_in_page(page, login_page, dashboard_page):
    """A page already authenticated and sitting on the dashboard — saves
    every non-login test from repeating the login steps."""
    login_page.open(settings.web.base_url)
    login_page.login(settings.web.username, settings.web.password)
    dashboard_page.verify_loaded()
    return page


# ---------------------------------------------------------------------------
# Appium (mobile) fixtures
# ---------------------------------------------------------------------------
@pytest.fixture
def mobile_driver():
    """Yields a live Appium driver, or skips the test cleanly when no
    device/Appium server is configured/reachable yet. This keeps mobile and
    e2e tests collectible and CI-safe before real hardware is wired up."""
    from mobile.driver_factory import create_driver

    try:
        driver = create_driver()
    except Exception as exc:
        pytest.skip(f"Mobile driver unavailable, skipping mobile validation: {exc}")
        return

    yield driver
    driver.quit()


@pytest.fixture
def device_settings_page(mobile_driver):
    from mobile.pages.device_settings_page import DeviceSettingsPage

    return DeviceSettingsPage(mobile_driver)
