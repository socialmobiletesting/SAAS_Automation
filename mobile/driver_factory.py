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
    driver = webdriver.Remote(settings.mobile.appium_server_url, options=options)
    driver.implicitly_wait(settings.mobile.implicit_wait_s)
    return driver
