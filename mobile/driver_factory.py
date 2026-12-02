"""Builds an Appium `webdriver.Remote` from the JSON capability files in
`mobile/capabilities/`, merged with env-driven overrides from `config.settings`
so a real device/app can be wired up later purely via `.env` — no code
changes required.
"""

import json
import os

from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.options.ios import XCUITestOptions

from config import settings
from mobile import adb_helpers
from utils.logger import get_logger

log = get_logger("mobile.driver_factory")

_CAPABILITIES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "capabilities")

_PLACEHOLDER_PREFIX = "__TODO_"


def _load_capabilities(platform: str) -> dict:
    path = os.path.join(_CAPABILITIES_DIR, f"{platform}.json")
    with open(path, "r", encoding="utf-8") as fh:
        caps = json.load(fh)
    caps.pop("_comment", None)
    return caps


def _apply_env_overrides(caps: dict, platform: str) -> dict:
    """Merge env-driven device identifiers into the loaded capabilities.

    `appPackage`/`appActivity` (Android) and `bundleId` (iOS) stay unset
    unless provided — there's no specific app under test here, just the
    device's Settings screen, so the driver attaches to whatever's already
    on-screen instead of launching a particular app.
    """
    mobile = settings.mobile
    overrides = {
        "appium:deviceName": mobile.device_name,
        "appium:platformVersion": mobile.platform_version,
        "appium:udid": mobile.udid,
    }
    if platform == "android":
        overrides["appium:appPackage"] = mobile.app_package
        overrides["appium:appActivity"] = mobile.app_activity
    else:
        overrides["appium:bundleId"] = mobile.bundle_id

    for key, value in overrides.items():
        if value:
            caps[key] = value
    return caps


def _has_unfilled_placeholders(caps: dict) -> list:
    return [k for k, v in caps.items() if isinstance(v, str) and v.startswith(_PLACEHOLDER_PREFIX)]


def create_driver() -> "webdriver.Remote":
    """Create and return an Appium driver for `settings.mobile.platform`.

    Raises RuntimeError with a clear message (never a cryptic connection
    error) when capabilities still contain unfilled TODO placeholders — the
    `mobile_driver` fixture catches this and skips the test instead of
    failing the whole run.
    """
    platform = settings.mobile.platform.lower()
    if platform not in {"android", "ios"}:
        raise ValueError(f"Unsupported MOBILE_PLATFORM: {platform!r} (expected 'android' or 'ios')")

    caps = _load_capabilities(platform)
    caps = _apply_env_overrides(caps, platform)

    if platform == "android":
        if not settings.mobile.device_name and not settings.mobile.udid:
            device_id = adb_helpers.get_connected_device_id()
            caps["appium:deviceName"] = device_id
            caps["appium:udid"] = device_id
            log.info(f"MOBILE_DEVICE_NAME/MOBILE_UDID not set — auto-detected device '{device_id}' via adb.")

        if not settings.mobile.platform_version and str(caps.get("appium:platformVersion", "")).startswith(_PLACEHOLDER_PREFIX):
            target_device = caps.get("appium:udid") or caps.get("appium:deviceName")
            if target_device and not str(target_device).startswith(_PLACEHOLDER_PREFIX):
                caps["appium:platformVersion"] = adb_helpers.get_device_platform_version(target_device)

    missing = _has_unfilled_placeholders(caps)
    if missing:
        raise RuntimeError(
            f"Mobile capabilities for '{platform}' are not configured: {missing}. "
            f"Set the corresponding MOBILE_* env vars or edit mobile/capabilities/{platform}.json "
            f"once a device and EMM agent app are available."
        )

    options_cls = UiAutomator2Options if platform == "android" else XCUITestOptions
    options = options_cls().load_capabilities(caps)

    log.info(f"Starting Appium session on '{platform}' via {settings.mobile.appium_server_url}")
    try:
        driver = webdriver.Remote(settings.mobile.appium_server_url, options=options)
    except Exception as exc:
        if platform == "android" and "io.appium.settings" in str(exc) and not caps.get("appium:skipDeviceInitialization"):
            log.warning(
                "Appium could not start io.appium.settings (likely restricted by Kiosk mode); "
                "retrying with appium:skipDeviceInitialization=True."
            )
            caps["appium:skipDeviceInitialization"] = True
            driver = webdriver.Remote(
                settings.mobile.appium_server_url,
                options=options_cls().load_capabilities(caps),
            )
        else:
            raise
    driver.implicitly_wait(settings.mobile.implicit_wait_s)

    # Stashed for ADB-based checks (mobile.adb_helpers) that need the
    # device's serial/UDID directly — Appium's own capabilities response
    # doesn't reliably echo it back under a single consistent key.
    driver.test_device_id = caps.get("appium:udid")

    return driver
