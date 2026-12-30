"""Thin object-oriented wrapper around the `adb` CLI.

`AdbClient` wraps a single device's serial so callers don't have to thread
`device_id` through every call — the same idea as `pages.base_page.BasePage`
wrapping a Playwright `page` and `mobile.pages.mobile_base_page.MobileBasePage`
wrapping an Appium `driver`. `get_connected_device_id()` stays a free
function since it runs before any device_id (or AdbClient) exists.

Reading `global` settings (and sending keyevents) this way is more reliable
than scraping a Settings-app switch widget: it reflects the actual OS state
regardless of OEM UI differences, and needs no Appium session at all.
"""


import os
import re
import subprocess
from datetime import datetime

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


def get_device_platform_version(device_id: str) -> str:
    """Return the Android release version (e.g. '14') for `device_id` via adb."""
    version = AdbClient(device_id).run("shell", "getprop", "ro.build.version.release")
    if not version:
        raise RuntimeError(
            f"Could not detect Android platformVersion via adb for device '{device_id}'. "
            "Set MOBILE_PLATFORM_VERSION explicitly in .env."
        )
    log.info(f"MOBILE_PLATFORM_VERSION not set — auto-detected '{version}' via adb.")
    return version


# Android keyevent codes for `adb shell input keyevent <code>`, keyed by a
# plain-English name so callers don't have to look up codes themselves.
KEYCODES = {
    "home": 3,
    "back": 4,
    "call": 5,
    "end_call": 6,
    "power": 26,
    "camera": 27,
    "volume_up": 24,
    "volume_down": 25,
    "mute": 91,
    "menu": 82,
    "search": 84,
    "notification_panel": 83,
    "recent_apps": 187,
    "enter": 66,
    "backspace": 67,
    "escape": 111,
    "dpad_up": 19,
    "dpad_down": 20,
    "dpad_left": 21,
    "dpad_right": 22,
    "dpad_center": 23,
    "tab": 61,
    "space": 62,
    "soft_left": 361,
    "soft_right": 362,
}


class AdbClient:
    """Ground-truth device access for one connected device, via `adb -s <device_id>`."""

    def __init__(self, device_id: str):
        self.device_id = device_id

    def run(self, *args: str) -> str:
        """Run `adb -s <device_id> <args>` and return its stripped stdout."""
        result = subprocess.run(
            ["adb", "-s", self.device_id, *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        return (result.stdout or "").strip()

    def is_developer_options_enabled(self) -> bool:
        value = self.run("shell", "settings", "get", "global", "development_settings_enabled")
        return value == "1"

    def is_usb_debugging_enabled(self) -> bool:
        value = self.run("shell", "settings", "get", "global", "adb_enabled")
        return value == "1"

    def press_key(self, key: str) -> None:
        """Send an Android keyevent by name, e.g. adb.press_key("home").

        Accepts any name from KEYCODES, or a raw numeric code as a string
        (e.g. "3"), for one-off keys not in the table.
        """
        if key.lower() in KEYCODES:
            code = KEYCODES[key.lower()]
        elif key.isdigit():
            code = int(key)
        else:
            raise ValueError(f"Unknown key '{key}'. Known keys: {', '.join(sorted(KEYCODES))}")

        self.run("shell", "input", "keyevent", str(code))
        log.info(f"Sent keyevent '{key}' ({code}) to {self.device_id}")

    def force_stop(self, package_name: str) -> None:
        """Force-stop an app via `adb shell am force-stop <package_name>`."""
        self.run("shell", "am", "force-stop", package_name)
        log.info(f"Force-stopped '{package_name}' on {self.device_id}")

    def get_device_time(self) -> datetime:
        """Return the device's current local date/time via `adb shell date`."""
        raw = self.run("shell", "date", "+%Y-%m-%dT%H:%M:%S")
        try:
            return datetime.strptime(raw, "%Y-%m-%dT%H:%M:%S")
        except ValueError as exc:
            raise RuntimeError(f"Could not parse device time from adb: {raw!r}") from exc

    def get_device_locale(self) -> str:
        """Return the active device locale (e.g. 'es-US', 'en-US')."""
        locale = self.run("shell", "getprop", "persist.sys.locale")
        if not locale:
            locales = self.run("shell", "settings", "get", "system", "system_locales")
            if locales and locales != "null":
                locale = locales.split(",")[0].strip()
        if not locale:
            locale = self.run("shell", "getprop", "ro.product.locale")
        return locale

    @staticmethod
    def _parse_notification_records(
        dump: str,
        package_name: str | None = None,
        include_ongoing: bool = True,
    ) -> list[dict]:
        """Parse `NotificationRecord(...)` entries from `dumpsys notification --noredact`."""
        records = []
        for block in dump.split("NotificationRecord(")[1:]:
            header = block.splitlines()[0]
            pkg_match = re.search(r"\bpkg=([^\s]+)", header)
            pkg = pkg_match.group(1) if pkg_match else ""
            if package_name is not None and pkg != package_name:
                continue

            flags_match = re.search(r"\bflags=([^\s\n]+)", block)
            flags = flags_match.group(1) if flags_match else ""
            is_ongoing = any(
                flag in flags for flag in ("ONGOING_EVENT", "FOREGROUND_SERVICE", "NO_CLEAR")
            )
            if not include_ongoing and is_ongoing:
                continue

            key_match = re.search(r"\bkey=([^\s\n]+)", block)
            cat_match = re.search(r"\bcategory=([^\s\n)]+)", block)
            icon_match = re.search(r"\bicon=(Icon\([^\n]+?\))", block)
            when_match = re.search(r"\bwhen=([^\s\n]+)", block)
            title_match = re.search(r"android\.title(?:\.big)?=String \(([^\n]*)\)", block)
            text_match = re.search(r"android\.text=String \(([^\n]*)\)", block)
            big_text_match = re.search(r"android\.bigText=String \(([^\n]*)\)", block)
            prog_match = re.search(r"android\.progress=Integer \((\d+)\)", block)
            prog_max_match = re.search(r"android\.progressMax=Integer \((\d+)\)", block)
            records.append(
                {
                    "package": pkg,
                    "key": key_match.group(1) if key_match else "",
                    "flags": flags,
                    "ongoing": is_ongoing,
                    "category": cat_match.group(1) if cat_match else "",
                    "icon": icon_match.group(1) if icon_match else "",
                    "when": when_match.group(1) if when_match else "",
                    "title": title_match.group(1) if title_match else "",
                    "text": text_match.group(1) if text_match else "",
                    "big_text": big_text_match.group(1) if big_text_match else "",
                    "progress": int(prog_match.group(1)) if prog_match else None,
                    "progress_max": int(prog_max_match.group(1)) if prog_max_match else None,
                    "has_cancel": '"Cancel" ->' in block,
                }
            )
        return records

    def get_package_notifications(self, package_name: str) -> list[dict]:
        """Return parsed active NotificationRecord entries for `package_name`."""
        dump = self.run("shell", "dumpsys", "notification", "--noredact")
        return self._parse_notification_records(dump, package_name=package_name, include_ongoing=True)

    def get_all_notifications(self, include_ongoing: bool = True) -> list[dict]:
        """Return all parsed active NotificationRecord entries from the device."""
        dump = self.run("shell", "dumpsys", "notification", "--noredact")
        return self._parse_notification_records(dump, package_name=None, include_ongoing=include_ongoing)

    def is_bluetooth_enabled(self) -> bool:
        """Return True if Bluetooth is enabled on the device."""
        return self.run("shell", "settings", "get", "global", "bluetooth_on") == "1"

    def is_bluetooth_discovering(self) -> bool:
        """Return True when Android BluetoothAdapter reports active discovery/scanning."""
        dump = self.run("shell", "dumpsys", "bluetooth_manager")
        return bool(re.search(r"Discovering:\s*true", dump, flags=re.IGNORECASE))

    def ensure_download_file(self, local_path: str, *alternate_names: str) -> str:
        """Ensure `local_path` (or one of `alternate_names`) is in `/storage/emulated/0/Download/`, pushing if absent."""
        basename = os.path.basename(local_path)
        listing = self.run("shell", "ls", "/storage/emulated/0/Download/")
        available = {line.strip() for line in listing.splitlines() if line.strip()}
        for candidate in (basename, *alternate_names):
            if candidate in available:
                return candidate
        assert os.path.isfile(local_path), f"Local file not found to push to device: {local_path!r}"
        remote_path = f"/storage/emulated/0/Download/{basename}"
        subprocess.run(["adb", "-s", self.device_id, "push", local_path, remote_path], check=True)
        self.run(
            "shell",
            "am",
            "broadcast",
            "-a",
            "android.intent.action.MEDIA_SCANNER_SCAN_FILE",
            "-d",
            f"file://{remote_path}",
        )
        log.info(f"Pushed '{basename}' to {remote_path} on {self.device_id}.")
        return basename

    def get_device_contacts(self) -> list[dict[str, str]]:
        """Query device Android Contacts provider for `(display_name, number)` rows."""
        out = self.run(
            "shell",
            "content",
            "query",
            "--uri",
            "content://com.android.contacts/data/phones",
            "--projection",
            "display_name:data1",
        )
        contacts: list[dict[str, str]] = []
        for line in out.splitlines():
            name_m = re.search(r"display_name=([^,]+)", line)
            num_m = re.search(r"data1=([^,]+)", line)
            if name_m or num_m:
                contacts.append({
                    "name": (name_m.group(1) if name_m else "").strip(),
                    "number": (num_m.group(1) if num_m else "").strip(),
                })
        return contacts

    def count_device_contacts(self) -> int:
        """Return the number of contacts currently stored in Android Contacts provider."""
        out = self.run(
            "shell",
            "content",
            "query",
            "--uri",
            "content://com.android.contacts/contacts",
            "--projection",
            "_id",
        )
        return sum(1 for line in out.splitlines() if "Row:" in line)

    def clear_device_contacts(self) -> int:
        """Delete all existing contacts on device if present, verify 0 remain, and return deleted count."""
        before = self.count_device_contacts()
        if before > 0:
            self.run("shell", "content", "delete", "--uri", "content://com.android.contacts/raw_contacts")
            after = self.count_device_contacts()
            assert after == 0, f"Expected 0 contacts after cleanup, found {after}"
            log.info(f"Deleted {before} existing contact(s) on {self.device_id}; Contacts is now empty (0).")
        else:
            log.info(f"Contacts already empty (0) on {self.device_id} — nothing to delete.")
        return before
