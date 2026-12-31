"""
Centralized, environment-driven configuration for the whole framework.

Values are sourced from (in order of precedence): real OS environment
variables (as set by CI / Azure DevOps pipeline variables) > a local
`.env` file (loaded via python-dotenv, for local development) > the
defaults below. Never hardcode secrets here — see `.env.example`.
"""

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import dotenv_values, load_dotenv

load_dotenv()

_ENV_FALLBACK_FILE = Path(__file__).resolve().parent.parent / "env"
if not os.getenv("PORTAL_USERNAME") and _ENV_FALLBACK_FILE.is_file():
    for _key, _val in dotenv_values(_ENV_FALLBACK_FILE).items():
        if _val is not None and not _key.startswith("MOBILE_"):
            os.environ.setdefault(_key, _val)


def _bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _int(name: str, default: int) -> int:
    value = os.getenv(name)
    return int(value) if value else default


def _csv(name: str) -> tuple[str, ...]:
    value = os.getenv(name, "")
    return tuple(item.strip() for item in value.split(",") if item.strip())


@dataclass(frozen=True)
class WebSettings:
    base_url: str = field(default_factory=lambda: os.getenv("BASE_URL", "https://dashboard.iot.stg.balloonemm.us/"))
    username: str = field(default_factory=lambda: os.getenv("PORTAL_USERNAME", ""))
    password: str = field(default_factory=lambda: os.getenv("PORTAL_PASSWORD", ""))
    browser: str = field(default_factory=lambda: os.getenv("BROWSER", "chromium"))
    headless: bool = field(default_factory=lambda: _bool("HEADLESS", True))
    slow_mo: int = field(default_factory=lambda: _int("SLOW_MO", 0))
    viewport_width: int = field(default_factory=lambda: _int("VIEWPORT_WIDTH", 1440))
    viewport_height: int = field(default_factory=lambda: _int("VIEWPORT_HEIGHT", 900))
    action_timeout_ms: int = field(default_factory=lambda: _int("ACTION_TIMEOUT_MS", 30_000))
    navigation_timeout_ms: int = field(default_factory=lambda: _int("NAVIGATION_TIMEOUT_MS", 60_000))
    trace_mode: str = field(default_factory=lambda: os.getenv("TRACE_MODE", "retain-on-failure"))
    ignore_https_errors: bool = field(default_factory=lambda: _bool("IGNORE_HTTPS_ERRORS", True))


@dataclass(frozen=True)
class MobileSettings:
    platform: str = field(default_factory=lambda: os.getenv("MOBILE_PLATFORM", "android"))
    appium_server_url: str = field(default_factory=lambda: os.getenv("APPIUM_SERVER_URL", "http://127.0.0.1:4723"))
    device_name: str = field(default_factory=lambda: os.getenv("MOBILE_DEVICE_NAME", ""))
    platform_version: str = field(default_factory=lambda: os.getenv("MOBILE_PLATFORM_VERSION", ""))
    udid: str = field(default_factory=lambda: os.getenv("MOBILE_UDID", ""))
    app_package: str = field(default_factory=lambda: os.getenv("MOBILE_APP_PACKAGE", ""))
    app_activity: str = field(default_factory=lambda: os.getenv("MOBILE_APP_ACTIVITY", ""))
    bundle_id: str = field(default_factory=lambda: os.getenv("MOBILE_BUNDLE_ID", ""))
    implicit_wait_s: int = field(default_factory=lambda: _int("MOBILE_IMPLICIT_WAIT_S", 10))
    explicit_wait_s: int = field(default_factory=lambda: _int("MOBILE_EXPLICIT_WAIT_S", 20))


@dataclass(frozen=True)
class TestDataSettings:
    web_test_policy_name: str = field(default_factory=lambda: os.getenv("WEB_TEST_POLICY_NAME", "Automation-Policy-1"))
    web_test_component_name: str = field(default_factory=lambda: os.getenv("WEB_TEST_COMPONENT_NAME", "Automation-Policy-Comp-1"))
    e2e_test_policy_name: str = field(default_factory=lambda: os.getenv("E2E_TEST_POLICY_NAME", "Automation-E2E-Sync-1"))
    e2e_test_component_name: str = field(default_factory=lambda: os.getenv("E2E_TEST_COMPONENT_NAME", "Automation-E2E-Sync-1"))
    policy_name: str = field(default_factory=lambda: os.getenv("POLICY_NAME", "").strip())
    kiosk_component_name: str = field(default_factory=lambda: os.getenv("KIOSK_COMPONENT_NAME", "").strip())
    app_component_name: str = field(default_factory=lambda: os.getenv("APP_COMPONENT_NAME", "").strip())
    kiosk_whitelisted_apps: tuple[str, ...] = field(default_factory=lambda: _csv("KIOSK_WHITELISTED_APPS"))
    kiosk_start_time: str = field(default_factory=lambda: os.getenv("KIOSK_START_TIME", "").strip())
    kiosk_end_time: str = field(default_factory=lambda: os.getenv("KIOSK_END_TIME", "").strip())
    kiosk_default_pin: str = field(default_factory=lambda: os.getenv("KIOSK_DEFAULT_PIN", "").strip())
    kiosk_exit_pin: str = field(default_factory=lambda: os.getenv("KIOSK_EXIT_PIN", "").strip())
    general_component_name: str = field(default_factory=lambda: os.getenv("GENERAL_COMPONENT_NAME", "").strip())
    contact_transfer_file: str = field(default_factory=lambda: os.getenv("CONTACT_TRANSFER_FILE", "").strip())
    contact_transfer_files: tuple[str, ...] = field(
        default_factory=lambda: tuple(
            item.strip()
            for item in os.getenv("CONTACT_TRANSFER_FILES", "").replace(";", ",").split(",")
            if item.strip()
        )
    )
    contact_transfer_csv_file: str = field(
        default_factory=lambda: os.getenv("CONTACT_TRANSFER_CSV_FILE", "template_prov_contact_transfer.csv").strip()
    )
    contact_transfer_csv_duplicate_file: str = field(
        default_factory=lambda: os.getenv(
            "CONTACT_TRANSFER_CSV_DUPLICATE_FILE", "nchrc_jdbyytt_contacts_dup_v4 (3) 5.csv"
        ).strip()
    )
    contact_transfer_vcf_file: str = field(
        default_factory=lambda: os.getenv("CONTACT_TRANSFER_VCF_FILE", "mvgos_aman_1 (2) 5.vcf").strip()
    )
    contact_transfer_vcf_duplicate_file: str = field(
        default_factory=lambda: os.getenv("CONTACT_TRANSFER_VCF_DUPLICATE_FILE", "duplicate_contacts_test.vcf").strip()
    )
    contact_transfer_mdb_file: str = field(
        default_factory=lambda: os.getenv("CONTACT_TRANSFER_MDB_FILE", "ECSDatabase (2).mdb").strip()
    )
    contact_transfer_mdb_duplicate_file: str = field(
        default_factory=lambda: os.getenv("CONTACT_TRANSFER_MDB_DUPLICATE_FILE", "Contacts_DuplicateTest.mdb").strip()
    )
    contact_transfer_mdb_contacts_type: str = field(
        default_factory=lambda: os.getenv("CONTACT_TRANSFER_MDB_CONTACTS_TYPE", "Device Contacts").strip()
    )
    contact_transfer_mdb_name_column: str = field(
        default_factory=lambda: os.getenv("CONTACT_TRANSFER_MDB_NAME_COLUMN", "Contact Name").strip()
    )
    contact_transfer_mdb_number_column: str = field(
        default_factory=lambda: os.getenv("CONTACT_TRANSFER_MDB_NUMBER_COLUMN", "Contact Number").strip()
    )
    contact_transfer_mdb_dup_contacts_type: str = field(
        default_factory=lambda: os.getenv("CONTACT_TRANSFER_MDB_DUP_CONTACTS_TYPE", "Contacts").strip()
    )
    contact_transfer_mdb_dup_name_column: str = field(
        default_factory=lambda: os.getenv("CONTACT_TRANSFER_MDB_DUP_NAME_COLUMN", "FirstName").strip()
    )
    contact_transfer_mdb_dup_number_column: str = field(
        default_factory=lambda: os.getenv("CONTACT_TRANSFER_MDB_DUP_NUMBER_COLUMN", "Phone").strip()
    )
    security_component_name: str = field(default_factory=lambda: os.getenv("SECURITY_COMPONENT_NAME", "").strip())
    safeguard_default_pin: str = field(default_factory=lambda: os.getenv("SAFEGUARD_DEFAULT_PIN", "").strip())
    safeguard_pin: str = field(default_factory=lambda: os.getenv("SAFEGUARD_PIN", "").strip())
    factory_reset_pin: str = field(default_factory=lambda: os.getenv("FACTORY_RESET_PIN", "").strip())
    safeguard_pin_timeout: str = field(default_factory=lambda: os.getenv("SAFEGUARD_PIN_TIMEOUT", "").strip())
    safeguard_app_package: str = field(default_factory=lambda: os.getenv("SAFEGUARD_APP_PACKAGE", "").strip())
    safeguard_app_name: str = field(default_factory=lambda: os.getenv("SAFEGUARD_APP_NAME", "").strip())
    stealth_brightness: str = field(default_factory=lambda: os.getenv("STEALTH_BRIGHTNESS", "").strip())
    stealth_media_volume: str = field(default_factory=lambda: os.getenv("STEALTH_MEDIA_VOLUME", "").strip())
    stealth_alarm_volume: str = field(default_factory=lambda: os.getenv("STEALTH_ALARM_VOLUME", "").strip())
    stealth_ring_volume: str = field(default_factory=lambda: os.getenv("STEALTH_RING_VOLUME", "").strip())
    stealth_notification_volume: str = field(default_factory=lambda: os.getenv("STEALTH_NOTIFICATION_VOLUME", "").strip())


@dataclass(frozen=True)
class Settings:
    env: str = field(default_factory=lambda: os.getenv("TEST_ENV", "staging"))
    web: WebSettings = field(default_factory=WebSettings)
    mobile: MobileSettings = field(default_factory=MobileSettings)
    test_data: TestDataSettings = field(default_factory=TestDataSettings)
    screenshot_dir: str = field(default_factory=lambda: os.getenv("SCREENSHOT_DIR", "reports/screenshots"))
    trace_dir: str = field(default_factory=lambda: os.getenv("TRACE_DIR", "reports/traces"))
    log_dir: str = field(default_factory=lambda: os.getenv("LOG_DIR", "reports/logs"))
    udid: str = field(default_factory=lambda: os.getenv("MOBILE_UDID", ""))


settings = Settings()
