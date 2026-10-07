"""Models the on-device Developer Options / USB Debugging screen.

LOCATOR STATUS: best-effort AOSP `Settings` resource-ids, provided as a
starting point only. They have NOT been verified against a real device or
the target EMM agent app — re-capture them with Appium Inspector once a
device/emulator is connected, per element marked TODO below.
"""

from appium.webdriver.common.appiumby import AppiumBy

from mobile.pages.base_mobile_page import BaseMobilePage


class DeviceSettingsPage(BaseMobilePage):
    # TODO: confirm these resource-ids against the real EMM agent / Android Settings build.
    DEVELOPER_OPTIONS_TOGGLE = (AppiumBy.ID, "com.android.settings:id/switch_widget")
    USB_DEBUGGING_TOGGLE = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("USB debugging")')
    USB_DEBUGGING_STATE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("android:id/summary").fromParent('
        'new UiSelector().text("USB debugging"))',
    )

    def is_developer_options_enabled(self) -> bool:
        """Return whether Developer Options is enabled on-device.

        TODO: replace with the actual check once the real screen hierarchy
        is captured — this assumes a standard AOSP switch widget.
        """
        element = self.wait_visible(*self.DEVELOPER_OPTIONS_TOGGLE, description="Developer Options toggle")
        return element.get_attribute("checked") == "true"

    def is_usb_debugging_enabled(self) -> bool:
        """Return whether USB Debugging is enabled on-device.

        TODO: replace with the actual check once the real screen hierarchy
        is captured.
        """
        element = self.wait_visible(*self.USB_DEBUGGING_STATE, description="USB debugging state summary")
        return element.text.strip().lower() in {"on", "enabled"}
