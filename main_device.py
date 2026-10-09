import time
import subprocess
import pytest

from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy


# ----------------------------------------------------
# Device Detection
# ----------------------------------------------------
def get_connected_device_id():
    result = subprocess.run(
        ["adb", "devices"],
        capture_output=True,
        text=True
    )

    lines = result.stdout.strip().split("\n")[1:]

    for line in lines:
        if line.strip() and "device" in line and "unauthorized" not in line:
            return line.split()[0]

    raise Exception(
        "No authorized Android device found."
    )


DEVICE_ID = get_connected_device_id()


# ----------------------------------------------------
# Driver factory
# ----------------------------------------------------
def create_driver():
    options = UiAutomator2Options()
    options.platform_name = "Android"
    options.device_name = DEVICE_ID
    options.udid = DEVICE_ID
    options.automation_name = "UiAutomator2"
    options.no_reset = True

    drv = webdriver.Remote(
        "http://127.0.0.1:4723",
        options=options
    )

    drv.implicitly_wait(10)

    print(f"Connected Device : {DEVICE_ID}")

    return drv


# ----------------------------------------------------
# ADB Helpers
# ----------------------------------------------------
def run_adb(*args):
    result = subprocess.run(
        ["adb", "-s", DEVICE_ID, *args],
        capture_output=True,
        text=True
    )
    return result.stdout.strip()


def is_developer_options_enabled():
    value = run_adb(
        "shell",
        "settings",
        "get",
        "global",
        "development_settings_enabled"
    )
    return value == "1"


def is_usb_debugging_enabled():
    value = run_adb(
        "shell",
        "settings",
        "get",
        "global",
        "adb_enabled"
    )
    return value == "1"


# ----------------------------------------------------
# Navigation Helpers
# ----------------------------------------------------
def open_settings(driver):
    run_adb(
        "shell",
        "am",
        "start",
        "-n",
        "com.android.settings/.Settings"
    )
    time.sleep(2)


def tap_with_scroll(driver, selector):

    scrollable_selector = (
        f'new UiScrollable(new UiSelector().scrollable(true))'
        f'.scrollIntoView({selector})'
    )

    element = driver.find_element(
        AppiumBy.ANDROID_UIAUTOMATOR,
        scrollable_selector
    )

    element.click()
    time.sleep(1)

    return element


def is_text_present(driver, text):

    try:
        driver.find_element(
            AppiumBy.ANDROID_UIAUTOMATOR,
            f'new UiSelector().text("{text}")'
        )
        return True
    except Exception:
        return False


# ----------------------------------------------------
# Selectors
# ----------------------------------------------------
ABOUT_PHONE_SELECTOR = 'new UiSelector().text("About phone")'
SOFTWARE_INFO_SELECTOR = 'new UiSelector().text("Software information")'
BUILD_NUMBER_SELECTOR = 'new UiSelector().text("Build number")'

SYSTEM_SELECTOR = 'new UiSelector().text("System")'
DEVELOPER_OPTIONS_SELECTOR = 'new UiSelector().text("Developer options")'
USB_DEBUGGING_SELECTOR = 'new UiSelector().text("USB debugging")'


# ----------------------------------------------------
# Test
# ----------------------------------------------------
def test_verify_developer_option_and_usb_debugging(driver):

    print("\n========= TEST START =========")

    # -----------------------------------------
    # Step 1
    # Open Settings
    # -----------------------------------------
    open_settings(driver)

    # -----------------------------------------
    # Step 2
    # Scroll and click About phone
    # -----------------------------------------
    tap_with_scroll(driver, ABOUT_PHONE_SELECTOR)

    # Some OEMs place Build Number under
    # Software Information
    if (
        not is_text_present(driver, "Build number")
        and is_text_present(driver, "Software information")
    ):
        tap_with_scroll(driver, SOFTWARE_INFO_SELECTOR)

    # -----------------------------------------
    # Step 3
    # Click Build Number 6 times
    # -----------------------------------------
    build_number = tap_with_scroll(
        driver,
        BUILD_NUMBER_SELECTOR
    )

    for i in range(6):
        build_number.click()
        time.sleep(0.3)

    print("Build Number tapped 6 times")

    # -----------------------------------------
    # Step 4
    # Return to Settings Home
    # -----------------------------------------
    open_settings(driver)

    # -----------------------------------------
    # Step 5
    # Scroll and click System
    # -----------------------------------------
    tap_with_scroll(driver, SYSTEM_SELECTOR)

    # -----------------------------------------
    # Step 6
    # Scroll and click Developer Options
    # -----------------------------------------
    tap_with_scroll(driver, DEVELOPER_OPTIONS_SELECTOR)

    # -----------------------------------------
    # Step 7
    # Scroll and verify USB Debugging
    # -----------------------------------------
    usb_debugging_element = driver.find_element(
        AppiumBy.ANDROID_UIAUTOMATOR,
        f'new UiScrollable(new UiSelector().scrollable(true))'
        f'.scrollIntoView({USB_DEBUGGING_SELECTOR})'
    )

    assert usb_debugging_element.is_displayed(), \
        "USB Debugging option is not visible"

    if is_usb_debugging_enabled():
        print("USB Debugging is ENABLED")
    else:
        print("USB Debugging is DISABLED")

    if is_developer_options_enabled():
        print("Developer Options is ENABLED")
    else:
        print("Developer Options is DISABLED")

    print("========= TEST END =========")

if __name__ == "__main__":

    driver = create_driver()

    try:
        test_verify_developer_option_and_usb_debugging(driver)
    finally:
        driver.quit()
