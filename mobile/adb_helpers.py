"""Thin wrappers around the `adb` CLI — device discovery and ground-truth
system-settings checks that don't depend on any UI locators.

Reading `global` settings via `adb shell settings get` is more reliable than
scraping a Settings-app switch widget: it reflects the actual OS state
regardless of OEM UI differences, and needs no Appium session at all.
"""

import subprocess

from utils.logger import get_logger

log = get_logger("mobile.adb_helpers")


def get_connected_device_id() -> str:
    """Return the first authorized, connected Android device's serial.

    Raises RuntimeError with a clear message if none is found — callers
    (e.g. `driver_factory`) decide whether that should skip or fail a test.
    """
    result = subprocess.run(["adb", "devices"], capture_output=True, text=True)
    lines = result.stdout.strip().split("\n")[1:]

    for line in lines:
        if line.strip() and "device" in line and "unauthorized" not in line:
            device_id = line.split()[0]
            log.info(f"Auto-detected connected device: {device_id}")
            return device_id

    raise RuntimeError(
        "No authorized Android device found via `adb devices`. Connect a "
        "device (and accept the USB debugging authorization prompt on it) "
        "or set MOBILE_DEVICE_NAME/MOBILE_UDID explicitly in .env."
    )


def run_adb(device_id: str, *args: str) -> str:
    """Run `adb -s <device_id> <args>` and return its stripped stdout."""
    result = subprocess.run(["adb", "-s", device_id, *args], capture_output=True, text=True)
    return result.stdout.strip()


def is_developer_options_enabled(device_id: str) -> bool:
    value = run_adb(device_id, "shell", "settings", "get", "global", "development_settings_enabled")
    return value == "1"


def is_usb_debugging_enabled(device_id: str) -> bool:
    value = run_adb(device_id, "shell", "settings", "get", "global", "adb_enabled")
    return value == "1"
