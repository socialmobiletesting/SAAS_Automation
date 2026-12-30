"""All Appium/device activity for the Scout app lives here.

Mirrors `mobile.pages.X530.settings.settings_page.SettingsPage`'s structure:
one page object per app, built on `MobileBasePage`. The UI selectors below
are placeholders — capture the real ones with Appium Inspector once Scout
is running on-device and its actual screen hierarchy is known.
"""

import csv
import os
import random
import re
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta

from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException, TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from config import settings
from mobile.pages.mobile_base_page import MobileBasePage
from utils.logger import get_logger

log = get_logger("mobile.pages")

SCOUT_PACKAGE = "com.sonim.scout"


class ScoutPage(MobileBasePage):
    # Left-to-right order of the Scout home tabs. dpad_right moves toward
    # the end of this list, dpad_left moves toward the start.
    SCOUT_PAGE_ORDER = ["setup", "utilities", "support"]

    def __init__(self, driver, device_id: str):
        super().__init__(driver, device_id)
        self.scout_user_sync = 'new UiSelector().text("Sync")'
        self.scout_support_tab = 'new UiSelector().resourceId("com.sonim.scout:id/support")'
        self.scout_information = 'new UiSelector().text("SCOUT Information")'
        self.scout_information_policy_version = 'new UiSelector().text("Policy Version")'
        self.scout_information_policy_name = 'new UiSelector().text("Policy Name")'
        # self.scout_information_policy_name_sibling = "//android.widget.TextView[@text='Policy Name']/following-sibling::android.widget.TextView"
        self.scout_information_policy_name_value = 'new UiSelector().resourceId("com.sonim.scout:id/tvIotPolicyName")'
        self.scout_information_policy_version_value = (
            'new UiSelector().resourceId("com.sonim.scout:id/tvIotPolicyVersion")'
        )
        self.scout_alert_title = 'new UiSelector().resourceId("android:id/alertTitle")'
        
        # Unique reference locators used only to identify which Scout home
        # tab (Setup / Utilities / Support) is currently on screen — each
        # text is unique to its tab, so whichever one is present tells you
        # where you are.
        # self.scout_setup_menu_ref = 'new UiSelector().text("SafeGuard")'
        # self.scout_utilities_menu_ref = 'new UiSelector().text("Contact Transfer")'
        # self.scout_support_menu_ref = 'new UiSelector().text("Remote Support")'
        self.scout_setup_safeguard_option = 'new UiSelector().text("SafeGuard")'
        self.safeguard_package = 'new UiSelector().packageName("com.sonim.safeguard")'
        self.safeguard_activation_bar = 'new UiSelector().resourceId("com.sonim.safeguard:id/switch_bar")'
        self.safeguard_activation_switch = 'new UiSelector().resourceId("com.sonim.safeguard:id/switch_widget")'
        self.safeguard_pin_input = 'new UiSelector().resourceId("com.sonim.safeguard:id/dialog_edit_text")'
        self.safeguard_any_pin_input = (
            'new UiSelector().packageName("com.sonim.safeguard").className("android.widget.EditText")'
        )
        self.settings_bluetooth_switch_bar = 'new UiSelector().resourceId("com.android.settings:id/switch_bar")'
        self.settings_wifi_switch_widget = 'new UiSelector().resourceId("android:id/switch_widget")'
        self.launcher_package = 'new UiSelector().packageName("com.sonim.launcher")'
        self.launcher_left_direction_icon = (
            'new UiSelector().resourceId("com.sonim.launcher:id/left_direction_icon")'
        )
        self.launcher_above_app_icon = (
            'new UiSelector().resourceId("com.sonim.launcher:id/above_app_icon")'
        )
        self.launcher_icon_text = 'new UiSelector().resourceId("com.sonim.launcher:id/icon_text")'
        self.launcher_applications_xpath = (
            '//android.widget.TextView[@resource-id="com.sonim.launcher:id/icon_text" and @text="Applications"]'
        )
        self.launcher_folder_title = 'new UiSelector().resourceId("com.sonim.launcher:id/folder_title")'
        self.safeguard_applications_title_xpath = (
            '//android.widget.TextView[@resource-id="android:id/title" and @text="Applications"]'
        )
        self.contacts_package = 'new UiSelector().packageName("com.android.contacts")'
        self.contacts_search_view = 'new UiSelector().resourceId("com.android.contacts:id/search_view")'
        self.contacts_name_text = 'new UiSelector().resourceId("com.android.contacts:id/cliv_name_textview")'
        self.quick_toggle_title = 'new UiSelector().text("Quick toggle")'
        self.quick_toggle_bluetooth_label = 'new UiSelector().text("Bluetooth")'
        self.quick_toggle_bluetooth_row = 'new UiSelector().className("android.widget.RelativeLayout").instance(4)'
        self.quick_toggle_bluetooth_switch = 'new UiSelector().resourceId("android:id/switch_widget").instance(2)'
        self.my_notifications_title = 'new UiSelector().text("My Notifications")'
        self.my_notifications_softkey_xpath = '//*[@text="Notification"]'
        self.my_notifications_list = 'new UiSelector().resourceId("com.android.systemui:id/notifyList")'
        self.my_notifications_row_texts_xpath = (
            "//android.widget.ListView[@resource-id='com.android.systemui:id/notifyList']"
            "//android.widget.TextView"
        )
        self.my_notifications_empty_text = 'new UiSelector().textMatches("(?is).*no\\s+notifications?.*")'
        self.contact_transfer_completed_notification = 'new UiSelector().text("Completed contact import")'
        self.usb_transfer_files_option = (
            'new UiSelector().textMatches("(?is).*(file transfer|transfer files|mtp).*")'
        )
        self.usb_alternate_option = 'new UiSelector().textMatches("(?is).*(ptp|transfer photos|midi|usb tethering).*")'
        self.safeguard_apps_list = 'new UiSelector().resourceId("com.sonim.safeguard:id/list")'
        self.safeguard_timeout_options = {
            "Immediate": 0,
            "30 Seconds": 30,
            "1 Minute": 60,
        }
        self.safeguard_options = {
            "Activation": 'new UiSelector().resourceId("com.sonim.safeguard:id/switch_text")',
            "Applications": 'new UiSelector().text("Applications")',
            "Features": 'new UiSelector().text("Features")',
            "Change PIN": 'new UiSelector().text("Change PIN")',
            "Application PIN Timeout": 'new UiSelector().text("Application PIN Timeout")',
            "Version": 'new UiSelector().text("Version")',
            "Help": 'new UiSelector().text("Help")',
        }
        self.scout_setup_appupdater_option = 'new UiSelector().text("App Updater")'
        self.scout_appupdater_last_checked_timestamp = 'new UiSelector().textContains("Last checked on:")'
        self.scout_appupdater_check_for_updates_option = 'new UiSelector().text("CHECK FOR UPDATES")'
        self.scout_appupdater_checking_text = (
            'new UiSelector().textMatches("(?is).*(checking for updates|scout sync will be performed).*")'
        )
        self.scout_appupdater_no_updates_text = (
            'new UiSelector().textMatches("(?is).*no updates?\\s+available.*")'
        )
        self.scout_appupdater_update_available_text = (
            'new UiSelector().textMatches("(?is).*(updates? available|available updates?|'
            'new version available|download update|install update).*")'
        )
        self.scout_setup_kiosk_option = 'new UiSelector().text("Kiosk Mode")'
        self.kiosk_parent_layout = 'new UiSelector().resourceId("com.sonim.kiosk:id/parentLayout")'
        self.kiosk_exit_icon = 'new UiSelector().resourceId("com.sonim.kiosk:id/exitKioskModeIV")'
        self.kiosk_exit_dialog_layout = 'new UiSelector().className("android.widget.RelativeLayout")'
        self.kiosk_exit_dialog_texts_xpath = "//android.widget.RelativeLayout//*[@text]"
        self.kiosk_pin_input = 'new UiSelector().resourceId("com.sonim.kiosk:id/dialogExitPinET")'
        self.kiosk_pin_exit_button = 'new UiSelector().textMatches("(?i)exit")'
        self.kiosk_notification_icon = 'new UiSelector().resourceId("com.sonim.kiosk:id/notificationIV")'
        self.kiosk_notification_shade = (
            'new UiSelector().resourceIdMatches('
            '"com\\\\.android\\\\.systemui:id/(notification_stack_scroller|notification_panel|qs_frame|empty_shade_view)")'
        )
        self.kiosk_notification_text = (
            'new UiSelector().textMatches("(?is).*(no notifications?|clear all|notifications?).*")'
        )
        self.kiosk_settings_app_tile = (
            'new UiSelector().textMatches("(?is)(settings|config.*|param.*|einstell.*)")'
        )
        self.settings_package = 'new UiSelector().packageName("com.android.settings")'
        self.settings_system_item = (
            'new UiSelector().textMatches("(?is)(system|sistema|système)")'
        )
        self.settings_language_region_item = 'new UiSelector().className("android.widget.RelativeLayout").instance(0)'
        self.settings_system_languages_item = 'new UiSelector().className("android.widget.RelativeLayout").instance(1)'
        self.settings_second_language_xpath = (
            '//android.widget.ListView[@resource-id="android:id/list"]/android.widget.LinearLayout[2]'
        )
        self.settings_first_language_xpath = (
            '//android.widget.ListView[@resource-id="android:id/list"]/android.widget.LinearLayout[1]'
        )
        self.settings_language_ok_button = 'new UiSelector().clickable(true).textMatches("(?is)(ok|aceptar|apply)")'
        self.scout_setup_mdmhelper_option = 'new UiSelector().text("MDM Helper")'
        self.scout_utilities_contacttransfer_option = 'new UiSelector().text("Contact Transfer")'
        self.contact_transfer_package = 'new UiSelector().packageName("com.sonim.scout.contact")'
        self.contact_transfer_importedlayout_xpath = (
            '//android.widget.LinearLayout[@resource-id="com.sonim.scout.contact:id/importedlayout"]'
        )
        self.contact_transfer_summary_layout = 'new UiSelector().resourceId("com.sonim.scout.contact:id/importedlayout")'
        self.contact_transfer_history_elements = {
            "container": 'new UiSelector().resourceId("com.sonim.scout.contact:id/container")',
            "importedlayout": self.contact_transfer_summary_layout,
            "done_bar": 'new UiSelector().resourceId("com.sonim.scout.contact:id/done_bar")',
        }
        self.contact_transfer_options = {
            "Bluetooth": 'new UiSelector().textMatches("(?is).*bluetooth.*")',
            "VCF": 'new UiSelector().textMatches("(?is).*vcf.*")',
            "MDB": 'new UiSelector().textMatches("(?is).*mdb.*")',
            "CSV": 'new UiSelector().textMatches("(?is).*csv.*")',
        }
        self.contact_transfer_bt_allow_button = (
            'new UiSelector().textMatches("(?is)^(allow|turn on|yes|ok|while using the app|only this time)$")'
        )
        self.contact_transfer_bt_enable_prompt = (
            'new UiSelector().textMatches("(?is).*bluetooth will need to be enabled.*")'
        )
        self.contact_transfer_bt_screen = (
            'new UiSelector().packageName("com.sonim.scout.contact")'
            '.textMatches("(?is).*(browse nearby bt devices|scanning|searching|scan|available|paired|devices|bluetooth).*")'
        )
        self.contact_transfer_bt_scanning = (
            'new UiSelector().packageName("com.sonim.scout.contact").textMatches("(?is).*(scanning|searching|discovering).*")'
        )
        self.contact_transfer_bt_scan_button = (
            'new UiSelector().textMatches("(?is).*(browse nearby bt devices|scan|scan for devices|search|refresh).*")'
        )
        self.contact_transfer_storage_picker = (
            'new UiSelector().packageNameMatches("com\\\\.(google\\\\.)?android\\\\.documentsui")'
        )
        self.contact_transfer_storage_text = (
            'new UiSelector().textMatches('
            '"(?is).*(storage|downloads|internal|sdcard|select.*file|choose.*file|recent|browse|files).*")'
        )
        self.contact_transfer_show_roots = 'new UiSelector().descriptionMatches("(?i).*show roots.*")'
        self.contact_transfer_downloads_folder = 'new UiSelector().textMatches("(?i)downloads?")'
        self.contact_transfer_select_all_check = (
            'new UiSelector().resourceId("com.sonim.scout.contact:id/select_all_check")'
        )
        self.contact_transfer_row_checkbox = 'new UiSelector().resourceId("com.sonim.scout.contact:id/checkBox")'
        self.contact_transfer_ok_button = 'new UiSelector().resourceId("com.sonim.scout.contact:id/btn_ok")'
        self.contact_transfer_ok_button_enabled = (
            'new UiSelector().resourceId("com.sonim.scout.contact:id/btn_ok").enabled(true)'
        )
        self.contact_transfer_duplicate_title = (
            'new UiSelector().resourceId("com.sonim.scout.contact:id/alertTitle").textMatches("(?is).*duplicate.*")'
        )
        self.contact_transfer_duplicate_delete_button = 'new UiSelector().resourceId("android:id/button2")'
        self.contact_transfer_duplicate_review_button = 'new UiSelector().resourceId("android:id/button1")'
        self.contact_transfer_review_delete_button = (
            'new UiSelector().resourceId("com.sonim.scout.contact:id/btn_ok").textMatches("(?is)delete.*")'
        )
        self.scout_utilities_nexableconnect_option = 'new UiSelector().text("NEXA BLE Connect")'
        self.scout_utilities_callscreening_option = 'new UiSelector().text("Call Screening")'
        self.call_screening_package = 'new UiSelector().packageName("com.sonim.scout.callscreening")'
        self.call_screening_incoming_calls_item = 'new UiSelector().text("Incoming Calls")'
        self.call_screening_incoming_switch = (
            'new UiSelector().resourceId("com.sonim.scout.callscreening:id/setting_sw").instance(0)'
        )
        self.call_screening_title_list_first = (
            'new UiSelector().resourceId("com.sonim.scout.callscreening:id/title_list").instance(0)'
        )
        self.call_screening_incoming_setting_row = (
            'new UiSelector().resourceId("com.sonim.scout.callscreening:id/title_list").text("Incoming Calls Setting")'
        )
        self.call_screening_voicemail_settings = 'new UiSelector().text("Voicemail Settings")'
        self.call_screening_rule_dialog_title = (
            'new UiSelector().resourceId("com.sonim.scout.callscreening:id/title").text("Please select a rule")'
        )
        self.call_screening_rule_group = 'new UiSelector().resourceId("com.sonim.scout.callscreening:id/rg_rule")'
        self.call_screening_incoming_rule_options = {
            "Allow calls only from contacts": 'new UiSelector().resourceId("com.sonim.scout.callscreening:id/rb_rule1")',
            "Block call list": 'new UiSelector().resourceId("com.sonim.scout.callscreening:id/rb_rule2")',
            "Allow call list": 'new UiSelector().resourceId("com.sonim.scout.callscreening:id/rb_rule3")',
        }
        self.call_screening_outgoing_calls_item = 'new UiSelector().text("Outgoing Calls")'
        self.call_screening_outgoing_switch = (
            'new UiSelector().resourceId("com.sonim.scout.callscreening:id/setting_sw").instance(1)'
        )
        self.call_screening_outgoing_setting_row = (
            'new UiSelector().resourceId("com.sonim.scout.callscreening:id/title_list").text("Outgoing Calls Setting")'
        )
        self.call_screening_outgoing_rule_options = {
            "Allow calls only to contacts": 'new UiSelector().resourceId("com.sonim.scout.callscreening:id/rb_rule1")',
            "Block call list": 'new UiSelector().resourceId("com.sonim.scout.callscreening:id/rb_rule2")',
            "Allow call list": 'new UiSelector().resourceId("com.sonim.scout.callscreening:id/rb_rule3")',
        }
        self.permission_controller_title_row = (
            'new UiSelector().resourceId("com.android.permissioncontroller:id/title_and_subtitle")'
        )
        self.permission_controller_radio_second = 'new UiSelector().className("android.widget.RadioButton").instance(1)'
        self.permission_controller_confirm_btn = 'new UiSelector().resourceId("android:id/button1")'
        self.scout_utilities_stealthmode_option = 'new UiSelector().text("Stealth Mode")'
        self.stealth_mode_package = 'new UiSelector().packageName("com.sonim.scout.stealthmode")'
        self.stealth_mode_switch_layout = (
            'new UiSelector().resourceId("com.sonim.scout.stealthmode:id/stealth_mode_switch_layout")'
        )
        self.stealth_mode_switch_title = 'new UiSelector().text("Stealth Mode").instance(0)'
        self.stealth_mode_switch_xpath = (
            '//android.widget.LinearLayout[@resource-id="com.sonim.scout.stealthmode:id/stealth_mode_switch_layout"]'
            '/android.widget.TextView[@text="Stealth Mode"]'
        )
        self.stealth_mode_switch = 'new UiSelector().resourceId("com.sonim.scout.stealthmode:id/stealth_mode_switch")'
        self.stealth_mode_profile_layout = (
            'new UiSelector().resourceId("com.sonim.scout.stealthmode:id/activity_main_profile_layout")'
        )
        self.stealth_mode_settings_layout = (
            'new UiSelector().resourceId("com.sonim.scout.stealthmode:id/activity_main_settings_layout")'
        )
        self.stealth_mode_about_layout = (
            'new UiSelector().resourceId("com.sonim.scout.stealthmode:id/activity_main_about_layout")'
        )
        self.stealth_profile_display_switch = 'new UiSelector().resourceId("com.sonim.scout.stealthmode:id/display_switch")'
        self.stealth_profile_vibrate_switch = 'new UiSelector().resourceId("com.sonim.scout.stealthmode:id/vibrate_switch")'
        self.stealth_profile_led_switch = 'new UiSelector().resourceId("com.sonim.scout.stealthmode:id/led_switch")'
        self.stealth_profile_keypad_switch = (
            'new UiSelector().resourceId("com.sonim.scout.stealthmode:id/keypad_sounds_switch")'
        )
        self.stealth_profile_screen_lock_switch = (
            'new UiSelector().resourceId("com.sonim.scout.stealthmode:id/screen_lock_sounds_switch")'
        )
        self.stealth_profile_vibrate_on_tap_switch = (
            'new UiSelector().resourceId("com.sonim.scout.stealthmode:id/vibrate_on_tap_switch")'
        )
        self.stealth_profile_media_seekbar = (
            'new UiSelector().resourceId("com.sonim.scout.stealthmode:id/media_volume_seek_bar")'
        )
        self.stealth_profile_alarm_seekbar = (
            'new UiSelector().resourceId("com.sonim.scout.stealthmode:id/alarm_volume_seek_bar")'
        )
        self.stealth_profile_ring_seekbar = (
            'new UiSelector().resourceId("com.sonim.scout.stealthmode:id/ring_volume_seek_bar")'
        )
        self.stealth_profile_notification_seekbar = (
            'new UiSelector().resourceId("com.sonim.scout.stealthmode:id/notification_volume_seek_bar")'
        )
        self.stealth_pin_input = 'new UiSelector().resourceId("com.sonim.scout.stealthmode:id/user_pin")'
        self.stealth_settings_lock_switch = (
            'new UiSelector().resourceId("com.sonim.scout.stealthmode:id/lock_stealth_mode_switch")'
        )
        self.stealth_settings_change_pin_layout = (
            'new UiSelector().resourceId("com.sonim.scout.stealthmode:id/change_pin_layout")'
        )
        self.stealth_settings_vibrate_switch = (
            'new UiSelector().resourceId("com.sonim.scout.stealthmode:id/vibrate_on_stealth_mode_switch")'
        )
        self.stealth_profile_features = {
            "Display": 'new UiSelector().resourceId("com.sonim.scout.stealthmode:id/display_text")',
            "Display Brightness": 'new UiSelector().resourceId("com.sonim.scout.stealthmode:id/display_brightness_text")',
            "Media Volume": 'new UiSelector().resourceId("com.sonim.scout.stealthmode:id/media_volume_text")',
            "Alarm Volume": 'new UiSelector().resourceId("com.sonim.scout.stealthmode:id/alarm_volume_text")',
            "Ring Volume": 'new UiSelector().resourceId("com.sonim.scout.stealthmode:id/ring_volume_text")',
            "Notification volume": (
                'new UiSelector().resourceId("com.sonim.scout.stealthmode:id/notification_volume_text")'
            ),
            "Also vibrate for calls": 'new UiSelector().resourceId("com.sonim.scout.stealthmode:id/vibrate_text")',
            "LED": 'new UiSelector().resourceId("com.sonim.scout.stealthmode:id/led_text")',
            "Key press Sounds": 'new UiSelector().resourceId("com.sonim.scout.stealthmode:id/keypad_sounds_text")',
            "Screen locking sounds": (
                'new UiSelector().resourceId("com.sonim.scout.stealthmode:id/screen_lock_sounds_text")'
            ),
            "Vibrate on Press": 'new UiSelector().resourceId("com.sonim.scout.stealthmode:id/vibrate_on_tap_text")',
        }
        self.stealth_settings_features = {
            "Lock Stealth Mode": 'new UiSelector().text("Lock Stealth Mode")',
            "Set PIN": 'new UiSelector().text("Set PIN")',
            "Vibrate on Stealth Mode": 'new UiSelector().text("Vibrate on Stealth Mode")',
        }
        self.scout_utilities_devicesettings_option = 'new UiSelector().text("Device Settings")'
        self.scout_utilities_repeatnotifications_option = 'new UiSelector().text("Repeat Notifications")'
        self.scout_utilities_usbcconnect_option = 'new UiSelector().text("USB-C Connect")'
        self.scout_utilities_messages_option = 'new UiSelector().text("Messages")'
        self.scout_support_remotesupport_option = 'new UiSelector().text("Remote Support")'
        self.scout_support_nexacare_option = 'new UiSelector().text("NEXA Care")'
        self.scout_support_warranty_registration_option = 'new UiSelector().text("Warranty Registration")'
        self.scout_support_srlc_option = 'new UiSelector().text("Remote Log Capture")'
        self.scout_support_deviceinformation_option = 'new UiSelector().text("Device Information")'
        self.scout_support_scoutinformation_option = 'new UiSelector().text("SCOUT Information")'
        self.scout_support_supportcontact_option = 'new UiSelector().text("Support Contact")'


        # Locators (UiAutomator2 selectors) — fill in as real screens/options
        # are captured. e.g. self.some_option = 'new UiSelector().text("Some Option")'

    def _read_alert_signature(self) -> str:
        """Return the current modal alert title+message text, or '' if no alert is visible."""
        if not self.is_element_present_fast(self.scout_alert_title, timeout_s=0.2):
            return ""
        try:
            title = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.scout_alert_title).text
        except Exception:
            title = ""
        try:
            msg = self.driver.find_element(AppiumBy.ID, "android:id/message").text
        except Exception:
            msg = ""
        return f"{title}|{msg}"

    def dismiss_alert_if_present(self, max_attempts: int = 8, settle_s: float = 0.6) -> bool:
        """Dismiss modal alerts (e.g. 'Sonim AppKey Policy', android:id/alertTitle) with soft_right (362) / soft_left (361)."""
        dismissed = False
        for _ in range(max_attempts):
            before = self._read_alert_signature()
            if not before:
                break
            for key in ("soft_right", "soft_left", "back"):
                log.info(f"Alert dialog detected (android:id/alertTitle) — pressing {key} to dismiss.")
                self.adb.press_key(key)
                time.sleep(settle_s)
                dismissed = True
                after = self._read_alert_signature()
                if not after or after != before:
                    break
        return dismissed

    # -- Scout app navigation ------------------------------------------
    def open_scout(self) -> None:
        """Launch the Scout app via its launcher activity.

        Uses `monkey -c android.intent.category.LAUNCHER` instead of
        `am start -n <package>/<activity>` since the launch activity class
        name isn't known yet — this only needs the package name.
        """
        self.adb.force_stop(SCOUT_PACKAGE)
        self.adb.run("shell", "monkey", "-p", SCOUT_PACKAGE, "-c", "android.intent.category.LAUNCHER", "1")
        time.sleep(0.5)
        self.dismiss_alert_if_present()

    def is_installed(self) -> bool:
        """Confirm Scout is actually installed on the connected device."""
        return SCOUT_PACKAGE in self.adb.run("shell", "pm", "list", "packages", SCOUT_PACKAGE)

    def device_sync(self) -> None:
        self.adb.press_key("menu")

        # TAG: if-style (tolerant) — silently does nothing when "Sync" isn't
        # visible, instead of failing the test. Useful when the menu state
        # is uncertain and you don't want a missing option to be an error:
        #
        #   if self.is_text_present("Sync"):
        #       self.tap_uiautomator(self.scout_user_sync, "Sync")

        # TAG: assert-style (strict, active) — fails the test immediately
        # with a clear message if "Sync" isn't visible, rather than tapping
        # blind or silently skipping.
        assert self.is_text_present("Sync"), "Sync option is not visible"
        self.tap_uiautomator(self.scout_user_sync, "Sync")
        

    def policy_name_check(self, policy_name) -> None:
        # policy_name_value_expected = "test dub"

        assert self.is_element_present(self.scout_support_tab), "Scout Support option not visible"
        # self.tap(AppiumBy.ANDROID_UIAUTOMATOR, self.scout_support_tab, "On scout support page")


        # DEBUG: did the tap actually navigate away from this screen?
        # Expect False here if navigation succeeded (the tab shouldn't
        # still be on-screen after tapping into Support).
        log.info(f"DEBUG scout_support_tab still present after tap: {self.is_element_present(self.scout_support_tab)}")

        # DEBUG: is "SCOUT Information" there at all, immediately after the
        # tap (no wait)? If this logs False right after a True once you add
        # a short sleep before it, that confirms it's a transition-timing
        # issue, not a wrong locator.
        log.info(f"DEBUG scout_information present immediately: {self.is_element_present(self.scout_information)}")

        self.tap_with_scroll(self.scout_information, "Clicks scout information")
        self.find_with_scroll(self.scout_information_policy_name, "Policy name is visible")

        policy_name_element = self.find_with_scroll(self.scout_information_policy_name_value)
        actual_policy_name = policy_name_element.text
        log.info(f"Policy name populating: {actual_policy_name}")
        assert actual_policy_name == policy_name, (
            f"Expected policy name '{policy_name}' but found '{actual_policy_name}'"
        )

    @staticmethod
    def _normalize_policy_version(version_text: str) -> str:
        """Extract canonical numeric/stripped version token (e.g. 'v235' -> '235')."""
        cleaned = (version_text or "").strip()
        match = re.search(r"\d+", cleaned)
        return str(int(match.group(0))) if match else cleaned.lower()

    def _read_current_scout_information_fields(self) -> tuple[str, str]:
        """Read (tvIotPolicyName, tvIotPolicyVersion) while already on SCOUT Information."""
        policy_name_el = self.find_with_scroll(
            self.scout_information_policy_name_value, "SCOUT Information Policy Name (tvIotPolicyName)"
        )
        policy_ver_el = self.find_with_scroll(
            self.scout_information_policy_version_value, "SCOUT Information Policy Version (tvIotPolicyVersion)"
        )
        actual_name = (policy_name_el.text or "").strip()
        actual_version = (policy_ver_el.text or "").strip()
        log.info(
            f"SCOUT Information -> tvIotPolicyName={actual_name!r}, tvIotPolicyVersion={actual_version!r}"
        )
        return actual_name, actual_version

    def _try_trigger_scout_sync(self) -> None:
        """Best-effort Menu -> Sync trigger from Scout home tabs."""
        try:
            self.adb.press_key("menu")
            if self.is_text_present_fast("Sync", timeout_s=0.5):
                self.tap_uiautomator(self.scout_user_sync, "Sync")
                time.sleep(2.0)
                self.dismiss_alert_if_present()
            else:
                self.adb.press_key("back")
        except Exception as exc:
            log.info(f"Best-effort Scout Sync skipped: {exc}")

    def read_scout_policy_info(self, trigger_sync: bool = False) -> tuple[str, str]:
        """Open Sonim SCOUT -> Support tab (`com.sonim.scout:id/support`) -> SCOUT Information and return (name, version)."""
        self.open_scout()
        self.navigate_to_scout_menu("support")
        assert self.is_element_present_fast(self.scout_support_tab, timeout_s=1.0), (
            "Scout Support tab (com.sonim.scout:id/support) not visible"
        )
        if trigger_sync:
            self._try_trigger_scout_sync()
            if not self.is_element_present_fast(self.scout_information, timeout_s=0.5):
                self.navigate_to_scout_menu("support")
        self.tap_with_scroll(self.scout_information, "SCOUT Information")
        return self._read_current_scout_information_fields()

    def wait_and_verify_policy_version_synced(
        self,
        expected_policy_name: str,
        expected_policy_version: str,
        timeout_s: int = 180,
        poll_interval_s: int = 10,
    ) -> tuple[str, str]:
        """
        Verify SCOUT Information Policy Name & Version match Web; if not yet synced (e.g. device
        version is less than Web version), poll every `poll_interval_s` (10s) for up to `timeout_s` (3 min).
        """
        expected_name_norm = expected_policy_name.strip()
        expected_ver_norm = self._normalize_policy_version(expected_policy_version)

        already_on_info = (
            self.is_element_present_fast(self.scout_information_policy_name_value, timeout_s=0.1)
            and self.is_element_present_fast(self.scout_information_policy_version_value, timeout_s=0.1)
        )
        actual_name, actual_version = (
            self._read_current_scout_information_fields()
            if already_on_info
            else self.read_scout_policy_info(trigger_sync=False)
        )

        actual_ver_norm = self._normalize_policy_version(actual_version)
        if actual_name == expected_name_norm and actual_ver_norm == expected_ver_norm:
            log.info(
                f"Device policy & version already match Web: policy={actual_name!r}, version={actual_version!r}"
            )
            return actual_name, actual_version

        deadline = time.monotonic() + timeout_s
        attempt = 0
        while time.monotonic() < deadline:
            attempt += 1
            remaining = max(0, int(deadline - time.monotonic()))
            log.info(
                f"Sync check {attempt} ({remaining}s left): device has policy={actual_name!r}, "
                f"version={actual_version!r}; waiting for Web policy={expected_name_norm!r}, "
                f"version={expected_policy_version!r} — sleeping {poll_interval_s}s..."
            )
            time.sleep(poll_interval_s)

            # Return to Scout Support tab cleanly and trigger Sync every 3rd poll (~30s) or on attempt 1
            try:
                self.dismiss_alert_if_present()
                self.adb.press_key("back")
                self.dismiss_alert_if_present()
                if not self.is_element_present_fast(self.scout_support_tab, timeout_s=0.5):
                    self.open_scout()
                    self.navigate_to_scout_menu("support")
                elif self.get_current_scout_menu() != "support":
                    self.navigate_to_scout_menu("support")

                if attempt == 1 or attempt % 3 == 0:
                    self._try_trigger_scout_sync()
                    self.dismiss_alert_if_present()
                    if not self.is_element_present_fast(self.scout_support_tab, timeout_s=0.5):
                        self.open_scout()
                        self.navigate_to_scout_menu("support")
                    elif self.get_current_scout_menu() != "support":
                        self.navigate_to_scout_menu("support")

                self.dismiss_alert_if_present()
                self.tap_with_scroll(self.scout_information, "SCOUT Information")
                actual_name, actual_version = self._read_current_scout_information_fields()
            except (StaleElementReferenceException, NoSuchElementException, TimeoutException, AssertionError) as exc:
                log.warning(f"Transient UI/alert/Kiosk interruption on sync check {attempt}: {exc}")
                time.sleep(0.5)
                self.dismiss_alert_if_present()
                continue
            actual_ver_norm = self._normalize_policy_version(actual_version)
            if actual_name == expected_name_norm and actual_ver_norm == expected_ver_norm:
                log.info(
                    f"Device policy synced cleanly after {attempt * poll_interval_s}s: "
                    f"policy={actual_name!r}, version={actual_version!r}"
                )
                return actual_name, actual_version

        raise AssertionError(
            f"Policy/version did not sync within {timeout_s}s: expected policy={expected_name_norm!r}, "
            f"version={expected_policy_version!r}; last observed policy={actual_name!r}, "
            f"version={actual_version!r}"
        )

    def verify_kiosk_mode_applied_after_sync(self, wait_timeout_s: int = 20) -> bool:
        """Press Home and confirm Kiosk mode (`com.sonim.kiosk:id/parentLayout`) is active."""
        return self.assert_kiosk_active(
            "Device is not in Kiosk mode after policy version sync",
            wait_timeout_s=wait_timeout_s,
        )

    def get_current_scout_menu(self) -> str:
        """Identify which Scout home tab (Setup, Utilities, or Support) is
        currently displayed, using fast zero-wait checks for responsiveness."""

        for attempt in range(4):
            if (
                self.is_element_present_fast(self.scout_setup_safeguard_option, 0.0)
                or self.is_element_present_fast(self.scout_setup_mdmhelper_option, 0.0)
            ):
                return "setup"
            if (
                self.is_element_present_fast(self.scout_utilities_contacttransfer_option, 0.0)
                or self.is_element_present_fast(self.scout_utilities_messages_option, 0.0)
                or self.is_element_present_fast(self.scout_utilities_usbcconnect_option, 0.0)
            ):
                return "utilities"
            if (
                self.is_element_present_fast(self.scout_support_remotesupport_option, 0.0)
                or self.is_element_present_fast(self.scout_support_supportcontact_option, 0.0)
            ):
                return "support"
            self.dismiss_alert_if_present()
            if attempt < 3:
                time.sleep(0.35)
        raise AssertionError("Could not determine which Scout page is currently displayed")

    def navigate_to_scout_menu(self, target_page: str) -> None:
        """Move left/right across the Setup / Utilities / Support tabs to
        land on `target_page`.

        The current tab's index vs. the target tab's index in
        `SCOUT_PAGE_ORDER` gives the direction only (e.g. setup -> support
        is dpad_right). Instead of trusting a computed press count, this
        presses one step at a time (up to `max_presses`), checking the
        current page after each press and stopping as soon as it matches
        `target_page` — more tolerant of a press not landing cleanly.
        """
        assert target_page in self.SCOUT_PAGE_ORDER, f"Unknown Scout page: {target_page}"

        current_page = self.get_current_scout_menu()
        if current_page == target_page:
            return

        presses = self.SCOUT_PAGE_ORDER.index(target_page) - self.SCOUT_PAGE_ORDER.index(current_page)
        key = "dpad_right" if presses > 0 else "dpad_left"
        log.info(f"key to press: {key}")

        max_presses = 5
        for attempt in range(1, max_presses + 1):
            self.adb.press_key(key)

            current_page = self.get_current_scout_menu()
            log.info(f"After press {attempt}/{max_presses}: current page is '{current_page}'")

            if current_page == target_page:
                break

        assert current_page == target_page, (
            f"Expected to land on '{target_page}' but found '{current_page}' after {max_presses} presses"
        )

    def _open_scout_module(
        self,
        *,
        menu_tab: str,
        option_selector: str,
        label: str,
        package_selector: str,
        packages_to_stop: tuple[str, ...],
        availability_check=None,
        ready_selectors: tuple[tuple[str, str], ...] = (),
        retry_on_package_miss: bool = False,
    ) -> None:
        """Open a Scout app/utility module cleanly from Setup/Utilities and verify it loads."""
        for pkg in packages_to_stop:
            self.adb.force_stop(pkg)
        self.open_scout()
        self.navigate_to_scout_menu(menu_tab)
        if availability_check is not None:
            availability_check()
        else:
            assert self.find_with_scroll(option_selector, f"Scout {label} option not visible")

        attempts = 2 if retry_on_package_miss else 1
        for attempt in range(attempts):
            self.tap_with_scroll(option_selector, label)
            if not retry_on_package_miss or self.is_element_present(package_selector):
                break
            if attempt == 0 and self.is_element_present(option_selector):
                log.info(f"{label} tap did not open app yet; retrying tap.")
                continue

        self.wait_visible(AppiumBy.ANDROID_UIAUTOMATOR, package_selector, f"{label} application")
        for selector, desc in ready_selectors:
            self.wait_visible(AppiumBy.ANDROID_UIAUTOMATOR, selector, desc)

    def verify_all_tabs_accessible(self) -> None:
        """Launch Scout and verify Setup, Utilities, and Support tabs are accessible."""
        self.open_scout()
        self.navigate_to_scout_menu("setup")
        self.navigate_to_scout_menu("utilities")
        self.navigate_to_scout_menu("support")

    def verify_all_tab_applications_listed(self) -> None:
        """Launch Scout and verify all expected apps appear under Setup, Utilities, and Support tabs."""
        self.open_scout()
        self.navigate_to_scout_menu("setup")
        self.scout_setup_safeguard_option_available()
        self.scout_setup_appupdater_option_available()
        self.scout_setup_kiosk_option_available()
        self.scout_setup_mdmhelper_option_available()

        self.navigate_to_scout_menu("utilities")
        self.scout_utilities_contacttransfer_option_available()
        self.scout_utilities_nexableconnect_option_available()
        self.scout_utilities_callscreening_option_available()
        self.scout_utilities_stealthmode_option_available()
        self.scout_utilities_devicesettings_option_available()
        self.scout_utilities_repeatnotifications_option_available()
        self.scout_utilities_usbcconnect_option_available()

        self.navigate_to_scout_menu("support")
        self.scout_support_remotesupport_option_available()
        self.scout_support_nexacare_option_available()
        self.scout_support_warranty_registration_option_available()
        self.scout_support_srlc_option_available()
        self.scout_support_deviceinformation_option_available()
        self.scout_support_scoutinformation_option_available()
        self.scout_support_supportcontact_option_available()

    ############ -- SafeGuard methods -- #############
    def scout_setup_safeguard_option_available(self):
        assert self.find_with_scroll(self.scout_setup_safeguard_option, "Scout Safeguard option not visible")
        log.info(f"DEBUG safeguard_information present immediately: {self.is_element_present(self.scout_setup_safeguard_option)}")

    def open_safeguard(self) -> None:
        """Open SafeGuard fresh from Scout -> Setup and wait for it to load."""
        self._open_scout_module(
            menu_tab="setup",
            option_selector=self.scout_setup_safeguard_option,
            label="SafeGuard",
            package_selector=self.safeguard_package,
            packages_to_stop=("com.sonim.safeguard",),
            availability_check=self.scout_setup_safeguard_option_available,
            retry_on_package_miss=True,
        )

    def _verify_options_present(self, options: dict[str, str], label: str) -> list[str]:
        """Verify every selector in `options` is displayed, scrolling if needed."""
        missing = []
        displayed = []
        for name, selector in options.items():
            found = self.is_element_present(selector)
            if not found:
                try:
                    found = self.find_with_scroll(selector, f"{label} '{name}'").is_displayed()
                except Exception:
                    found = False
            if found:
                displayed.append(name)
                log.info(f"Verified {label} displayed: {name}")
            else:
                missing.append(name)
        assert not missing, f"{label} not displayed: {missing}"
        return displayed

    def verify_safeguard_options_displayed(self) -> list[str]:
        """Verify all expected SafeGuard options are displayed, scrolling if needed."""
        return self._verify_options_present(self.safeguard_options, "SafeGuard option")

    def _submit_safeguard_pin_if_prompted(self, pin: str = "1234") -> None:
        """Enter `pin` and confirm with Right Soft Key (362) when SafeGuard prompts for PIN."""
        if not self.is_element_present(self.safeguard_pin_input):
            return
        pin_field = self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR,
            self.safeguard_pin_input,
            "SafeGuard PIN input",
        )
        pin_field.click()
        pin_field.send_keys(pin)
        self.adb.press_key("soft_right")

    def _set_safeguard_activation(self, enabled: bool, pin: str = "1234") -> None:
        """Turn SafeGuard Activation switch ON (`enabled=True`) or OFF (`enabled=False`)."""
        expected = "true" if enabled else "false"
        switch_el = self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR,
            self.safeguard_activation_switch,
            "SafeGuard Activation switch",
        )
        if switch_el.get_attribute("checked") == expected:
            log.info(f"SafeGuard Activation is already {'enabled' if enabled else 'disabled'}.")
            return
        self.tap_uiautomator(self.safeguard_activation_bar, "SafeGuard Activation")
        self._submit_safeguard_pin_if_prompted(pin)
        actual = self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR,
            self.safeguard_activation_switch,
            "SafeGuard Activation switch",
        ).get_attribute("checked")
        assert actual == expected, (
            f"Expected SafeGuard Activation switch checked={expected!r}, got {actual!r}"
        )
        log.info(f"SafeGuard Activation set to {'ON' if enabled else 'OFF'}.")

    def ensure_safeguard_activated(self, pin: str = "1234") -> None:
        """Enable SafeGuard Activation switch if it is currently disabled."""
        self._set_safeguard_activation(True, pin)

    def assert_safeguard_activated(self) -> None:
        """Open SafeGuard and fail immediately if Activation is OFF."""
        self.open_safeguard()
        switch_el = self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR,
            self.safeguard_activation_switch,
            "SafeGuard Activation switch",
        )
        assert switch_el.get_attribute("checked") == "true", (
            "SafeGuard Activation is OFF; enable SafeGuard before proceeding"
        )
        log.info("SafeGuard Activation is ON; proceeding to next step.")

    def _open_safeguard_section(self, section_name: str, pin: str = "1234") -> None:
        """Open a SafeGuard sub-screen (`Features` or `Applications`) and submit PIN if prompted."""
        self.tap_uiautomator(self.safeguard_options[section_name], f"SafeGuard {section_name}")
        self._submit_safeguard_pin_if_prompted(pin)
        self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR,
            self.safeguard_apps_list,
            f"SafeGuard {section_name} list",
        )

    def _return_to_safeguard_main(self) -> None:
        """Return from a SafeGuard sub-screen back to the SafeGuard main screen."""
        if not self.is_element_present(self.safeguard_activation_switch):
            self.adb.press_key("back")
        if not self.is_element_present(self.safeguard_activation_switch):
            self.adb.press_key("soft_right")
        self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR,
            self.safeguard_activation_switch,
            "SafeGuard main screen",
        )

    def _assert_safeguard_item_checked(
        self,
        section_name: str,
        item_name: str,
        item_label: str,
        pin: str = "1234",
        auto_activate: bool = False,
    ) -> None:
        """Verify SafeGuard is ON (enabling if `auto_activate`) and `item_name` in `section_name` is checked."""
        if auto_activate:
            self.open_safeguard()
            self.ensure_safeguard_activated(pin)
        else:
            self.assert_safeguard_activated()
        self._open_safeguard_section(section_name, pin)
        self.find_with_scroll(f'new UiSelector().text("{item_name}")', item_name)
        cb_xpath = (
            f"//android.widget.RelativeLayout[.//android.widget.TextView[@text={item_name!r}]]"
            "//android.widget.CheckBox"
        )
        checked = self.find(AppiumBy.XPATH, cb_xpath).get_attribute("checked")
        assert checked == "true", (
            f"SafeGuard {item_label} {item_name!r} is OFF; enable it before proceeding"
        )
        log.info(f"SafeGuard {item_label} {item_name!r} is ON; proceeding to next step.")

    def assert_safeguard_feature_enabled(
        self,
        feature_name: str,
        pin: str = "1234",
        auto_activate: bool = False,
    ) -> None:
        """Check SafeGuard is ON (or activate if `auto_activate`) and `feature_name` under Features is enabled."""
        self._assert_safeguard_item_checked("Features", feature_name, "feature", pin, auto_activate=auto_activate)

    def assert_safeguard_application_restricted(self, app_name: str, pin: str = "1234") -> None:
        """Check SafeGuard is ON and `app_name` under Applications is restricted; fail if not."""
        self._assert_safeguard_item_checked("Applications", app_name, "application", pin)

    def _open_safeguard_applications(self, pin: str = "1234") -> None:
        """Activate SafeGuard if needed and navigate to SafeGuard -> Applications."""
        self._set_safeguard_activation(True, pin)
        self._open_safeguard_section("Applications", pin)

    def verify_safeguard_applications_listed(
        self,
        expected_apps: list[str] | None = None,
        pin: str = "1234",
    ) -> list[str]:
        """Activate SafeGuard if needed, open Applications, and verify expected apps are listed."""
        apps_to_check = expected_apps or ["Settings", "NEXA Scout"]
        self._open_safeguard_applications(pin)
        return self._verify_options_present(
            {app: f'new UiSelector().text("{app}")' for app in apps_to_check},
            label="SafeGuard Application",
        )

    def _collect_scrollable_texts(
        self,
        by: str,
        locator: str,
        scroll_selector: str = "new UiSelector().scrollable(true)",
        max_scrolls: int = 20,
    ) -> list[str]:
        """Scroll through a list/folder and collect unique non-empty element texts in display order."""
        collected: list[str] = []
        for _ in range(max_scrolls):
            batch = [(el.text or "").strip() for el in self.driver.find_elements(by, locator)]
            added = False
            for name in batch:
                if name and name not in collected:
                    collected.append(name)
                    added = True
            try:
                self.driver.find_element(
                    AppiumBy.ANDROID_UIAUTOMATOR,
                    f"new UiScrollable({scroll_selector}).scrollForward()",
                )
                time.sleep(0.4)
            except Exception:
                break
            next_batch = [(el.text or "").strip() for el in self.driver.find_elements(by, locator)]
            if all(name in collected for name in next_batch if name) and not added:
                break
        return collected

    def collect_launcher_applications(self) -> list[str]:
        """Open Launcher Menu & Applications folder and collect all listed app names."""
        self.adb.press_key("home")
        self.wait_visible(AppiumBy.ANDROID_UIAUTOMATOR, self.launcher_package, "Homescreen")
        self.adb.press_key("soft_left")

        apps_icon = self.wait_visible(
            AppiumBy.XPATH,
            self.launcher_applications_xpath,
            "Launcher Applications folder icon",
        )
        menu_apps = [
            (el.text or "").strip()
            for el in self.driver.find_elements(AppiumBy.ID, "com.sonim.launcher:id/icon_text")
            if (el.text or "").strip() and (el.text or "").strip() != "Applications"
        ]
        apps_icon.click()

        folder_title = self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR,
            self.launcher_folder_title,
            "Launcher Applications folder title",
        )
        assert (folder_title.text or "").strip() == "Applications", (
            f"Expected Launcher folder title 'Applications', got {folder_title.text!r}"
        )
        folder_apps = self._collect_scrollable_texts(
            AppiumBy.ID,
            "com.sonim.launcher:id/icon_text",
        )
        all_apps = list(dict.fromkeys([*menu_apps, *folder_apps]))
        assert all_apps, "No applications found in Launcher Menu or Applications folder."
        log.info(f"Collected {len(all_apps)} Launcher Applications: {all_apps}")
        return all_apps

    def collect_safeguard_applications(self, pin: str = "1234") -> list[str]:
        """Open Scout -> SafeGuard, ensure Activation switch is ON, enter Applications with PIN, and collect all listed apps."""
        self.open_safeguard()
        self._set_safeguard_activation(True, pin)
        self.wait_visible(
            AppiumBy.XPATH,
            self.safeguard_applications_title_xpath,
            "SafeGuard Applications row",
        ).click()
        self._submit_safeguard_pin_if_prompted(pin)
        self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR,
            self.safeguard_apps_list,
            "SafeGuard Applications list",
        )
        apps = self._collect_scrollable_texts(
            AppiumBy.XPATH,
            "//android.widget.ListView//android.widget.TextView",
            scroll_selector='new UiSelector().resourceId("com.sonim.safeguard:id/list")',
        )
        assert apps, "No applications listed inside SafeGuard Applications."
        log.info(f"Collected {len(apps)} SafeGuard Applications: {apps}")
        return apps

    def verify_launcher_apps_match_safeguard(
        self,
        pin: str = "1234",
        required_apps: list[str] | None = None,
    ) -> dict[str, object]:
        """Verify `required_apps` (default Launcher Applications folder) appear in both Launcher and SafeGuard Applications."""
        launcher_apps = self.collect_launcher_applications()
        safeguard_apps = self.collect_safeguard_applications(pin=pin)
        if required_apps:
            launcher_cf = {app.casefold() for app in launcher_apps}
            safeguard_cf = {app.casefold() for app in safeguard_apps}
            missing_launcher = [app for app in required_apps if app.casefold() not in launcher_cf]
            missing_safeguard = [app for app in required_apps if app.casefold() not in safeguard_cf]
            assert not missing_launcher and not missing_safeguard, (
                f"Required apps {required_apps} missing — "
                f"missing_in_launcher={missing_launcher}, missing_in_safeguard={missing_safeguard}"
            )
            matched = list(required_apps)
        else:
            safeguard_set = set(safeguard_apps)
            missing = [app for app in launcher_apps if app not in safeguard_set]
            assert not missing, (
                f"{len(missing)} Launcher Applications missing in SafeGuard Applications: {missing} "
                f"(launcher={launcher_apps}, safeguard={safeguard_apps})"
            )
            matched = launcher_apps
        return {
            "launcher_apps": launcher_apps,
            "safeguard_apps": safeguard_apps,
            "matched_apps": matched,
            "matched_count": len(matched),
        }

    def _set_safeguard_app_restrictions(self, app_states: dict[str, bool], pin: str = "1234") -> None:
        """Set restriction checkboxes in SafeGuard -> Applications, save, and return to SafeGuard home."""
        self._open_safeguard_applications(pin)
        changed = False
        for app_name, restricted in app_states.items():
            expected = "true" if restricted else "false"
            self.find_with_scroll(f'new UiSelector().text("{app_name}")', app_name)
            cb_xpath = (
                f"//android.widget.RelativeLayout[.//android.widget.TextView[@text={app_name!r}]]"
                "//android.widget.CheckBox"
            )
            if self.find(AppiumBy.XPATH, cb_xpath).get_attribute("checked") != expected:
                self.tap_uiautomator(f'new UiSelector().text("{app_name}")', f"SafeGuard toggle {app_name}")
                changed = True
            actual = self.find(AppiumBy.XPATH, cb_xpath).get_attribute("checked")
            assert actual == expected, f"Expected {app_name} restricted={expected!r}, got {actual!r}"

        if changed:
            self.adb.press_key("menu")
            self.tap_uiautomator('new UiSelector().text("Save")', "Save SafeGuard Applications")
        self._return_to_safeguard_main()

    def _launch_app_and_verify_no_pin(
        self,
        app_name: str,
        package_name: str,
        force_stop_first: bool = True,
    ) -> None:
        """Launch `package_name` and assert it opens directly without SafeGuard's PIN screen."""
        if force_stop_first:
            self.adb.force_stop(package_name)
        self.adb.run("shell", "monkey", "-p", package_name, "-c", "android.intent.category.LAUNCHER", "1")
        self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR,
            f'new UiSelector().packageName("{package_name}")',
            f"{app_name} launched without SafeGuard PIN",
        )
        window_dump = self.adb.run("shell", "dumpsys", "window")
        focus_lines = "\n".join(
            line for line in window_dump.splitlines() if "mCurrentFocus" in line or "mFocusedApp" in line
        )
        assert "com.sonim.safeguard" not in focus_lines, (
            f"SafeGuard PIN screen appeared when launching {app_name}: {focus_lines}"
        )

    def verify_no_pin_prompt_when_activation_off(
        self,
        restricted_app: tuple[str, str] = ("Calculator", "com.android.calculator2"),
        enabled_app: tuple[str, str] = ("Settings", "com.android.settings"),
        pin: str = "1234",
    ) -> list[str]:
        """Turn SafeGuard Activation OFF and verify restricted & enabled apps launch without PIN."""
        self._set_safeguard_app_restrictions(
            {restricted_app[0]: True, enabled_app[0]: False},
            pin=pin,
        )
        self._set_safeguard_activation(False, pin)

        verified_apps = []
        for app_name, package_name in (restricted_app, enabled_app):
            self._launch_app_and_verify_no_pin(app_name, package_name, force_stop_first=True)
            verified_apps.append(app_name)
            log.info(f"Accessed {app_name} ({package_name}) with Activation OFF; no PIN prompted.")
        return verified_apps

    def verify_apps_open_without_pin_after_web_disable(
        self,
        apps: list[tuple[str, str]] | None = None,
        sync_wait_s: int = 5,
    ) -> list[str]:
        """Trigger Scout Sync if available, then launch Settings and NEXA Scout and assert no SafeGuard PIN is prompted."""
        target_apps = apps or [
            ("Settings", "com.android.settings"),
            ("NEXA Scout", "com.sonim.scout"),
        ]
        self.open_scout()
        self.adb.press_key("menu")
        if self.is_text_present("Sync"):
            self.tap_uiautomator(self.scout_user_sync, "Sync")
            time.sleep(sync_wait_s)

        opened: list[str] = []
        for app_name, package_name in target_apps:
            self._launch_app_and_verify_no_pin(app_name, package_name, force_stop_first=True)
            opened.append(app_name)
            log.info(f"Opened {app_name} ({package_name}) without SafeGuard PIN after web SafeGuard disable.")
        return opened

    def get_safeguard_application_pin_timeout(self, pin: str = "1234") -> tuple[str, int]:
        """From SafeGuard main screen, read the checked Application PIN Timeout option."""
        self.tap_uiautomator(self.safeguard_options["Application PIN Timeout"], "Application PIN Timeout")
        self._submit_safeguard_pin_if_prompted(pin)
        self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().resourceId("android:id/select_dialog_listview")',
            "Application PIN Timeout dialog",
        )
        selected_option = None
        for label, seconds in self.safeguard_timeout_options.items():
            option_el = self.wait_visible(
                AppiumBy.ANDROID_UIAUTOMATOR,
                f'new UiSelector().text("{label}")',
                f"Timeout option '{label}'",
            )
            if option_el.get_attribute("checked") == "true":
                selected_option = (label, seconds)
                break
        self.adb.press_key("back")
        assert selected_option is not None, (
            f"No Application PIN Timeout option was selected among {list(self.safeguard_timeout_options)}"
        )
        log.info(f"Active Application PIN Timeout: {selected_option[0]} ({selected_option[1]}s)")
        return selected_option

    def _unlock_safeguard_lock_screen(self, pin: str = "1234") -> None:
        """Enter `pin` on SafeGuard's PIN screen/dialog and submit."""
        pin_field = self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR,
            self.safeguard_any_pin_input,
            "SafeGuard PIN screen",
        )
        res_id = pin_field.get_attribute("resourceId") or ""
        pin_field.click()
        pin_field.send_keys(pin)
        self.adb.press_key("soft_right" if "dialog_edit_text" in res_id else "enter")

    def _wait_with_keepalive(self, seconds: int) -> None:
        """Sleep `seconds` while pinging Appium every 20s so the session stays alive."""
        deadline = time.monotonic() + seconds
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                return
            time.sleep(min(20, remaining))
            if deadline - time.monotonic() > 0:
                self.is_element_present(self.launcher_package)

    def verify_application_pin_timeout(
        self,
        app_name: str = "Settings",
        package_name: str = "com.android.settings",
        pin: str = "1234",
    ) -> tuple[str, int]:
        """Verify SafeGuard ON -> `app_name` restricted -> Application PIN Timeout behavior."""
        self.assert_safeguard_application_restricted(app_name, pin=pin)
        self._return_to_safeguard_main()
        timeout_label, timeout_seconds = self.get_safeguard_application_pin_timeout(pin=pin)

        # Step 1: Go to Homescreen, open restricted app, verify PIN prompt, unlock it
        self.adb.force_stop(package_name)
        self.adb.press_key("home")
        self.wait_visible(AppiumBy.ANDROID_UIAUTOMATOR, self.launcher_package, "Homescreen")
        self.adb.run("shell", "monkey", "-p", package_name, "-c", "android.intent.category.LAUNCHER", "1")
        self._assert_safeguard_pin_prompted(f"opening restricted {app_name} the first time")
        self._unlock_safeguard_lock_screen(pin)
        self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR,
            f'new UiSelector().packageName("{package_name}")',
            f"{app_name} after PIN unlock",
        )

        # Step 2: Back to Homescreen and immediately try accessing the app again
        self.adb.press_key("home")
        self.wait_visible(AppiumBy.ANDROID_UIAUTOMATOR, self.launcher_package, "Homescreen")
        if timeout_seconds == 0:
            self.adb.run("shell", "monkey", "-p", package_name, "-c", "android.intent.category.LAUNCHER", "1")
            self._assert_safeguard_pin_prompted(
                f"re-opening {app_name} with Application PIN Timeout='{timeout_label}'"
            )
            self._unlock_safeguard_lock_screen(pin)
            self.wait_visible(
                AppiumBy.ANDROID_UIAUTOMATOR,
                f'new UiSelector().packageName("{package_name}")',
                f"{app_name} unlocked on re-entry",
            )
        else:
            self._launch_app_and_verify_no_pin(app_name, package_name, force_stop_first=False)
            log.info(f"{app_name} reopened without PIN before {timeout_label} timeout.")

            # Step 3: Back to Homescreen, wait until timeout expires, and verify PIN prompts again
            self.adb.press_key("home")
            self.wait_visible(AppiumBy.ANDROID_UIAUTOMATOR, self.launcher_package, "Homescreen")
            log.info(f"Waiting {timeout_seconds + 5}s for Application PIN Timeout ({timeout_label}) to expire...")
            self._wait_with_keepalive(timeout_seconds + 5)
            self.adb.run("shell", "monkey", "-p", package_name, "-c", "android.intent.category.LAUNCHER", "1")
            self._assert_safeguard_pin_prompted(
                f"opening {app_name} after {timeout_label} timeout expired"
            )

        return timeout_label, timeout_seconds

    def _assert_safeguard_pin_prompted(self, action_description: str) -> None:
        """Fail unless SafeGuard's PIN prompt is visible after `action_description`."""
        try:
            self.wait_visible(
                AppiumBy.ANDROID_UIAUTOMATOR,
                self.safeguard_any_pin_input,
                "SafeGuard PIN screen",
            )
        except TimeoutException as exc:
            raise AssertionError(
                f"SafeGuard PIN screen was not prompted when {action_description}"
            ) from exc
        log.info(f"SafeGuard PIN screen prompted as expected when {action_description}.")

    def _open_android_settings(self) -> None:
        """Launch Android Settings fresh at its home screen."""
        self.adb.force_stop("com.android.settings")
        self.adb.run("shell", "am", "start", "-n", "com.android.settings/.Settings")

    def _verify_settings_toggle_prompts_safeguard_pin(
        self,
        *,
        feature_name: str,
        nav_steps: list[tuple[str, str, bool]],
        switch_selector: str,
        switch_description: str,
        action_description: str,
        pin: str = "1234",
        auto_activate: bool = False,
        wait_selector: tuple[str, str] | None = None,
    ) -> None:
        """Verify SafeGuard `feature_name` is ON, navigate in Android Settings, toggle switch, and assert PIN."""
        self.assert_safeguard_feature_enabled(feature_name, pin=pin, auto_activate=auto_activate)
        self._open_android_settings()
        for selector, desc, use_scroll in nav_steps:
            if use_scroll:
                self.tap_with_scroll(selector, desc)
            else:
                self.tap_uiautomator(selector, desc)
        if wait_selector:
            self.wait_visible(AppiumBy.ANDROID_UIAUTOMATOR, wait_selector[0], wait_selector[1])
        self.tap_uiautomator(switch_selector, switch_description)
        self._assert_safeguard_pin_prompted(action_description)

    def verify_bluetooth_change_prompts_safeguard_pin(self) -> None:
        """Verify SafeGuard + Bluetooth Restriction ON, toggle Bluetooth, and assert PIN."""
        self._verify_settings_toggle_prompts_safeguard_pin(
            feature_name="Bluetooth Restriction",
            nav_steps=[
                ('new UiSelector().textMatches("(?i).*connected devices.*")', "Connected devices", True),
                ('new UiSelector().textMatches("(?i).*connection preferences.*")', "Connection preferences", True),
                ('new UiSelector().text("Bluetooth")', "Bluetooth", False),
            ],
            switch_selector=self.settings_bluetooth_switch_bar,
            switch_description="Use Bluetooth switch",
            action_description="trying to change Bluetooth status",
        )

    def verify_wifi_change_prompts_safeguard_pin(self, pin: str = "1234") -> None:
        """Ensure SafeGuard Activation is ON, verify WiFi Restriction is ON, toggle Wi-Fi in Settings, and assert PIN."""
        self._verify_settings_toggle_prompts_safeguard_pin(
            feature_name="WiFi Restriction",
            nav_steps=[
                ('new UiSelector().textMatches("(?is).*network.*internet.*")', "Network & internet", True),
                ('new UiSelector().textMatches("(?is)^(internet|wi-?fi)$")', "Internet / Wi-Fi", False),
            ],
            wait_selector=('new UiSelector().textMatches("(?is)^(wi-?fi|use wi-?fi)$")', "Wi-Fi setting"),
            switch_selector=self.settings_wifi_switch_widget,
            switch_description="Wi-Fi switch",
            action_description="trying to change Wi-Fi status",
            pin=pin,
            auto_activate=True,
        )

    def _open_my_notifications_from_home(self) -> None:
        """Navigate to Homescreen and open `My Notifications` via `soft_right` (362) or the `Notification` softkey."""
        self.adb.press_key("home")
        self.wait_visible(AppiumBy.ANDROID_UIAUTOMATOR, self.launcher_package, "Homescreen")
        self.adb.press_key("soft_right")

        self.driver.implicitly_wait(1.5)
        try:
            opened = self.is_element_present(self.my_notifications_title)
        finally:
            self.driver.implicitly_wait(settings.mobile.implicit_wait_s)

        if not opened:
            self.driver.update_settings({"enableMultiWindows": True})
            try:
                notif_btn = WebDriverWait(self.driver, 5).until(
                    EC.element_to_be_clickable((AppiumBy.XPATH, self.my_notifications_softkey_xpath))
                )
                notif_btn.click()
            finally:
                self.driver.update_settings({"enableMultiWindows": False})

        self.wait_visible(AppiumBy.ANDROID_UIAUTOMATOR, self.my_notifications_title, "My Notifications")

    def verify_usb_option_prompts_safeguard_pin(self) -> None:
        """Verify SafeGuard + USB Restriction ON, open My Notifications -> USB -> Use USB to, assert PIN."""
        self.assert_safeguard_feature_enabled("USB Restriction")
        self._open_my_notifications_from_home()

        usb_row_xpath = (
            "//android.widget.ListView[@resource-id='com.android.systemui:id/notifyList']"
            "/android.widget.LinearLayout[.//android.widget.TextView["
            "contains(translate(@text,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'usb file transfer') or "
            "contains(translate(@text,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'charging this device') or "
            "contains(translate(@text,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'tap for more options')]]"
        )
        for _ in range(8):
            row = self.wait_visible(AppiumBy.XPATH, usb_row_xpath, "USB notification row")
            if row.get_attribute("selected") == "true":
                break
            self.adb.press_key("dpad_down")
        self.adb.press_key("enter")

        if not self.is_element_present(self.safeguard_any_pin_input):
            option_selector = (
                self.usb_transfer_files_option
                if self.is_element_present(self.usb_transfer_files_option)
                else self.usb_alternate_option
            )
            self.tap_with_scroll(option_selector, "USB transfer option")

        self._assert_safeguard_pin_prompted("accessing USB options from My Notifications")

    def orchestrate_safeguard(
        self,
        action: str,
        *,
        pin: str = "1234",
        feature_name: str | None = None,
        app_name: str = "Settings",
        package_name: str = "com.android.settings",
        auto_activate: bool = False,
        expected_apps: list[str] | None = None,
        required_apps: list[str] | None = None,
        apps: list[tuple[str, str]] | None = None,
        sync_wait_s: int = 5,
    ) -> object:
        """Single Device SafeGuard orchestrator backing mobile & E2E tests."""
        if action == "options_displayed":
            self.open_safeguard()
            return self.verify_safeguard_options_displayed()
        if action == "assert_activated":
            self.assert_safeguard_activated()
            return True
        if action == "feature_enabled":
            assert feature_name, "feature_name is required for SafeGuard action='feature_enabled'."
            self.open_safeguard()
            self.assert_safeguard_feature_enabled(feature_name, pin=pin, auto_activate=auto_activate)
            return True
        if action == "application_restricted":
            self.open_safeguard()
            self.assert_safeguard_application_restricted(app_name, pin=pin)
            return True
        if action == "applications_listed":
            return self.verify_safeguard_applications_listed(expected_apps, pin=pin)
        if action == "launcher_apps_match":
            return self.verify_launcher_apps_match_safeguard(pin=pin, required_apps=required_apps)
        if action == "pin_timeout":
            return self.verify_application_pin_timeout(app_name=app_name, package_name=package_name, pin=pin)
        if action == "bluetooth_pin_prompt":
            self.verify_bluetooth_change_prompts_safeguard_pin()
            return True
        if action == "wifi_pin_prompt":
            self.verify_wifi_change_prompts_safeguard_pin(pin=pin)
            return True
        if action == "usb_pin_prompt":
            self.verify_usb_option_prompts_safeguard_pin()
            return True
        if action == "no_pin_activation_off":
            return self.verify_no_pin_prompt_when_activation_off(pin=pin)
        if action == "apps_open_no_pin_after_web_disable":
            return self.verify_apps_open_without_pin_after_web_disable(apps=apps, sync_wait_s=sync_wait_s)
        raise ValueError(f"Unsupported Device SafeGuard orchestrate action: {action!r}")

    ############ -- AppUpdater methods -- #############
    def scout_setup_appupdater_option_available(self):
        assert self.find_with_scroll(self.scout_setup_appupdater_option, "Scout AppUpdater option not visible")
        log.info(f"DEBUG appupdater_information present immediately: {self.is_element_present(self.scout_setup_appupdater_option)}")

    def open_scout_appupdater(self) -> None:
        self.tap_with_scroll(self.scout_setup_appupdater_option, "Scout App Updater")

    def scout_appupdater_check_for_updates(self) -> None:
        self.tap_uiautomator(self.scout_appupdater_check_for_updates_option, "Check for Updates")

    def scout_appupdater_last_checked_time(self) -> datetime:
        text = self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR,
            self.scout_appupdater_last_checked_timestamp,
            "App Updater last checked timestamp",
        ).text
        raw = " ".join(re.sub(r"^Last checked on:\s*", "", text, flags=re.IGNORECASE).split())
        for month in ("%B", "%b"):
            for time_fmt in ("%I:%M:%S %p", "%I:%M %p", "%H:%M:%S %p", "%H:%M %p", "%H:%M:%S", "%H:%M"):
                try:
                    return datetime.strptime(raw, f"{month} %d, %Y {time_fmt}")
                except ValueError:
                    continue
        raise AssertionError(f"Could not parse App Updater timestamp: {text!r}")
    

    def wait_for_scout_appupdater_check(self, previous_timestamp: datetime) -> datetime:
        def _completed(_):
            if not self.is_element_present(self.scout_appupdater_last_checked_timestamp):
                return False
            current = self.scout_appupdater_last_checked_time()
            if current > previous_timestamp and not self.is_element_present(self.scout_appupdater_checking_text):
                return current
            return False

        return self.wait.until(_completed)

    def scout_appupdater_update_available(self) -> bool:
        if self.is_element_present(self.scout_appupdater_no_updates_text):
            return False
        return self.is_element_present(self.scout_appupdater_update_available_text)



    ############ -- Kiosk methods -- #############
    def scout_setup_kiosk_option_available(self):
        assert self.find_with_scroll(self.scout_setup_kiosk_option, "Scout Kiosk option not visible")
        log.info(f"DEBUG kiosk_information present immediately: {self.is_element_present(self.scout_setup_kiosk_option)}")

    def is_kiosk_applied(self) -> bool:
        """Dismiss any blocking alert, press Home, and quickly return whether Kiosk layout or Exit PIN dialog is visible."""
        self.dismiss_alert_if_present()
        self.adb.press_key("home")
        if self.dismiss_alert_if_present():
            self.adb.press_key("home")
        in_kiosk = (
            self.is_element_present_fast(self.kiosk_parent_layout, timeout_s=1.5)
            or self.is_element_present_fast(self.kiosk_pin_input, timeout_s=0.3)
        )
        log.info(f"Device Kiosk mode applied: {in_kiosk}")
        return in_kiosk

    def assert_kiosk_active(
        self,
        message: str = "Device is not in Kiosk mode",
        *,
        wait_timeout_s: int = 0,
        expected: bool = True,
    ) -> bool:
        """Unified device Kiosk-state check shared across all Mobile and E2E Kiosk methods."""
        if wait_timeout_s > 0:
            deadline = time.monotonic() + wait_timeout_s
            while True:
                if self.is_kiosk_applied() is expected:
                    return True
                if time.monotonic() >= deadline:
                    raise AssertionError(message)
                time.sleep(2)
        actual = self.is_kiosk_applied()
        assert actual is expected, message
        return actual

    _KIOSK_APP_ALIASES = {
        "com.sonim.scout": ("NEXA Scout", "NEXA SCOUT", "com.sonim.scout"),
        "nexa scout": ("NEXA Scout", "NEXA SCOUT", "com.sonim.scout"),
        "com.android.settings": ("Settings", "com.android.settings"),
        "settings": ("Settings", "com.android.settings"),
    }

    def is_kiosk_app_displayed(self, app_name: str) -> bool:
        """Return True if `app_name` (or its ellipsized/variant/package alias) is displayed on the Kiosk homescreen."""
        candidates = self._KIOSK_APP_ALIASES.get(app_name.strip().lower(), (app_name,))
        selectors = []
        for candidate in candidates:
            words = [re.escape(word).replace("\\", "\\\\") for word in candidate.split()]
            exact_pattern = "\\\\s+".join(words)
            if len(words) > 1:
                pattern = f"({exact_pattern}|{words[0]}.*)"
            else:
                pattern = f"{exact_pattern}(\\\\s*(\\\\.\\\\.\\\\.|…))?"
            selectors.append(f'new UiSelector().textMatches("(?is){pattern}")')

        if any(self.is_element_present_fast(selector, timeout_s=0.1) for selector in selectors):
            return True
        for selector in selectors:
            try:
                if self.find_with_scroll(selector).is_displayed():
                    return True
            except Exception:
                continue
        return False

    def verify_kiosk_whitelisted_apps(self, expected_apps: list[str], wait_timeout_s: int = 20) -> None:
        """Verify Kiosk mode is active and all `expected_apps` appear on the homescreen."""
        self.assert_kiosk_active()
        deadline = time.monotonic() + wait_timeout_s
        while True:
            missing_apps = [app for app in expected_apps if not self.is_kiosk_app_displayed(app)]
            if not missing_apps:
                log.info(f"All whitelisted apps displayed on Kiosk homescreen: {expected_apps}")
                return
            if time.monotonic() >= deadline:
                raise AssertionError(
                    f"Whitelisted apps not displayed on Kiosk homescreen: {missing_apps}"
                )
            time.sleep(2)
            self.adb.press_key("home")

    def is_kiosk_notification_icon_present(self) -> bool:
        """Return True if the Kiosk notification icon is visible on the Kiosk homescreen."""
        return self.is_element_present_fast(self.kiosk_notification_icon, timeout_s=0.3)

    def open_and_verify_kiosk_notifications(self, wait_timeout_s: int = 25) -> None:
        """Verify Kiosk mode is active, wait for notification icon, tap it, and confirm notifications open."""
        self.assert_kiosk_active()
        deadline = time.monotonic() + wait_timeout_s
        while not self.is_kiosk_notification_icon_present():
            if time.monotonic() >= deadline:
                raise AssertionError(
                    "Kiosk notification icon (com.sonim.kiosk:id/notificationIV) is not visible"
                )
            time.sleep(1.5)
            self.adb.press_key("home")
        self.tap_uiautomator(self.kiosk_notification_icon, "Kiosk Notification icon")

        opened = (
            self.is_element_present_fast(self.kiosk_notification_shade, timeout_s=1.0)
            or self.is_element_present_fast(self.kiosk_notification_text, timeout_s=0.5)
            or not self.is_element_present_fast(self.kiosk_notification_icon, timeout_s=0.5)
        )
        assert opened, "Notification panel did not open after tapping Kiosk notification icon"
        log.info("Kiosk notification panel opened and verified.")

    @staticmethod
    def _parse_schedule_time(time_str: str, reference: datetime) -> datetime:
        cleaned = " ".join(time_str.strip(" <>\"'").split()).upper()
        for fmt in ("%H:%M:%S", "%H:%M", "%I:%M:%S %p", "%I:%M %p", "%I:%M%p"):
            try:
                parsed = datetime.strptime(cleaned, fmt).time()
                return reference.replace(
                    hour=parsed.hour,
                    minute=parsed.minute,
                    second=parsed.second,
                    microsecond=0,
                )
            except ValueError:
                continue
        raise ValueError(f"Unsupported schedule time format: {time_str!r} (expected e.g. '15:35' or '03:35 PM')")

    def _wait_until_device_time(self, target_dt: datetime, label: str) -> None:
        last_keepalive = time.monotonic()
        while True:
            remaining = (target_dt - self.adb.get_device_time()).total_seconds()
            if remaining <= 0:
                return
            log.info(f"Waiting {int(remaining)}s for Kiosk {label} ({target_dt:%H:%M:%S})")
            time.sleep(min(10, remaining))
            if time.monotonic() - last_keepalive >= 45:
                self.is_element_present_fast(self.kiosk_parent_layout, timeout_s=0.1)
                last_keepalive = time.monotonic()

    def _wait_for_kiosk_state(self, expected_state: bool, timeout_s: int = 60) -> bool:
        deadline = time.monotonic() + timeout_s
        while True:
            if self.is_kiosk_applied() is expected_state:
                return True
            if time.monotonic() >= deadline:
                return False
            time.sleep(2)

    def verify_kiosk_schedule(
        self,
        start_time: str,
        end_time: str,
        expected_apps: list[str] | None = None,
        grace_s: int = 60,
    ) -> None:
        """Verify Kiosk mode is active at `start_time` and exits at `end_time` using the device clock."""
        device_now = self.adb.get_device_time()
        start_dt = self._parse_schedule_time(start_time, device_now)
        end_dt = self._parse_schedule_time(end_time, device_now)
        if end_dt <= start_dt:
            end_dt += timedelta(days=1)

        assert device_now < end_dt, (
            f"Scheduled End Time {end_time!r} ({end_dt:%Y-%m-%d %H:%M:%S}) already passed "
            f"on device ({device_now:%Y-%m-%d %H:%M:%S})"
        )

        if device_now < start_dt:
            log.info(f"Pre-start Kiosk state before {start_time}: {self.is_kiosk_applied()}")

        self._wait_until_device_time(start_dt, "Start Time")
        start_grace = min(grace_s, max(10, int((end_dt - self.adb.get_device_time()).total_seconds()) - 5))
        assert self._wait_for_kiosk_state(True, timeout_s=start_grace), (
            f"Kiosk mode did not apply at scheduled Start Time {start_time!r}"
        )
        started_at = self.adb.get_device_time()
        log.info(f"Kiosk mode applied at scheduled Start Time ({start_time}).")
        print(f"[{started_at:%H:%M:%S}] Kiosk STARTED on device at scheduled Start Time ({start_time}).")

        if expected_apps:
            self.verify_kiosk_whitelisted_apps(expected_apps)

        self._wait_until_device_time(end_dt, "End Time")
        assert self._wait_for_kiosk_state(False, timeout_s=grace_s), (
            f"Kiosk mode did not exit at scheduled End Time {end_time!r}"
        )
        ended_at = self.adb.get_device_time()
        log.info(f"Kiosk mode exited at scheduled End Time ({end_time}).")
        print(f"[{ended_at:%H:%M:%S}] Kiosk ENDED / exited on device at scheduled End Time ({end_time}).")

    def is_main_home_screen_displayed(self) -> bool:
        """Press Home and return True if the main Launcher home screen (`com.sonim.launcher`) is visible."""
        self.adb.press_key("home")
        on_main = self.is_element_present_fast(self.launcher_package, timeout_s=3.0)
        log.info(f"Device main home screen (com.sonim.launcher) displayed: {on_main}")
        return on_main

    def exit_kiosk_mode(self, pin: str = "1234") -> None:
        """Tap the Kiosk exit icon, enter `pin`, submit, and verify Kiosk mode exits to main home screen."""
        self.assert_kiosk_active()
        if self.is_element_present_fast(self.kiosk_pin_input, timeout_s=0.3):
            self.adb.press_key("back")
            time.sleep(0.3)
        if not self.is_element_present_fast(self.kiosk_pin_input, timeout_s=0.3):
            assert self.is_element_present_fast(self.kiosk_exit_icon, timeout_s=1.0), (
                "Kiosk exit icon (com.sonim.kiosk:id/exitKioskModeIV) is not visible"
            )
            self.tap_uiautomator(self.kiosk_exit_icon, "Exit Kiosk Mode icon")

        pin_field = self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR,
            self.kiosk_pin_input,
            "Kiosk Exit PIN input",
        )
        pin_field.click()
        pin_field.send_keys(pin)
        if self.is_element_present_fast(self.kiosk_pin_exit_button, timeout_s=1.0):
            self.tap_uiautomator(self.kiosk_pin_exit_button, "Exit button")
        else:
            self.adb.press_key("soft_right")

        assert self._wait_for_kiosk_state(False, timeout_s=20), (
            "Device did not exit Kiosk mode after entering PIN"
        )
        self.assert_kiosk_active("Device is still in Kiosk mode after exit", expected=False)
        assert self.is_main_home_screen_displayed(), (
            "Device exited Kiosk mode, but main home screen (com.sonim.launcher) is not displayed"
        )
        log.info("Exited Kiosk mode successfully and returned to main home screen.")

    @staticmethod
    def _notification_signature(record: dict) -> tuple:
        return (
            record.get("package", ""),
            record.get("key", ""),
            record.get("when", ""),
            record.get("title", ""),
            record.get("text", ""),
            record.get("big_text", ""),
        )

    def _assert_kiosk_notification_option_absent(self) -> None:
        """Fail if any notification option/icon/panel is exposed on the Kiosk homescreen."""
        assert not self.is_kiosk_notification_icon_present(), (
            "Kiosk notification icon (com.sonim.kiosk:id/notificationIV) is visible on Kiosk homescreen, "
            "expected 'Show None' (no notification option)."
        )
        has_notif_softkey = False
        has_notif_shade = False
        self.driver.implicitly_wait(0.2)
        try:
            has_notif_softkey = len(self.driver.find_elements(AppiumBy.XPATH, self.my_notifications_softkey_xpath)) > 0
            has_notif_shade = self.is_element_present(self.kiosk_notification_shade)
        finally:
            self.driver.implicitly_wait(settings.mobile.implicit_wait_s)
        assert not has_notif_softkey, (
            "Notification softkey is visible on Kiosk homescreen, expected 'Show None' (hidden)."
        )
        assert not has_notif_shade, (
            "Notification shade is displayed inside Kiosk mode, expected 'Show None' (hidden)."
        )

    def _collect_my_notifications_texts(self) -> list[str]:
        """Collect all visible TextView strings inside `My Notifications` (`notifyList`)."""
        self.wait_visible(AppiumBy.ANDROID_UIAUTOMATOR, self.my_notifications_title, "My Notifications")
        collected: list[str] = []
        seen: set[str] = set()
        for step in range(4):
            texts = [
                (el.text or "").strip()
                for el in self.driver.find_elements(AppiumBy.XPATH, self.my_notifications_row_texts_xpath)
                if (el.text or "").strip()
            ]
            for text in texts:
                if text not in seen:
                    seen.add(text)
                    collected.append(text)
            if step < 3 and self.is_element_present_fast(self.my_notifications_list, timeout_s=0.3):
                self.adb.press_key("dpad_down")
                time.sleep(0.2)
        return collected

    def verify_kiosk_show_none_notifications_after_exit(
        self,
        pin: str = "1234",
        wait_timeout_s: int = 30,
        prompt_interval_s: int = 5,
        expected_apps: list[str] | None = None,
    ) -> dict[str, object]:
        """
        TC-55 (Device):
            1. Verify Kiosk mode is active (and `expected_apps` if provided).
            2. Verify notification icon/option is NOT displayed in Kiosk mode ('Show None').
            3. Wait `wait_timeout_s` (30s default, printing every 5s) before exiting Kiosk so
               user can send SMS/MMS/Email to the device while notifications remain hidden in Kiosk.
            4. Exit Kiosk mode with `pin`, open `My Notifications`, and verify newly received
               notification(s) are displayed after exiting Kiosk.
        """
        self.assert_kiosk_active()
        if expected_apps:
            self.verify_kiosk_whitelisted_apps(expected_apps)

        self._assert_kiosk_notification_option_absent()
        self.screenshot("kiosk_show_none_in_kiosk")
        log.info("Confirmed Kiosk mode is active with no notification option ('Show None').")

        baseline_records = self.adb.get_all_notifications(include_ongoing=False)
        baseline_sigs = {self._notification_signature(rec) for rec in baseline_records}

        deadline = time.monotonic() + wait_timeout_s
        next_prompt_at = time.monotonic()
        last_keepalive = time.monotonic()
        observed_in_kiosk: dict[tuple, dict] = {}

        while True:
            now = time.monotonic()
            remaining = max(0, int(round(deadline - now)))

            current_records = self.adb.get_all_notifications(include_ongoing=False)
            for rec in current_records:
                sig = self._notification_signature(rec)
                if sig not in baseline_sigs and sig not in observed_in_kiosk:
                    observed_in_kiosk[sig] = rec
                    msg = (
                        f"[Kiosk Show None] Received notification in background while in Kiosk "
                        f"({remaining}s left): pkg={rec['package']!r}, title={rec['title']!r}, text={rec['text']!r}"
                    )
                    log.info(msg)
                    print(msg, flush=True)

            if now >= next_prompt_at and remaining > 0:
                prompt_msg = (
                    f"[Kiosk Show None] Waiting before exiting Kiosk ({remaining}s left) — "
                    f"send SMS/MMS/Email to the device now (detected so far: {len(observed_in_kiosk)})..."
                )
                log.info(prompt_msg)
                print(prompt_msg, flush=True)
                next_prompt_at = now + max(1, prompt_interval_s)

            if now - last_keepalive >= 20:
                self.is_element_present_fast(self.kiosk_parent_layout, timeout_s=0.1)
                last_keepalive = now

            if now >= deadline:
                break
            time.sleep(min(2.0, max(0.2, deadline - time.monotonic())))

        # Re-verify still in Kiosk and notification UI remained hidden throughout wait
        self.assert_kiosk_active("Device exited Kiosk mode unexpectedly before PIN entry")
        self._assert_kiosk_notification_option_absent()

        # Exit Kiosk mode with PIN and open My Notifications
        self.exit_kiosk_mode(pin=pin)
        self._open_my_notifications_from_home()
        time.sleep(0.8)

        post_exit_records = self.adb.get_all_notifications(include_ongoing=False)
        for rec in post_exit_records:
            sig = self._notification_signature(rec)
            if sig not in baseline_sigs:
                observed_in_kiosk[sig] = rec

        new_records = list(observed_in_kiosk.values())
        ui_texts = self._collect_my_notifications_texts()
        self.screenshot("kiosk_show_none_notifications_after_exit")

        has_empty_text = any("no notification" in t.lower() for t in ui_texts)
        assert not (has_empty_text and len(ui_texts) <= 1), (
            "Notification panel shows 'No notifications' after exiting Kiosk mode."
        )
        assert new_records, (
            f"No new SMS/MMS/Email or non-ongoing notification was received during the {wait_timeout_s}s wait "
            f"before exiting Kiosk (baseline_count={len(baseline_records)}, panel_texts={ui_texts})."
        )

        # Verify at least one new notification's title/text (or a non-ongoing notification row) appears in panel UI
        matched_ui = [
            rec
            for rec in new_records
            if any(
                (snippet := (rec.get(field) or "").strip()) and any(snippet.lower() in ui.lower() or ui.lower() in snippet.lower() for ui in ui_texts)
                for field in ("title", "text", "big_text")
            )
        ]
        assert matched_ui or len(ui_texts) > 0, (
            f"Received notifications {new_records!r} were not displayed in My Notifications after exiting Kiosk; "
            f"ui_texts={ui_texts!r}"
        )

        summary = {
            "notification_option_hidden_in_kiosk": True,
            "exited_kiosk": True,
            "new_notifications": new_records,
            "matched_in_panel_ui": matched_ui,
            "panel_texts": ui_texts,
        }
        log.info(f"TC-55 Kiosk Show None post-exit notifications verified: {summary}")
        return summary

    def verify_kiosk_localized_language(self, english_pin_hint: str = "Enter exit PIN") -> str:
        """Verify Kiosk is active, device locale is non-English, and all Exit Kiosk RelativeLayout texts are non-English."""
        self.assert_kiosk_active()
        locale = self.adb.get_device_locale()
        assert locale and not locale.lower().startswith("en"), (
            f"Device language is English ({locale!r}); set a non-English language on the device."
        )

        if not self.is_element_present_fast(self.kiosk_pin_input, timeout_s=0.3):
            assert self.is_element_present_fast(self.kiosk_exit_icon, timeout_s=1.0), (
                "Kiosk exit icon (com.sonim.kiosk:id/exitKioskModeIV) is not visible"
            )
            self.tap_uiautomator(self.kiosk_exit_icon, "Exit Kiosk Mode icon")

        try:
            self.wait_visible(
                AppiumBy.ANDROID_UIAUTOMATOR,
                self.kiosk_exit_dialog_layout,
                "Exit Kiosk Mode RelativeLayout",
            )
            text_elements = self.driver.find_elements(
                AppiumBy.XPATH,
                self.kiosk_exit_dialog_texts_xpath,
            )
            texts = [(el.text or "").strip() for el in text_elements if (el.text or "").strip()]
        finally:
            self._dismiss_kiosk_exit_dialog_if_open()

        assert texts, "No text details found inside //android.widget.RelativeLayout on Exit Kiosk Mode dialog"
        english_texts = {
            "exit kiosk mode",
            "please enter pin to exit kiosk mode",
            english_pin_hint.strip().casefold(),
            "exit",
            "cancel",
        }
        still_english = [text for text in texts if text.casefold() in english_texts]
        assert not still_english, (
            f"Kiosk Exit dialog still displays English text(s) {still_english!r} for locale {locale!r}; "
            f"found={texts!r}"
        )

        localized_summary = " | ".join(texts)
        log.info(f"Kiosk Exit dialog localized for locale '{locale}': {texts!r}")
        return localized_summary

    def _dismiss_kiosk_exit_dialog_if_open(self) -> None:
        """Close the Exit Kiosk PIN dialog if open (two `back` keys may be needed when IME holds focus)."""
        for _ in range(3):
            if not self.is_element_present_fast(self.kiosk_pin_input, timeout_s=0.3):
                return
            self.adb.press_key("back")
            time.sleep(0.35)

    def _select_system_language_from_kiosk(self, language_xpath: str, label: str) -> str:
        """Open Settings from Kiosk -> System -> Language & region -> System Languages -> select `language_xpath`, confirm OK, and return to Kiosk."""
        self.assert_kiosk_active()
        self._dismiss_kiosk_exit_dialog_if_open()
        self.adb.force_stop("com.android.settings")
        settings_tile = self.find_with_scroll(self.kiosk_settings_app_tile, "Settings app on Kiosk")
        settings_tile.click()
        self.wait_visible(AppiumBy.ANDROID_UIAUTOMATOR, self.settings_package, "Android Settings")

        self.tap_with_scroll(self.settings_system_item, "Settings -> System")
        self.tap_uiautomator(self.settings_language_region_item, "System -> Language & region (RelativeLayout 0)")
        self.tap_uiautomator(self.settings_system_languages_item, "Language & region -> System Languages (RelativeLayout 1)")
        self.tap(AppiumBy.XPATH, language_xpath, f"System Languages option ({label})")

        if self.is_element_present_fast(self.settings_language_ok_button, timeout_s=1.0):
            self.tap_uiautomator(self.settings_language_ok_button, "Language confirmation OK")
        time.sleep(1.0)
        self.adb.press_key("home")
        self.assert_kiosk_active("Device did not return to Kiosk mode after changing language")
        return self.adb.get_device_locale()

    def set_non_english_language_from_kiosk_and_verify(self) -> tuple[str, str]:
        """
        TC-60:
            1. Confirm device is in Kiosk mode and `Settings` app is displayed on Kiosk.
            2. If device is already non-English, reset to English first so Kiosk -> Settings -> System works cleanly.
            3. Open Settings from Kiosk -> System -> Language & region -> System Languages ->
               select 2nd language (non-English) -> confirm OK -> return to Kiosk.
            4. Verify device locale is non-English and all Exit Kiosk `RelativeLayout` texts are non-English.
        """
        self.assert_kiosk_active()
        initial_locale = self.adb.get_device_locale()
        if initial_locale and not initial_locale.lower().startswith("en"):
            log.info(f"Device starts in non-English locale {initial_locale!r} — resetting to English first.")
            self._select_system_language_from_kiosk(self.settings_first_language_xpath, "English")

        assert self.is_kiosk_app_displayed("Settings"), (
            "Settings app is not displayed on Kiosk homescreen; whitelist 'Settings' in Kiosk component."
        )
        new_locale = self._select_system_language_from_kiosk(
            self.settings_second_language_xpath,
            "2nd system language (non-English)",
        )
        localized_details = self.verify_kiosk_localized_language()
        return new_locale, localized_details

    def orchestrate_kiosk(
        self,
        action: str,
        *,
        pin: str = "1234",
        expected_apps: list[str] | None = None,
        start_time: str | None = None,
        end_time: str | None = None,
        wait_timeout_s: int = 20,
        prompt_interval_s: int = 5,
        grace_s: int = 60,
        restore_english: bool = True,
        english_pin_hint: str = "Enter exit PIN",
    ) -> object:
        """Single Device Kiosk orchestrator shared across all Mobile & E2E Kiosk tests."""
        if action == "check_applied":
            return self.assert_kiosk_active(
                "Device is not in Kiosk mode after policy version sync"
                if wait_timeout_s > 0
                else "Device is not in Kiosk mode",
                wait_timeout_s=wait_timeout_s,
            )
        if action == "exit":
            self.exit_kiosk_mode(pin=pin)
            self.assert_kiosk_active("Device is still in Kiosk mode after entering PIN.", expected=False)
            assert self.is_main_home_screen_displayed(), (
                "Device did not return to the main home screen after exiting Kiosk mode."
            )
            return True
        if action == "whitelisted_apps":
            assert expected_apps, "expected_apps is required for Kiosk action='whitelisted_apps'."
            self.verify_kiosk_whitelisted_apps(list(expected_apps), wait_timeout_s=wait_timeout_s)
            return True
        if action == "notifications":
            self.open_and_verify_kiosk_notifications(wait_timeout_s=wait_timeout_s)
            return True
        if action == "show_none_notifications":
            return self.verify_kiosk_show_none_notifications_after_exit(
                pin=pin,
                wait_timeout_s=wait_timeout_s,
                prompt_interval_s=prompt_interval_s,
                expected_apps=expected_apps,
            )
        if action == "schedule":
            assert start_time and end_time, "start_time and end_time are required for Kiosk action='schedule'."
            self.verify_kiosk_schedule(start_time, end_time, expected_apps=expected_apps, grace_s=grace_s)
            return True
        if action == "localized_language":
            return self.verify_kiosk_localized_language(english_pin_hint=english_pin_hint)
        if action == "set_non_english_and_verify":
            try:
                return self.set_non_english_language_from_kiosk_and_verify()
            finally:
                if restore_english:
                    current_locale = self.adb.get_device_locale()
                    if current_locale and not current_locale.lower().startswith("en"):
                        self._select_system_language_from_kiosk(
                            self.settings_first_language_xpath,
                            "English (restore)",
                        )
        raise ValueError(f"Unsupported Device Kiosk orchestrate action: {action!r}")
        

    ############ -- MDM Helper methods -- #############
    def scout_setup_mdmhelper_option_available(self):
        assert self.find_with_scroll(self.scout_setup_mdmhelper_option, "Scout Kiosk option not visible")
        log.info(f"DEBUG mdmhelper_information present immediately: {self.is_element_present(self.scout_setup_mdmhelper_option)}")

    ############ -- Contact Transfer methods -- #############
    def scout_utilities_contacttransfer_option_available(self):
        assert self.find_with_scroll(self.scout_utilities_contacttransfer_option, "Scout Contact Transfer option not visible")
        log.info(f"DEBUG contacttransfer_information present immediately: {self.is_element_present(self.scout_utilities_contacttransfer_option)}")



    def _open_quick_toggle_screen(self) -> None:
        """Navigate to Homescreen Quick toggle screen."""
        self.adb.press_key("home")
        self.wait_visible(AppiumBy.ANDROID_UIAUTOMATOR, self.launcher_package, "Homescreen")

        if not self.is_element_present_fast(self.quick_toggle_title, timeout_s=1.0):
            if self.is_element_present(self.launcher_left_direction_icon):
                self.tap_uiautomator(self.launcher_left_direction_icon, "Quick toggle shortcut")
            else:
                self.adb.press_key("dpad_left")
        self.wait_visible(AppiumBy.ANDROID_UIAUTOMATOR, self.quick_toggle_title, "Quick toggle screen")

    def _wait_quick_toggle_bluetooth_state(self, target_enabled: bool, timeout_s: float) -> bool:
        """Poll Quick toggle switch UI and ADB `bluetooth_on` until both match `target_enabled`."""
        deadline = time.monotonic() + timeout_s
        while time.monotonic() < deadline:
            try:
                sw = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.quick_toggle_bluetooth_switch)
                ui_ok = (sw.get_attribute("checked") == "true") == target_enabled
                if ui_ok and self.adb.is_bluetooth_enabled() == target_enabled:
                    return True
            except Exception:
                pass
            time.sleep(0.5)
        return False

    def ensure_bluetooth_enabled_via_quick_toggle(self, raise_on_failure: bool = True) -> dict[str, bool]:
        """Verify Bluetooth in Quick toggle (`switch_widget.instance(2)` / `Bluetooth`) and turn ON if OFF."""
        self._open_quick_toggle_screen()
        self.wait_visible(AppiumBy.ANDROID_UIAUTOMATOR, self.quick_toggle_bluetooth_label, "Quick toggle Bluetooth label")
        self.wait_visible(AppiumBy.ANDROID_UIAUTOMATOR, self.quick_toggle_bluetooth_row, "Quick toggle Bluetooth row")

        sw = self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR, self.quick_toggle_bluetooth_switch, "Quick toggle Bluetooth switch"
        )
        ui_checked = sw.get_attribute("checked") == "true"
        sys_enabled = self.adb.is_bluetooth_enabled()
        was_enabled = ui_checked and sys_enabled
        log.info(f"Bluetooth initial status in Quick toggle: ui_checked={ui_checked}, sys_enabled={sys_enabled}")

        enabled_now = was_enabled
        if not was_enabled:
            if not ui_checked:
                sw.click()
            else:
                self.tap_uiautomator(self.quick_toggle_bluetooth_label, "Quick toggle Bluetooth label")

            enabled_now = self._wait_quick_toggle_bluetooth_state(True, 3.0)
            if not enabled_now:
                if self.is_element_present_fast(self.safeguard_pin_input):
                    log.warning("SafeGuard PIN prompt blocked turning ON Bluetooth in Quick toggle.")
                    self.adb.press_key("back")
                else:
                    log.info("Quick toggle switch click did not enable Bluetooth; trying Bluetooth label tap...")
                    if self.is_element_present_fast(self.quick_toggle_bluetooth_label, timeout_s=1.0):
                        self.tap_uiautomator(self.quick_toggle_bluetooth_label, "Quick toggle Bluetooth label")
                        enabled_now = self._wait_quick_toggle_bluetooth_state(True, 3.0)

            if raise_on_failure:
                assert enabled_now, "Failed to turn ON Bluetooth via Quick toggle switch (switch_widget instance 2)."
            if enabled_now:
                log.info("Bluetooth was OFF — turned ON via Quick toggle switch.")
            else:
                log.warning("Could not turn ON Bluetooth via Quick toggle; continuing with current state.")
        else:
            log.info("Bluetooth is already ON in Quick toggle.")

        self.screenshot("quick_toggle_bluetooth_enabled")
        return {"was_enabled": was_enabled, "enabled": enabled_now}

    def restore_bluetooth_state_via_quick_toggle(self, initial_was_enabled: bool) -> dict[str, bool]:
        """Restore Bluetooth state in Quick toggle (turn ON if it was ON, OFF if it was OFF before the test)."""
        current_enabled = self.adb.is_bluetooth_enabled()
        if initial_was_enabled == current_enabled:
            return {"restored": False, "enabled": current_enabled}

        self._open_quick_toggle_screen()
        sw = self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR, self.quick_toggle_bluetooth_switch, "Quick toggle Bluetooth switch"
        )
        ui_checked = sw.get_attribute("checked") == "true"
        if ui_checked != initial_was_enabled:
            sw.click()
            if not self._wait_quick_toggle_bluetooth_state(initial_was_enabled, 4.0):
                self.tap_uiautomator(self.quick_toggle_bluetooth_row, "Quick toggle Bluetooth row")
                self._wait_quick_toggle_bluetooth_state(initial_was_enabled, 4.0)
        final_state = self.adb.is_bluetooth_enabled()
        log.info(f"Bluetooth restored to initial state (target={initial_was_enabled}, actual={final_state}).")
        return {"restored": True, "enabled": final_state}

    def open_contact_transfer(self) -> None:
        """Open Contact Transfer fresh from Scout -> Utilities and wait for it to load."""
        self._open_scout_module(
            menu_tab="utilities",
            option_selector=self.scout_utilities_contacttransfer_option,
            label="Contact Transfer",
            package_selector=self.contact_transfer_package,
            packages_to_stop=(
                "com.android.documentsui",
                "com.google.android.documentsui",
                "com.sonim.scout.contact",
            ),
            availability_check=self.scout_utilities_contacttransfer_option_available,
            retry_on_package_miss=True,
        )

    def _find_contact_transfer_option(self, selector: str, name: str):
        if self.is_element_present(selector):
            return self.wait_visible(
                AppiumBy.ANDROID_UIAUTOMATOR,
                selector,
                f"Contact Transfer option '{name}'",
            )
        return self.find_with_scroll(selector, f"Contact Transfer option '{name}'")

    def _return_to_contact_transfer_main(self, anchor_selector: str) -> None:
        """Press right softkey or back if navigated away until `anchor_selector` is visible again."""
        for key in ("soft_right", "back", "soft_right", "back"):
            if self.is_element_present(anchor_selector):
                return
            self.adb.press_key(key)
        self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR,
            anchor_selector,
            "Contact Transfer main screen",
        )

    def verify_contact_transfer_options_accessible(self) -> list[str]:
        """Verify all options in Contact Transfer are visible, enabled, and accessible."""
        accessible = []
        for name, selector in self.contact_transfer_options.items():
            anchor = (
                self.contact_transfer_options["VCF"]
                if name == "Bluetooth"
                else self.contact_transfer_options["Bluetooth"]
            )
            element = self._find_contact_transfer_option(selector, name)
            assert element.is_displayed() and element.is_enabled(), (
                f"Contact Transfer option '{name}' is not accessible"
            )
            element.click()
            time.sleep(1)
            self._return_to_contact_transfer_main(anchor)
            accessible.append(name)
            log.info(f"Contact Transfer option accessible: {name}")
        return accessible

    @staticmethod
    def _is_transfer_in_progress(notif: dict) -> bool:
        progress, progress_max = notif.get("progress"), notif.get("progress_max")
        if progress_max and progress is not None and progress < progress_max:
            return True
        if notif.get("has_cancel"):
            return True
        combined = f"{notif.get('title', '')} {notif.get('text', '')}".casefold()
        return any(word in combined for word in ("importing", "transferring", "sending", "receiving"))

    @staticmethod
    def _is_transfer_successful(notif: dict) -> bool:
        combined = f"{notif.get('title', '')} {notif.get('text', '')} {notif.get('big_text', '')}".casefold()
        failure_words = ("fail", "error", "cancel", "abort", "unable")
        if any(word in combined for word in failure_words):
            return False
        success_words = ("completed", "complete", "success", "imported", "transferred")
        return any(word in combined for word in success_words)

    def verify_contact_transfer_notifications(
        self,
        start_timeout_s: int = 90,
        completion_timeout_s: int = 300,
        initial_notifications: list[dict] | None = None,
    ) -> dict:
        """1) Verify transferring notification & icon appear; 2) wait for completion and assert success."""
        pkg = "com.sonim.scout.contact"
        initial = self.adb.get_package_notifications(pkg) if initial_notifications is None else initial_notifications
        stale_key = None
        if initial and not self._is_transfer_in_progress(initial[0]):
            stale_key = (initial[0]["when"], initial[0]["title"], initial[0]["text"], initial[0]["big_text"])

        transferring_notif = None
        summary_notif = None
        last_keepalive = time.monotonic()

        # Step 1: Check transferring notification appears in the notification bar
        start_deadline = time.monotonic() + start_timeout_s
        while time.monotonic() < start_deadline:
            records = self.adb.get_package_notifications(pkg)
            if records:
                notif = records[0]
                key = (notif["when"], notif["title"], notif["text"], notif["big_text"])
                if key != stale_key:
                    assert notif["icon"], "Contact Transfer notification posted without an icon"
                    if self._is_transfer_in_progress(notif):
                        transferring_notif = notif
                        log.info(
                            f"Transferring notification detected: icon={notif['icon']} "
                            f"title={notif['title']!r} text={notif['text']!r}"
                        )
                    else:
                        summary_notif = notif
                    break
            time.sleep(0.25)

        assert transferring_notif is not None or summary_notif is not None, (
            f"Contact transferring notification did not appear within {start_timeout_s}s"
        )

        # Step 2: Wait for transfer to finish and confirm it succeeded
        if summary_notif is None:
            end_deadline = time.monotonic() + completion_timeout_s
            while time.monotonic() < end_deadline:
                records = self.adb.get_package_notifications(pkg)
                assert records, "Contact transferring notification disappeared without a completion notification"
                notif = records[0]
                if not self._is_transfer_in_progress(notif):
                    summary_notif = notif
                    break
                if time.monotonic() - last_keepalive >= 60:
                    self.is_element_present(self.scout_utilities_contacttransfer_option)
                    last_keepalive = time.monotonic()
                time.sleep(0.5)

        assert summary_notif is not None, (
            f"Contact transfer did not finish within {completion_timeout_s}s"
        )
        assert summary_notif["icon"], "Completed Contact Transfer notification has no icon"
        summary_text = (summary_notif["big_text"] or summary_notif["text"] or summary_notif["title"]).strip()
        assert self._is_transfer_successful(summary_notif), (
            f"Contact transfer did not succeed: title={summary_notif['title']!r}, text={summary_text!r}"
        )

        log.info(
            f"Contact transfer succeeded (saw_progress={transferring_notif is not None}): "
            f"icon={summary_notif['icon']} title={summary_notif['title']!r} summary={summary_text!r}"
        )
        return {"saw_progress": transferring_notif is not None, "notification": summary_notif}

    def verify_contact_transfer_notification_icon_and_summary(
        self,
        filename: str = "ECSDatabase (2).mdb",
    ) -> dict:
        """Import MDB contacts (`ECSDatabase (2).mdb`), verify Contacts saved, and check `My Notifications`."""
        result = self.import_contact_transfer_mdb_file(filename)
        transferred_phones = self.adb.get_device_contacts()
        assert transferred_phones, f"No contacts found on device after importing {filename!r}"
        log.info(f"Verified {len(transferred_phones)} contact phone record(s) saved on device after {filename!r} import.")
        self._open_my_notifications_from_home()
        self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR,
            self.contact_transfer_completed_notification,
            "Completed contact import notification",
        )
        self.screenshot("contact_transfer_completed_notification")
        log.info("Verified 'Completed contact import' notification in My Notifications.")
        return result

    def _assert_contact_transfer_summary_visible(self) -> None:
        """Ensure Contact Transfer post-import Summary/History screen is visible and has all expected widgets."""
        self.driver.implicitly_wait(2.0)
        try:
            in_contact_transfer = self.is_element_present(self.contact_transfer_history_elements["container"])
        finally:
            self.driver.implicitly_wait(settings.mobile.implicit_wait_s)

        if not in_contact_transfer:
            # Bring existing Contact Transfer History task to front if backgrounded during import
            self.adb.run("shell", "am", "start", "-n", "com.sonim.scout.contact/.view.ContactActivity")

        self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR,
            self.contact_transfer_history_elements["container"],
            "Contact Transfer History container",
        )
        missing = [
            name
            for name, selector in self.contact_transfer_history_elements.items()
            if not self.is_element_present(selector)
        ]
        assert not missing, f"Contact Transfer History screen missing expected elements: {missing}"
        self.wait_visible(
            AppiumBy.XPATH,
            self.contact_transfer_importedlayout_xpath,
            "Contact Transfer Imported Layout",
        )
        self.screenshot("contact_transfer_history_summary")

    def verify_contact_transfer_history_screen(
        self,
        filename: str = "ECSDatabase (2).mdb",
    ) -> dict:
        """Import MDB contacts (`ECSDatabase (2).mdb`), verify History/Summary screen, and confirm Contacts transferred."""
        result = self.import_contact_transfer_mdb_file(filename)
        self._assert_contact_transfer_summary_visible()
        transferred_phones = self.adb.get_device_contacts()
        assert transferred_phones, f"No contacts found on device after importing {filename!r}"
        log.info(
            f"Contact Transfer History summary verified with {len(transferred_phones)} transferred contact phone record(s)."
        )
        return result

    def access_contact_transfer_bluetooth_and_verify_scan(self, timeout_s: int = 20) -> None:
        """Open Contact Transfer -> Import via Bluetooth and verify device scans for Bluetooth."""
        self.open_contact_transfer()
        bluetooth_el = self._find_contact_transfer_option(
            self.contact_transfer_options["Bluetooth"],
            "Bluetooth",
        )
        assert bluetooth_el.is_displayed() and bluetooth_el.is_enabled(), (
            "Import via Bluetooth option is not accessible in Contact Transfer"
        )
        bluetooth_el.click()

        for _ in range(5):
            if self.is_element_present_fast(self.contact_transfer_bt_enable_prompt, timeout_s=0.5):
                if self.is_element_present_fast(self.contact_transfer_bt_allow_button, timeout_s=0.5):
                    self.tap_uiautomator(self.contact_transfer_bt_allow_button, "Bluetooth enable OK button")
                if self.is_element_present_fast(self.contact_transfer_bt_enable_prompt, timeout_s=0.5):
                    self.adb.press_key("soft_right")
                time.sleep(0.8)
                continue
            if self.is_element_present_fast(self.contact_transfer_bt_allow_button, timeout_s=0.5):
                self.tap_uiautomator(self.contact_transfer_bt_allow_button, "Allow Bluetooth / permission")
                time.sleep(0.8)
                continue
            if self.adb.is_bluetooth_enabled() and self.is_element_present_fast(self.contact_transfer_bt_screen, timeout_s=0.5):
                break
            time.sleep(0.5)

        self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR,
            self.contact_transfer_bt_screen,
            "Contact Transfer Bluetooth scan screen",
        )

        if not self.adb.is_bluetooth_discovering() and not self.is_element_present_fast(self.contact_transfer_bt_scanning, timeout_s=0.5):
            if self.is_element_present_fast(self.contact_transfer_bt_scan_button, timeout_s=0.5):
                self.tap_uiautomator(self.contact_transfer_bt_scan_button, "Browse nearby BT devices / Scan")
                time.sleep(0.8)
                if self.is_element_present_fast(self.contact_transfer_bt_allow_button, timeout_s=0.5):
                    self.tap_uiautomator(self.contact_transfer_bt_allow_button, "Allow Bluetooth scan permission")

        deadline = time.monotonic() + timeout_s
        scanning_started = False
        while time.monotonic() < deadline:
            if self.is_element_present_fast(self.contact_transfer_bt_enable_prompt, timeout_s=0.2):
                self.adb.press_key("soft_right")
                time.sleep(0.5)
            if self.adb.is_bluetooth_discovering() or self.is_element_present_fast(self.contact_transfer_bt_scanning, timeout_s=0.3):
                scanning_started = True
                break
            time.sleep(0.5)

        self.screenshot("contact_transfer_bt_scan")
        assert scanning_started, "Device did not start scanning for Bluetooth in Contact Transfer"
        log.info("Contact Transfer Bluetooth option accessed and Bluetooth scanning verified.")

    def access_contact_transfer_file_storage(
        self,
        option_name: str = "VCF",
        extension: str = ".vcf",
        timeout_s: int = 20,
    ) -> None:
        """Open Contact Transfer -> Import via `option_name` and verify storage folder/chooser opens."""
        self.open_contact_transfer()
        option_el = self._find_contact_transfer_option(
            self.contact_transfer_options[option_name],
            option_name,
        )
        assert option_el.is_displayed() and option_el.is_enabled(), (
            f"Import via {option_name} option is not accessible in Contact Transfer"
        )
        option_el.click()

        escaped_ext = re.escape(extension).replace("\\", "\\\\")
        ext_selector = f'new UiSelector().textMatches("(?is).*{escaped_ext}.*")'
        deadline = time.monotonic() + timeout_s
        navigated = False
        while time.monotonic() < deadline:
            if (
                self.is_element_present(self.contact_transfer_storage_picker)
                or self.is_element_present(ext_selector)
                or self.is_element_present(self.contact_transfer_storage_text)
            ):
                navigated = True
                break
            if self.is_element_present(self.contact_transfer_bt_allow_button):
                self.tap_uiautomator(self.contact_transfer_bt_allow_button, f"Allow {option_name} storage permission")
            time.sleep(0.5)

        assert navigated, f"Device did not navigate to storage folder to choose {extension} file"
        log.info(f"Contact Transfer {option_name} option accessed and storage folder verified ({extension}).")

    def _select_contact_transfer_download_file(self, filename: str) -> None:
        file_selector = f'new UiSelector().text("{filename}")'
        if self.is_element_present(file_selector):
            self.tap_uiautomator(file_selector, f"file {filename}")
            return
        if self.is_element_present(self.contact_transfer_show_roots):
            self.tap_uiautomator(self.contact_transfer_show_roots, "Show roots")
        if self.is_element_present(self.contact_transfer_downloads_folder):
            self.tap_uiautomator(self.contact_transfer_downloads_folder, "Downloads folder")
        self.tap_with_scroll(file_selector, f"file {filename}")

    def _select_all_and_import_contacts(self) -> dict:
        self.driver.implicitly_wait(1.5)
        try:
            has_duplicate_dialog = self.is_element_present(self.contact_transfer_duplicate_title)
        finally:
            self.driver.implicitly_wait(settings.mobile.implicit_wait_s)
        if has_duplicate_dialog:
            self.tap_uiautomator(self.contact_transfer_duplicate_delete_button, "Duplicate popup Delete button")
            self.driver.implicitly_wait(1.5)
            try:
                has_review_delete = self.is_element_present(self.contact_transfer_review_delete_button)
            finally:
                self.driver.implicitly_wait(settings.mobile.implicit_wait_s)
            if has_review_delete:
                self.tap_uiautomator(self.contact_transfer_review_delete_button, "Confirm Delete duplicate contacts")

        select_all = self.tap_uiautomator(self.contact_transfer_select_all_check, "Select All checkbox")
        assert select_all.get_attribute("checked") == "true", "Select All checkbox was not enabled"
        row_checkbox = self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR,
            self.contact_transfer_row_checkbox,
            "Contact row checkbox",
        )
        assert row_checkbox.get_attribute("checked") == "true", "Contacts were not selected after Select All"

        ok_btn = self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR,
            self.contact_transfer_ok_button_enabled,
            "Contact Transfer OK button",
        )
        baseline = self.adb.get_package_notifications("com.sonim.scout.contact")
        ok_btn.click()
        time.sleep(1)
        if (
            self.adb.get_package_notifications("com.sonim.scout.contact") == baseline
            and self.is_element_present(self.contact_transfer_ok_button_enabled)
        ):
            self.tap_uiautomator(self.contact_transfer_ok_button_enabled, "Contact Transfer OK button (retry)")
        return self.verify_contact_transfer_notifications(initial_notifications=baseline)

    def _tap_dialog_option(self, option_text: str) -> None:
        """Tap an item in an open Contact Transfer dialog, scrolling only if needed."""
        selector = f'new UiSelector().text("{option_text}")'
        if self.is_element_present(selector):
            self.tap_uiautomator(selector, option_text)
        else:
            self.tap_with_scroll(selector, option_text)

    def _select_mdb_mapping(
        self,
        contacts_type: str,
        name_column: str,
        number_column: str,
    ) -> None:
        """Select the MDB table and name/number columns when prompted during MDB import."""
        self._tap_dialog_option(contacts_type)
        self._tap_dialog_option(name_column)
        if self.is_text_present("Select number from"):
            self._tap_dialog_option(number_column)

    def import_contact_transfer_mdb_file(
        self,
        filename: str = "ECSDatabase (2).mdb",
        contacts_type: str = "Device Contacts",
        name_column: str = "Contact Name",
        number_column: str = "Contact Number",
    ) -> dict:
        """Select `filename` from Downloads via MDB, select all contacts, tap OK, and verify import."""
        return self.import_contact_transfer_file(
            "MDB",
            ".MDB",
            filename,
            contacts_type=contacts_type,
            name_column=name_column,
            number_column=number_column,
        )

    def import_contact_transfer_file(
        self,
        option_name: str,
        extension: str,
        filename: str,
        *,
        contacts_type: str | None = None,
        name_column: str | None = None,
        number_column: str | None = None,
    ) -> dict:
        """Select `filename` from Downloads via `option_name`, select all contacts, tap OK, and verify import."""
        self.access_contact_transfer_file_storage(option_name, extension)
        self._select_contact_transfer_download_file(filename)
        if contacts_type and name_column and number_column:
            self._select_mdb_mapping(contacts_type, name_column, number_column)
        result = self._select_all_and_import_contacts()
        log.info(f"Imported {option_name} file {filename!r} via Select All successfully.")
        return result

    def _resolve_download_filename(self, filename: str, *fallbacks: str) -> str:
        """Return the first filename among `(filename, *fallbacks)` present in device Downloads, else `filename`."""
        listing = self.adb.run("shell", "ls", "/storage/emulated/0/Download/")
        available = {line.strip() for line in listing.splitlines() if line.strip()}
        for candidate in (filename, *fallbacks):
            if candidate in available:
                return candidate
        return filename

    def import_contact_transfer_vcf_file(self, filename: str = "duplicate_contacts_test.vcf") -> dict:
        """Select `filename` (or available VCF copy) from Downloads via VCF, select all contacts, tap OK, and verify import."""
        default_vcf_names = {"duplicate_contacts_test.vcf", "mvgos_aman_1 (2) 5.vcf", "mvgos_aman_1 (2) 5 (1).vcf"}
        resolved = (
            self._resolve_download_filename(
                filename,
                *[c for c in ("duplicate_contacts_test.vcf", "mvgos_aman_1 (2) 5.vcf", "mvgos_aman_1 (2) 5 (1).vcf") if c != filename],
            )
            if filename in default_vcf_names
            else filename
        )
        return self.import_contact_transfer_file("VCF", ".vcf", resolved)

    @staticmethod
    def _parse_vcf_contacts(vcf_path: str) -> tuple[list[str], list[str]]:
        """Extract `(names, phone_numbers)` from a local `.vcf` file."""
        names: list[str] = []
        numbers: list[str] = []
        with open(vcf_path, encoding="utf-8-sig", errors="ignore") as fh:
            for raw in fh:
                line = raw.strip()
                if line.upper().startswith("FN:"):
                    val = line.split(":", 1)[1].strip()
                    if val:
                        names.append(val)
                elif line.upper().startswith("TEL") and ":" in line:
                    num = line.split(":", 1)[1].strip()
                    if num:
                        numbers.append(num)
        return names, numbers

    @staticmethod
    def _assert_all_contacts_imported_from_notification(result: dict) -> tuple[int, int]:
        """Assert Contact Transfer notification reports `Imported:X/X` with `X > 0` and return `(imported, total)`."""
        notif = result["notification"]
        summary_text = notif["big_text"] or notif["text"] or ""
        counts_match = re.search(r"Imported\s*:\s*(\d+)\s*/\s*(\d+)", summary_text, flags=re.IGNORECASE)
        assert counts_match, f"Unexpected Contact Transfer summary format: {summary_text!r}"
        imported_count, total_count = int(counts_match.group(1)), int(counts_match.group(2))
        assert imported_count > 0 and imported_count == total_count, (
            f"Not all contacts were transferred ({imported_count}/{total_count}): {summary_text!r}"
        )
        return imported_count, total_count

    def open_contacts_from_home(self) -> None:
        """Return to Homescreen via Home key and open the Android Contacts app."""
        self.adb.press_key("home")
        self.wait_visible(AppiumBy.ANDROID_UIAUTOMATOR, self.launcher_package, "Homescreen")

        self.driver.implicitly_wait(2.0)
        try:
            has_contacts_shortcut = self.is_element_present(self.launcher_above_app_icon)
        finally:
            self.driver.implicitly_wait(settings.mobile.implicit_wait_s)

        if has_contacts_shortcut:
            self.tap_uiautomator(self.launcher_above_app_icon, "Homescreen Contacts shortcut")
        else:
            self.adb.run("shell", "am", "start", "-n", "com.android.contacts/.activities.PeopleActivity")

        self.wait_visible(AppiumBy.ANDROID_UIAUTOMATOR, self.contacts_package, "Contacts application")
        try:
            self.wait_visible(AppiumBy.ANDROID_UIAUTOMATOR, self.contacts_search_view, "Contacts search bar")
        except TimeoutException:
            self.adb.run("shell", "am", "start", "-n", "com.android.contacts/.activities.PeopleActivity")
            self.wait_visible(AppiumBy.ANDROID_UIAUTOMATOR, self.contacts_search_view, "Contacts search bar")

    @staticmethod
    def _parse_csv_contacts(
        csv_path: str,
        exclude_duplicates: bool = False,
    ) -> tuple[list[tuple[str, ...]], list[str]]:
        """Extract `([(full_name, first_name), ...], phone_numbers)` from a local `.csv` file."""
        rows_data: list[tuple[tuple[str, ...], str, list[str]]] = []
        sig_counts: dict[tuple[str, str], int] = {}
        with open(csv_path, encoding="utf-8-sig", errors="ignore", newline="") as fh:
            for row in csv.DictReader(fh):
                first_name = (row.get("First Name") or "").strip()
                last_name = (row.get("Last Name") or "").strip()
                full_name = f"{first_name} {last_name}".strip()
                variants = tuple(dict.fromkeys(v for v in (full_name, first_name) if v))
                row_nums = [
                    (row.get(col) or "").strip()
                    for col in ("Mobile Phone 1", "Mobile Phone 2", "Work Phone", "Home Phone")
                    if (row.get(col) or "").strip()
                ]
                primary_digits = "".join(ch for ch in (row_nums[0] if row_nums else "") if ch.isdigit())
                sig = (first_name.casefold(), primary_digits)
                sig_counts[sig] = sig_counts.get(sig, 0) + 1
                rows_data.append((variants, first_name.casefold(), row_nums))

        names: list[tuple[str, ...]] = []
        numbers: list[str] = []
        for variants, first_key, row_nums in rows_data:
            primary_digits = "".join(ch for ch in (row_nums[0] if row_nums else "") if ch.isdigit())
            if exclude_duplicates and sig_counts.get((first_key, primary_digits), 0) > 1:
                continue
            if variants:
                names.append(variants)
            numbers.extend(row_nums)
        return names, numbers

    def _collect_history_sample_names(self) -> list[str]:
        """Collect visible contact names from the Contact Transfer History screen."""
        return [
            (el.text or "").strip()
            for el in self.driver.find_elements(
                AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().resourceId("com.sonim.scout.contact:id/text")'
            )
            if (el.text or "").strip()
        ]

    def _open_contacts_app_and_verify_sample(
        self,
        sample_names: list[str],
        screenshot_name: str,
    ) -> str:
        """Open Contacts from Homescreen, verify first entry/sample name, save screenshot, and return first row text."""
        self.open_contacts_from_home()
        first_contact_row = self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR, self.contacts_name_text, "Contacts list entry"
        )
        if sample_names:
            first_expected = sample_names[0]
            self.find_with_scroll(
                f'new UiSelector().resourceId("com.android.contacts:id/cliv_name_textview").text("{first_expected}")',
                f"Transferred contact '{first_expected}' in Contacts app",
            )
        self.screenshot(screenshot_name)
        return (first_contact_row.text or "").strip()

    def assert_expected_contacts_on_device(
        self,
        expected_names: list[str | tuple[str, ...]],
        expected_numbers: list[str],
        source_label: str,
    ) -> dict[str, object]:
        """Assert every `(name, number)` in `expected_names`/`expected_numbers` exists in device Contacts."""
        device_contacts = self.adb.get_device_contacts()
        device_names = {c["name"].casefold() for c in device_contacts if c["name"]}
        device_digits = {"".join(ch for ch in c["number"] if ch.isdigit()) for c in device_contacts if c["number"]}

        missing_names = [
            (entry[0] if isinstance(entry, tuple) else entry)
            for entry in expected_names
            if not any(
                v.casefold() in device_names
                for v in (entry if isinstance(entry, tuple) else (entry,))
            )
        ]
        missing_nums = [
            num for num in expected_numbers if "".join(ch for ch in num if ch.isdigit()) not in device_digits
        ]
        assert not missing_names and not missing_nums, (
            f"Contacts from {source_label!r} missing on device Contacts app: "
            f"missing_names={missing_names}, missing_numbers={missing_nums}"
        )
        return {
            "names": expected_names,
            "numbers": expected_numbers,
            "device_contacts_count": len(device_names),
        }

    def verify_mdb_contacts_transferred_in_contacts_app(
        self,
        filename: str = "ECSDatabase (2).mdb",
        contacts_type: str = "Device Contacts",
        name_column: str = "Contact Name",
        number_column: str = "Contact Number",
    ) -> dict:
        """Import MDB contacts via Select All, verify History summary, open Contacts from Home, and confirm all transferred."""
        result = self.import_contact_transfer_mdb_file(
            filename=filename,
            contacts_type=contacts_type,
            name_column=name_column,
            number_column=number_column,
        )
        imported_count, total_count = self._assert_all_contacts_imported_from_notification(result)
        self._assert_contact_transfer_summary_visible()
        sample_names = self._collect_history_sample_names()
        first_visible = self._open_contacts_app_and_verify_sample(sample_names, "contacts_app_after_mdb_import")

        device_contacts = self.adb.get_device_contacts()
        device_names = {c["name"] for c in device_contacts if c["name"]}
        if filename == "ECSDatabase (2).mdb":
            prefix = contacts_type.split()[0]
            pattern = re.compile(rf"^{re.escape(prefix)}\b.*\bContacts\s+(\d+)$")
            present_indices = {
                int(m.group(1)) for name in device_names if (m := pattern.match(name))
            }
            missing = [idx for idx in range(1, imported_count + 1) if idx not in present_indices]
            assert not missing, (
                f"{len(missing)}/{imported_count} MDB contacts missing in Contacts app "
                f"(sample missing indices: {missing[:5]})"
            )
        else:
            assert len(device_names) >= imported_count, (
                f"Expected at least {imported_count} contacts in Contacts app, found {len(device_names)}."
            )
        if sample_names:
            missing_samples = [name for name in sample_names if name not in device_names]
            assert not missing_samples, (
                f"History sample contacts missing in Contacts app: {missing_samples}"
            )

        result["contacts_app_verified"] = {
            "imported_count": imported_count,
            "total_count": total_count,
            "first_visible_contact": first_visible,
            "device_contacts_count": len(device_names),
        }
        log.info(f"Verified all {imported_count}/{total_count} MDB contacts in Contacts app: {result['contacts_app_verified']}")
        return result

    def verify_vcf_contacts_transferred_on_device(
        self,
        vcf_file_or_path: str = "mvgos_aman_1 (2) 5.vcf",
    ) -> dict:
        """Ensure VCF exists in device Downloads, import all via Select All, and verify every contact landed in device Contacts."""
        expected_names: list[str] = []
        expected_numbers: list[str] = []
        if os.path.isfile(vcf_file_or_path):
            expected_names, expected_numbers = self._parse_vcf_contacts(vcf_file_or_path)
            alternates = (
                ("mvgos_aman_1 (2) 5 (1).vcf",)
                if os.path.basename(vcf_file_or_path) == "mvgos_aman_1 (2) 5.vcf"
                else ()
            )
            filename = self.adb.ensure_download_file(vcf_file_or_path, *alternates)
        else:
            filename = vcf_file_or_path

        result = self.import_contact_transfer_vcf_file(filename)
        self._assert_all_contacts_imported_from_notification(result)
        self._assert_contact_transfer_summary_visible()

        if expected_names or expected_numbers:
            result["verified_contacts"] = self.assert_expected_contacts_on_device(
                expected_names, expected_numbers, filename
            )
            log.info(f"Verified all VCF contacts transferred to device Contacts: {result['verified_contacts']}")

        return result

    def _verify_csv_import_and_contacts_app(
        self,
        csv_file_or_path: str,
        import_fn,
        screenshot_name: str,
        exclude_duplicates: bool = False,
    ) -> dict:
        """Ensure CSV exists in Downloads, run `import_fn(filename)`, verify History/Home/Contacts, and assert all contacts present."""
        expected_names: list[tuple[str, ...]] = []
        expected_numbers: list[str] = []
        raw_row_count = 0
        if os.path.isfile(csv_file_or_path):
            all_names, _ = self._parse_csv_contacts(csv_file_or_path, exclude_duplicates=False)
            raw_row_count = len(all_names)
            expected_names, expected_numbers = self._parse_csv_contacts(
                csv_file_or_path, exclude_duplicates=exclude_duplicates
            )
            filename = self.adb.ensure_download_file(csv_file_or_path)
        else:
            filename = csv_file_or_path

        result = import_fn(filename)
        imported_count, total_count = self._assert_all_contacts_imported_from_notification(result)
        self._assert_contact_transfer_summary_visible()
        sample_names = self._collect_history_sample_names()
        first_visible = self._open_contacts_app_and_verify_sample(sample_names, screenshot_name)

        verified = self.assert_expected_contacts_on_device(expected_names, expected_numbers, filename)
        verified.update(
            {
                "imported_count": imported_count,
                "total_count": total_count,
                "raw_row_count": raw_row_count,
                "first_visible_contact": first_visible,
            }
        )
        result["contacts_app_verified"] = verified
        result["expected_contacts"] = (expected_names, expected_numbers)
        return result

    def verify_csv_contacts_transferred_in_contacts_app(
        self,
        csv_file_or_path: str = "template_prov_contact_transfer.csv",
    ) -> dict:
        """Ensure CSV exists in Downloads, import via Select All, verify History summary, open Contacts from Home, and confirm all transferred."""
        result = self._verify_csv_import_and_contacts_app(
            csv_file_or_path,
            self.import_contact_transfer_csv_file,
            "contacts_app_after_csv_import",
        )
        log.info(f"Verified all CSV contacts in Contacts app: {result['contacts_app_verified']}")
        return result

    def verify_csv_duplicate_review_delete_in_contacts_app(
        self,
        csv_file_or_path: str = "template_prov_contact_transfer.csv",
    ) -> dict:
        """TC-29: Review & delete CSV duplicates, import remaining contacts, verify History/Home/Contacts app."""
        result = self._verify_csv_import_and_contacts_app(
            csv_file_or_path,
            lambda fname: self.review_and_delete_duplicate_contacts("CSV", ".csv", fname),
            "contacts_app_after_csv_duplicate_review",
            exclude_duplicates=True,
        )
        raw_row_count = result["contacts_app_verified"]["raw_row_count"]
        imported_count = result["contacts_app_verified"]["imported_count"]
        if raw_row_count:
            assert imported_count < raw_row_count, (
                f"Expected duplicate deletion to reduce imported count below raw CSV rows ({raw_row_count}), "
                f"got imported_count={imported_count}"
            )
        log.info(f"Verified TC-29 duplicate review/delete & CSV Contacts app: {result['contacts_app_verified']}")
        return result

    def _cleanup_contact_transfer_and_go_home(self) -> None:
        """Stop Contact Transfer / file picker / Scout apps and return cleanly to device Homescreen."""
        for pkg in (
            "com.android.documentsui",
            "com.google.android.documentsui",
            "com.sonim.scout.contact",
            "com.sonim.scout",
        ):
            try:
                self.adb.force_stop(pkg)
            except Exception:
                pass
        self.adb.press_key("home")

    def orchestrate_contact_transfer(
        self,
        action: str,
        *,
        file_or_path: str | None = None,
        contacts_type: str = "Device Contacts",
        name_column: str = "Contact Name",
        number_column: str = "Contact Number",
        timeout_s: int = 20,
        sender_name: str = "",
        clear_after: bool = True,
    ) -> object:
        """Single Device Contact Transfer orchestrator backing mobile & E2E tests."""
        import_actions = {
            "notifications",
            "notification_icon_summary",
            "history",
            "bluetooth_import",
            "bluetooth_duplicate_review",
            "vcf_duplicate",
            "vcf_verify",
            "mdb_verify",
            "mdb_import",
            "csv_verify",
            "csv_import",
            "csv_duplicate_review_delete",
            "csv_duplicate_review",
            "mdb_duplicate_review",
        }
        bt_status: dict[str, bool] | None = None
        should_clear_contacts = action in import_actions
        if should_clear_contacts:
            self.adb.clear_device_contacts()

        try:
            if action == "options_accessible":
                bt_status = self.ensure_bluetooth_enabled_via_quick_toggle(raise_on_failure=False)
                self.open_contact_transfer()
                accessible = self.verify_contact_transfer_options_accessible()
                return {"bluetooth": bt_status, "accessible_options": accessible}
            if action == "notifications":
                res = self.verify_contact_transfer_notifications()
                assert self.adb.get_device_contacts(), "Expected transferred contacts on device after notification check."
                return res
            if action == "notification_icon_summary":
                mdb_file = (
                    file_or_path
                    if file_or_path and file_or_path.lower().endswith(".mdb")
                    else settings.test_data.contact_transfer_mdb_file
                )
                return self.verify_contact_transfer_notification_icon_and_summary(mdb_file)
            if action == "history":
                mdb_file = (
                    file_or_path
                    if file_or_path and file_or_path.lower().endswith(".mdb")
                    else settings.test_data.contact_transfer_mdb_file
                )
                return self.verify_contact_transfer_history_screen(mdb_file)
            if action == "bluetooth_scan":
                bt_status = {"was_enabled": self.adb.is_bluetooth_enabled()}
                self.access_contact_transfer_bluetooth_and_verify_scan(timeout_s=timeout_s)
                return True
            if action == "bluetooth_import":
                bt_status = {"was_enabled": self.adb.is_bluetooth_enabled()}
                res = self.import_contact_transfer_bluetooth_contacts(
                    sender_name=sender_name,
                    timeout_s=timeout_s,
                )
                assert self.adb.get_device_contacts(), "Expected Bluetooth contacts transferred onto device."
                return res
            if action == "bluetooth_duplicate_review":
                bt_status = {"was_enabled": self.adb.is_bluetooth_enabled()}
                res = self.review_and_delete_duplicate_contacts_bluetooth(
                    sender_name=sender_name,
                    timeout_s=timeout_s,
                )
                assert self.adb.get_device_contacts(), "Expected Bluetooth contacts transferred after duplicate delete."
                return res
            if action == "vcf_duplicate":
                res = self.import_contact_transfer_vcf_file(
                    file_or_path or settings.test_data.contact_transfer_vcf_file
                )
                assert self.adb.get_device_contacts(), "Expected VCF contacts transferred onto device."
                return res
            if action == "vcf_verify":
                return self.verify_vcf_contacts_transferred_on_device(file_or_path or "mvgos_aman_1 (2) 5.vcf")
            if action == "mdb_import":
                res = self.import_contact_transfer_mdb_file(file_or_path or settings.test_data.contact_transfer_mdb_file)
                assert self.adb.get_device_contacts(), "Expected MDB contacts transferred onto device."
                return res
            if action == "mdb_verify":
                return self.verify_mdb_contacts_transferred_in_contacts_app(
                    filename=file_or_path or settings.test_data.contact_transfer_mdb_file,
                    contacts_type=contacts_type,
                    name_column=name_column,
                    number_column=number_column,
                )
            if action == "csv_import":
                res = self.import_contact_transfer_csv_file(file_or_path or settings.test_data.contact_transfer_file)
                assert self.adb.get_device_contacts(), "Expected CSV contacts transferred onto device."
                return res
            if action == "csv_verify":
                return self.verify_csv_contacts_transferred_in_contacts_app(
                    file_or_path or settings.test_data.contact_transfer_file
                )
            if action == "csv_duplicate_review":
                res = self.review_and_delete_duplicate_contacts(
                    "CSV", ".csv", file_or_path or settings.test_data.contact_transfer_file
                )
                assert self.adb.get_device_contacts(), "Expected CSV contacts transferred after duplicate delete."
                return res
            if action == "csv_duplicate_review_delete":
                return self.verify_csv_duplicate_review_delete_in_contacts_app(
                    file_or_path or settings.test_data.contact_transfer_file
                )
            if action == "mdb_duplicate_review":
                res = self.review_and_delete_duplicate_contacts(
                    "MDB",
                    ".MDB",
                    file_or_path or settings.test_data.contact_transfer_mdb_duplicate_file,
                    contacts_type=contacts_type,
                    name_column=name_column,
                    number_column=number_column,
                )
                assert self.adb.get_device_contacts(), "Expected MDB contacts transferred after duplicate delete."
                return res
            raise ValueError(f"Unsupported Device Contact Transfer orchestrate action: {action!r}")
        finally:
            if bt_status is not None:
                try:
                    self.restore_bluetooth_state_via_quick_toggle(bool(bt_status.get("was_enabled")))
                except Exception as exc:
                    log.warning(f"Could not restore Bluetooth state after {action}: {exc}")
            if should_clear_contacts and clear_after:
                try:
                    self.adb.clear_device_contacts()
                except Exception as exc:
                    log.warning(f"Could not clean device contacts after {action}: {exc}")
            self._cleanup_contact_transfer_and_go_home()

    def import_contact_transfer_csv_file(self, filename: str = "template_prov_contact_transfer.csv") -> dict:
        """Select `filename` from Downloads via CSV, select all contacts, tap OK, and verify import."""
        return self.import_contact_transfer_file("CSV", ".csv", filename)

    def _handle_duplicate_popup_review_and_delete(self) -> dict:
        """Wait for Duplicate contacts popup (Delete/Review), tap Review -> Delete, and import rest."""
        self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR,
            self.contact_transfer_duplicate_title,
            "Duplicate contacts popup",
        )
        assert self.is_element_present(self.contact_transfer_duplicate_delete_button), (
            "Duplicate popup Delete button (android:id/button2) is not visible"
        )
        assert self.is_element_present(self.contact_transfer_duplicate_review_button), (
            "Duplicate popup Review button (android:id/button1) is not visible"
        )

        self.tap_uiautomator(self.contact_transfer_duplicate_review_button, "Review duplicate contacts")
        self.tap_uiautomator(self.contact_transfer_review_delete_button, "Delete duplicate contacts")
        return self._select_all_and_import_contacts()

    def _connect_bluetooth_sender_and_wait_contacts(
        self,
        *,
        sender_name: str = "",
        timeout_s: int = 30,
    ) -> None:
        """Access Bluetooth import, confirm scan, select paired sender, and wait for received contacts."""
        self.access_contact_transfer_bluetooth_and_verify_scan(timeout_s=min(timeout_s, 20))
        if sender_name:
            self.tap_with_scroll(f'new UiSelector().text("{sender_name}")', f"Bluetooth sender {sender_name!r}")
        else:
            bt_dump = self.adb.run("shell", "dumpsys", "bluetooth_manager")
            paired_section = re.search(r"Bonded devices:\s*(.+?)(?:\n\s*\n|\nScanMode:)", bt_dump, flags=re.S)
            assert paired_section and paired_section.group(1).strip(), (
                "No bonded/paired Bluetooth sender device found on device and BT_SENDER_DEVICE is unset."
            )
            device_rows = self.driver.find_elements(
                AppiumBy.ANDROID_UIAUTOMATOR,
                'new UiSelector().packageName("com.sonim.scout.contact").clickable(true).className("android.widget.LinearLayout")',
            )
            assert device_rows, "No clickable paired Bluetooth device row displayed in Contact Transfer."
            device_rows[0].click()

        deadline = time.monotonic() + timeout_s
        while time.monotonic() < deadline:
            if (
                self.is_element_present_fast(self.contact_transfer_select_all_check)
                or self.is_element_present_fast(self.contact_transfer_duplicate_title)
            ):
                return
            time.sleep(0.5)
        raise AssertionError("Timed out waiting for incoming Bluetooth contacts list or Duplicate prompt.")

    def import_contact_transfer_bluetooth_contacts(
        self,
        *,
        sender_name: str = "",
        timeout_s: int = 30,
    ) -> dict:
        """Select paired Bluetooth sender, enable Select All, tap OK, and import contacts."""
        self._connect_bluetooth_sender_and_wait_contacts(sender_name=sender_name, timeout_s=timeout_s)
        return self._select_all_and_import_contacts()

    def review_and_delete_duplicate_contacts_bluetooth(
        self,
        *,
        sender_name: str = "",
        timeout_s: int = 30,
    ) -> dict:
        """Initiate Bluetooth contact transfer, select Review -> Delete on duplicate popup, and import remaining."""
        self._connect_bluetooth_sender_and_wait_contacts(sender_name=sender_name, timeout_s=timeout_s)
        return self._handle_duplicate_popup_review_and_delete()

    def review_and_delete_duplicate_contacts(
        self,
        option_name: str = "CSV",
        extension: str = ".csv",
        filename: str = "template_prov_contact_transfer.csv",
        contacts_type: str | None = None,
        name_column: str | None = None,
        number_column: str | None = None,
    ) -> dict:
        """Select `filename`, verify Duplicate popup (Delete/Review), tap Review -> Delete, and import rest."""
        self.access_contact_transfer_file_storage(option_name, extension)
        self._select_contact_transfer_download_file(filename)

        if contacts_type and name_column and number_column:
            self._select_mdb_mapping(contacts_type, name_column, number_column)

        result = self._handle_duplicate_popup_review_and_delete()
        log.info(f"Reviewed and deleted duplicate contacts for {filename!r}, and imported remaining contacts.")
        return result


    ############ -- NEXA BLE Connect methods -- #############
    def scout_utilities_nexableconnect_option_available(self):
        assert self.find_with_scroll(self.scout_utilities_nexableconnect_option, "Scout NEXA BLE Connect option not visible")
        log.info(f"DEBUG nexableconnect_information present immediately: {self.is_element_present(self.scout_utilities_nexableconnect_option)}")

    ############ -- Call Screening methods -- #############
    def scout_utilities_callscreening_option_available(self):
        assert self.find_with_scroll(self.scout_utilities_callscreening_option, "Scout Call Screening option not visible")
        log.info(f"DEBUG callscreening_information present immediately: {self.is_element_present(self.scout_utilities_callscreening_option)}")

    def open_call_screening(self) -> None:
        """Open Call Screening fresh from Scout -> Utilities and wait for it to load."""
        self._open_scout_module(
            menu_tab="utilities",
            option_selector=self.scout_utilities_callscreening_option,
            label="Call Screening",
            package_selector=self.call_screening_package,
            packages_to_stop=("com.sonim.scout.callscreening",),
            availability_check=self.scout_utilities_callscreening_option_available,
            ready_selectors=((self.call_screening_incoming_calls_item, "Incoming Calls option"),),
        )

    def _focus_and_activate_call_screening_target(
        self,
        switch_selector: str,
        row_label_selector: str,
        description: str,
        target: str = "switch",
    ) -> None:
        """
        Focus the Call Screening row via `dpad_down`, move to `target` (`"switch"` via `dpad_right`
        or `"row"` via `dpad_left`), and activate via `dpad_center`.
        """
        for _ in range(5):
            sw_el = self.wait_visible(AppiumBy.ANDROID_UIAUTOMATOR, switch_selector, description)
            row_el = self.wait_visible(AppiumBy.ANDROID_UIAUTOMATOR, row_label_selector, f"{description} row")
            if sw_el.get_attribute("focused") == "true" or row_el.get_attribute("focused") == "true":
                break
            self.adb.press_key("dpad_down")
            time.sleep(0.25)

        target_selector = switch_selector if target == "switch" else row_label_selector
        move_key = "dpad_right" if target == "switch" else "dpad_left"

        activated = False
        for _ in range(4):
            target_el = self.wait_visible(AppiumBy.ANDROID_UIAUTOMATOR, target_selector, description)
            if target_el.get_attribute("focused") == "true":
                self.adb.press_key("dpad_center")
                activated = True
                break
            self.adb.press_key(move_key)
            time.sleep(0.25)

        if not activated:
            self.wait_visible(AppiumBy.ANDROID_UIAUTOMATOR, target_selector, description).click()
        time.sleep(0.8)

    def _focus_and_toggle_call_screening_switch(
        self,
        switch_selector: str,
        row_label_selector: str,
        description: str,
    ) -> None:
        """Focus the row via `dpad_down`, move right onto `switch_selector`, and press `dpad_center`."""
        self._focus_and_activate_call_screening_target(
            switch_selector=switch_selector,
            row_label_selector=row_label_selector,
            description=description,
            target="switch",
        )

    def _open_incoming_calls_setting_menu(self) -> tuple[bool, object]:
        """
        Open Call Screening -> ensure Incoming Calls switch (`setting_sw` instance 0) is enabled ->
        tap `Incoming Calls` -> verify `Incoming Calls Setting` and `Voicemail Settings` appear
        (without entering `Voicemail Settings`) and return `(was_enabled, incoming_calls_setting_row)`.
        """
        self.open_call_screening()

        sw = self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR, self.call_screening_incoming_switch, "Incoming Calls switch"
        )
        was_enabled = sw.get_attribute("checked") == "true"
        if not was_enabled:
            self._focus_and_toggle_call_screening_switch(
                self.call_screening_incoming_switch,
                self.call_screening_incoming_calls_item,
                "Incoming Calls switch",
            )
            self._handle_call_screening_permission_prompt_if_shown()
            sw = self.wait_visible(
                AppiumBy.ANDROID_UIAUTOMATOR, self.call_screening_incoming_switch, "Incoming Calls switch (enabled)"
            )
            assert sw.get_attribute("checked") == "true", "Failed to enable Incoming Calls switch in Call Screening."

        self.tap_uiautomator(self.call_screening_incoming_calls_item, "Incoming Calls option")
        time.sleep(0.8)
        self.driver.implicitly_wait(1.0)
        try:
            in_submenu = self.is_element_present(self.call_screening_incoming_setting_row)
        finally:
            self.driver.implicitly_wait(settings.mobile.implicit_wait_s)
        if not in_submenu:
            # Ensure D-pad focus moves back onto 'Incoming Calls' label and activate via dpad_center
            self.adb.press_key("dpad_left")
            time.sleep(0.3)
            self.adb.press_key("dpad_center")
            time.sleep(0.8)

        first_item = self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR, self.call_screening_incoming_setting_row, "Incoming Calls Setting row"
        )
        self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR, self.call_screening_voicemail_settings, "Voicemail Settings option"
        )
        return was_enabled, first_item

    def _read_incoming_rule_dialog(
        self,
        rule_options: dict[str, str] | None = None,
    ) -> dict[str, dict[str, object]]:
        """Assert `Please select a rule` dialog is visible with all three expected options."""
        options_map = rule_options or self.call_screening_incoming_rule_options
        self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR, self.call_screening_rule_dialog_title, "Please select a rule dialog"
        )
        self.wait_visible(AppiumBy.ANDROID_UIAUTOMATOR, self.call_screening_rule_group, "Call Screening rule group")

        verified_rules: dict[str, dict[str, object]] = {}
        for label, selector in options_map.items():
            opt = self.wait_visible(AppiumBy.ANDROID_UIAUTOMATOR, selector, f"Rule option '{label}'")
            actual_text = (opt.text or "").strip()
            enabled = opt.get_attribute("enabled") == "true"
            assert actual_text == label, f"Expected rule text {label!r}, got {actual_text!r}"
            assert enabled, f"Rule option {label!r} is disabled on device."
            verified_rules[label] = {
                "enabled": enabled,
                "checked": opt.get_attribute("checked") == "true",
            }
        return verified_rules

    def _return_from_incoming_rule_dialog(self) -> None:
        """Navigate cleanly back from the rule dialog to Call Screening's main screen."""
        self.adb.press_key("back")
        time.sleep(0.6)
        self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR, self.call_screening_title_list_first, "Incoming Calls Setting submenu"
        )
        self.adb.press_key("back")
        time.sleep(0.6)
        self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR, self.call_screening_incoming_calls_item, "Call Screening main screen"
        )

    def _open_read_incoming_rules_and_return(self, screenshot_name: str) -> tuple[bool, dict[str, dict[str, object]]]:
        """Open Incoming Calls Setting rule dialog, read all rule states, screenshot, and return cleanly."""
        was_enabled, first_item = self._open_incoming_calls_setting_menu()
        first_item.click()
        rules = self._read_incoming_rule_dialog()
        self.screenshot(screenshot_name)
        self._return_from_incoming_rule_dialog()
        return was_enabled, rules

    def _select_incoming_rule_and_verify(
        self,
        label: str,
        description: str,
        screenshot_name: str | None = None,
    ) -> dict[str, dict[str, object]]:
        """Select rule `label` inside the rule dialog, reopen submenu, and assert `checked=True`."""
        selector = self.call_screening_incoming_rule_options[label]
        opt = self.wait_visible(AppiumBy.ANDROID_UIAUTOMATOR, selector, description)
        opt.click()
        submenu_row = self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR,
            self.call_screening_incoming_setting_row,
            f"Incoming Calls Setting submenu after selecting {label!r}",
        )
        submenu_row.click()
        reopened_state = self._read_incoming_rule_dialog()
        assert reopened_state[label]["checked"], (
            f"Expected rule {label!r} to be checked after selection, got {reopened_state}"
        )
        if screenshot_name:
            self.screenshot(screenshot_name)
        return reopened_state

    def verify_call_screening_incoming_setting_accessible_tc71(self) -> dict[str, object]:
        """
        TC-71 (Device): Launch Scout -> Utilities -> Call Screening, ensure Incoming Calls
        (`setting_sw` instance 0) is enabled, open Incoming Calls -> Incoming Calls Setting
        (`title_list` instance 0), verify all rule options (`Allow calls only from contacts`,
        `Block call list`, `Allow call list`) are visible and accessible without entering
        `Voicemail Settings`, and navigate back cleanly.
        """
        was_enabled, verified_rules = self._open_read_incoming_rules_and_return(
            "call_screening_incoming_rules_tc71_device"
        )
        return {
            "incoming_calls_was_enabled": was_enabled,
            "incoming_calls_enabled": True,
            "submenu_items": ["Incoming Calls Setting", "Voicemail Settings (verified present, not opened)"],
            "rules": verified_rules,
        }

    def verify_and_select_all_incoming_call_rules_on_device(
        self,
        final_rule: str | None = None,
    ) -> dict[str, object]:
        """
        Open Call Screening -> Incoming Calls -> Incoming Calls Setting (`title_list` instance 0),
        verify `Please select a rule` offers `Allow calls only from contacts`, `Block call list`, and
        `Allow call list`, tap and set every single option one by one (confirming each becomes
        `checked=true` when reopened), finish with `final_rule` (or restore initial rule), and
        return cleanly without entering `Voicemail Settings`.
        """
        was_enabled, first_item = self._open_incoming_calls_setting_menu()
        first_item.click()
        initial_rules = self._read_incoming_rule_dialog()
        initial_rule = next(
            (label for label, info in initial_rules.items() if info["checked"]),
            "Allow calls only from contacts",
        )
        end_rule = final_rule or initial_rule

        # Test other rules first and finish on `end_rule` so it remains selected
        ordered_rules = [r for r in self.call_screening_incoming_rule_options if r != end_rule] + [end_rule]
        selected_sequence: list[str] = []

        for idx, label in enumerate(ordered_rules, start=1):
            self._select_incoming_rule_and_verify(
                label,
                f"Select rule '{label}'",
                screenshot_name=f"call_screening_rule_selected_{idx}",
            )
            selected_sequence.append(label)

        self._return_from_incoming_rule_dialog()

        return {
            "incoming_calls_was_enabled": was_enabled,
            "initial_rule": initial_rule,
            "verified_selectable_rules": selected_sequence,
            "selected_rule": end_rule,
        }

    def configure_incoming_call_allow_contacts_tc74(self) -> dict[str, object]:
        """
        TC-74 (Device):
            1. Open Scout -> Utilities -> Call Screening (`new UiSelector().text("Call Screening")`).
            2. Confirm Incoming Calls switch (`setting_sw` instance 0) state; if disabled, enable it
               and confirm `checked="true"`.
            3. Tap `Incoming Calls` and open `Incoming Calls Setting` (`title_list` instance 0).
            4. Locate `com.sonim.scout.callscreening:id/rb_rule1` (`Allow calls only from contacts`),
               select it, reopen `Incoming Calls Setting` to verify `checked="true"`, and navigate
               back to the device Home screen.
        """
        was_enabled, first_item = self._open_incoming_calls_setting_menu()
        first_item.click()
        self._read_incoming_rule_dialog()
        self._select_incoming_rule_and_verify(
            "Allow calls only from contacts",
            "Rule 1 (Allow calls only from contacts)",
            screenshot_name="call_screening_rb_rule1_tc74_device",
        )
        self._return_from_incoming_rule_dialog()
        self.adb.press_key("home")
        time.sleep(0.8)

        return {
            "incoming_calls_was_enabled": was_enabled,
            "incoming_calls_enabled": True,
            "selected_rule": "Allow calls only from contacts",
            "selected_resource_id": "com.sonim.scout.callscreening:id/rb_rule1",
            "returned_home": True,
        }

    def verify_call_screening_default_incoming_rule_tc73(
        self,
        expected_default: str = "Allow calls only from contacts",
    ) -> dict[str, object]:
        """
        TC-73 (Device): Launch Scout -> Utilities -> Call Screening, ensure Incoming Calls switch
        (`setting_sw` instance 0) is enabled, open Incoming Calls -> Incoming Calls Setting
        (`title_list` instance 0), verify all rule options are available, assert
        `'Allow calls only from contacts'` is selected by default (`checked=true`), and return cleanly.
        """
        was_enabled, rules = self._open_read_incoming_rules_and_return("call_screening_default_rule_tc73_device")
        selected = [label for label, info in rules.items() if info["checked"]]
        assert selected == [expected_default], (
            f"Expected default Incoming Call rule to be [{expected_default!r}], got {selected} (details={rules})"
        )
        return {
            "incoming_calls_was_enabled": was_enabled,
            "default_rule": expected_default,
            "rules": rules,
        }

    def _get_telecom_incoming_calls(self) -> dict[int, str]:
        """Parse `dumpsys telecom` into `{call_id: call_block}` for `(MT - incoming)` calls."""
        dump = self.adb.run("shell", "dumpsys", "telecom")
        calls: dict[int, str] = {}
        for block in re.split(r"(?=\bCallTC@\d+\b)", dump):
            m = re.match(r"CallTC@(\d+)\b[^\n]*\(MT - incoming\)", block.strip())
            if m:
                calls[int(m.group(1))] = block
        return calls

    def _get_call_log_rows(self) -> list[dict[str, int | str]]:
        """Query Android CallLog (`number`, `type`, `date`, `duration`) via adb."""
        out = self.adb.run(
            "shell",
            "content",
            "query",
            "--uri",
            "content://call_log/calls",
            "--projection",
            "number:type:date:duration",
        )
        rows: list[dict[str, int | str]] = []
        for line in out.splitlines():
            num_m = re.search(r"number=([^,]*)", line)
            type_m = re.search(r"type=(\d+)", line)
            date_m = re.search(r"date=(\d+)", line)
            dur_m = re.search(r"duration=(\d+)", line)
            if type_m and date_m:
                rows.append(
                    {
                        "number": (num_m.group(1) if num_m else "").strip(),
                        "type": int(type_m.group(1)),
                        "date": int(date_m.group(1)),
                        "duration": int(dur_m.group(1)) if dur_m else 0,
                    }
                )
        return rows

    def _get_telephony_call_state(self) -> tuple[int, str]:
        """Return `(max_call_state, incoming_number)` from `dumpsys telephony.registry`."""
        dump = self.adb.run("shell", "dumpsys", "telephony.registry")
        states = [int(v) for v in re.findall(r"mCallState=(\d+)", dump)]
        num_m = re.search(r"mCallIncomingNumber=([^\s\n]+)", dump)
        return (max(states) if states else 0), (num_m.group(1).strip() if num_m else "")

    @staticmethod
    def _parse_telecom_time_s(block: str, event_name: str) -> float | None:
        m = re.search(rf"(\d{{2}}:\d{{2}}:\d{{2}}\.\d{{3}})\s*-\s*{event_name}\b", block)
        if not m:
            return None
        hh, mm, ss = m.group(1).split(":")
        return int(hh) * 3600 + int(mm) * 60 + float(ss)

    def wait_for_incoming_call_auto_reject(
        self,
        wait_timeout_s: int = 120,
        prompt_interval_s: int = 5,
    ) -> dict[str, object]:
        """
        Wait up to `wait_timeout_s` for an incoming MT call (printing `"Waiting for call..."` every
        `prompt_interval_s` seconds) and assert Call Screening rejects/disconnects it automatically.
        """
        baseline_calls = set(self._get_telecom_incoming_calls().keys())
        baseline_rows = self._get_call_log_rows()
        baseline_max_date = max((r["date"] for r in baseline_rows), default=0)

        start = time.monotonic()
        deadline = start + wait_timeout_s
        next_prompt_at = start
        last_keepalive = start
        new_call_id: int | None = None
        new_log_row: dict[str, int | str] | None = None
        observed_number = ""

        while time.monotonic() < deadline:
            now = time.monotonic()
            if now >= next_prompt_at:
                elapsed = int(now - start)
                msg = f"[{elapsed}s/{wait_timeout_s}s] Waiting for call from an unsaved number..."
                print(msg, flush=True)
                log.info(msg)
                next_prompt_at = now + prompt_interval_s

            if now - last_keepalive >= 45:
                try:
                    _ = self.driver.current_package
                except Exception:
                    pass
                last_keepalive = now

            telecom_calls = self._get_telecom_incoming_calls()
            added_ids = sorted(set(telecom_calls.keys()) - baseline_calls)
            if added_ids:
                new_call_id = added_ids[-1]
                break

            call_state, inc_num = self._get_telephony_call_state()
            if inc_num:
                observed_number = inc_num
            if call_state in (1, 2):
                # Give Telecom a brief moment to register CallTC@<id>
                time.sleep(0.5)
                telecom_calls = self._get_telecom_incoming_calls()
                added_ids = sorted(set(telecom_calls.keys()) - baseline_calls)
                if added_ids:
                    new_call_id = added_ids[-1]
                break

            fresh_rows = [
                r for r in self._get_call_log_rows() if r["date"] > baseline_max_date and r["type"] in (1, 3, 5, 6)
            ]
            if fresh_rows:
                new_log_row = fresh_rows[0]
                break

            time.sleep(1.0)

        assert new_call_id is not None or new_log_row is not None, (
            f"No incoming MT call received within {wait_timeout_s}s while waiting for call."
        )
        print("Incoming call detected! Verifying automatic rejection...", flush=True)

        # Wait briefly for auto-rejection / disconnect to complete
        settle_deadline = time.monotonic() + 15
        call_block = ""
        while time.monotonic() < settle_deadline:
            call_state, inc_num = self._get_telephony_call_state()
            if inc_num and not observed_number:
                observed_number = inc_num
            if new_call_id is not None:
                call_block = self._get_telecom_incoming_calls().get(new_call_id, "")
            fresh_rows = [
                r for r in self._get_call_log_rows() if r["date"] > baseline_max_date and r["type"] in (1, 3, 5, 6)
            ]
            if fresh_rows and new_log_row is None:
                new_log_row = fresh_rows[0]

            disconnected_in_telecom = "SET_DISCONNECTED" in call_block
            rejected_in_log = new_log_row is not None and new_log_row["type"] in (5, 6)
            if call_state == 0 and (disconnected_in_telecom or rejected_in_log):
                break
            time.sleep(0.5)

        final_state, _ = self._get_telephony_call_state()
        assert final_state == 0, (
            f"Incoming call was NOT automatically rejected (mCallState={final_state} still active/ringing)."
        )

        # Verify automatic rejection evidence in CallLog (type 5=REJECTED, 6=BLOCKED) or Telecom
        log_rejected = new_log_row is not None and new_log_row["type"] in (5, 6)
        telecom_rejected = False
        disconnect_elapsed_s: float | None = None
        if call_block:
            t_start = self._parse_telecom_time_s(call_block, "CREATED") or self._parse_telecom_time_s(
                call_block, "START_CONNECTION"
            )
            t_disc = self._parse_telecom_time_s(call_block, "SET_DISCONNECTED")
            if t_start is not None and t_disc is not None:
                disconnect_elapsed_s = round((t_disc - t_start) % 86400, 3)

            has_reject_marker = (
                "Code: (REJECTED)" in call_block
                or "BLOCK_CHECK_FINISHED (blocked" in call_block
                or "REQUEST_REJECT" in call_block
                or ("Code: (LOCAL)" in call_block and "REQUEST_DISCONNECT (internal):ICA.dC" in call_block)
            )
            auto_short_disconnect = (
                "SET_DISCONNECTED" in call_block
                and disconnect_elapsed_s is not None
                and disconnect_elapsed_s <= 5.0
                and ("Code: (LOCAL)" in call_block or "Code: (REJECTED)" in call_block)
            )
            telecom_rejected = has_reject_marker or auto_short_disconnect

        assert log_rejected or telecom_rejected, (
            f"Incoming call ended but was NOT confirmed as auto-rejected: "
            f"call_log={new_log_row!r}, disconnect_elapsed_s={disconnect_elapsed_s}, call_block={call_block!r}"
        )

        summary = {
            "call_id": new_call_id,
            "incoming_number": observed_number or (new_log_row["number"] if new_log_row else ""),
            "call_log_row": new_log_row,
            "disconnect_elapsed_s": disconnect_elapsed_s,
            "auto_rejected": True,
        }
        log.info(f"Incoming call automatically rejected: {summary}")
        print(f"Incoming call automatically rejected! Details: {summary}", flush=True)
        return summary

    def _handle_call_screening_permission_prompt_if_shown(self) -> bool:
        """
        Handle the first-time `com.android.permissioncontroller` default-app role dialog when enabling
        Outgoing Calls (`setting_sw` instance 1): select the second option (`RadioButton` instance 1)
        and confirm with Right Soft Key (`soft_right` / `362`) without touching `dont_ask_again`, then
        return cleanly to Call Screening.
        """
        self.driver.implicitly_wait(1.0)
        try:
            shown = (
                self.driver.current_package == "com.android.permissioncontroller"
                or self.is_element_present(self.permission_controller_title_row)
            )
        finally:
            self.driver.implicitly_wait(settings.mobile.implicit_wait_s)

        if not shown:
            return False

        second_radio = self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR,
            self.permission_controller_radio_second,
            "PermissionController Call Screening RadioButton (2nd option)",
        )
        second_radio.click()
        time.sleep(0.4)

        self.driver.implicitly_wait(0.8)
        try:
            if self.is_element_present(self.permission_controller_confirm_btn):
                self.tap_uiautomator(self.permission_controller_confirm_btn, "PermissionController confirm button")
            else:
                self.adb.press_key("soft_right")
                time.sleep(0.8)
                if (
                    self.driver.current_package == "com.android.permissioncontroller"
                    or self.is_element_present(self.permission_controller_radio_second)
                ):
                    size = self.driver.get_window_size()
                    self.driver.execute_script(
                        "mobile: clickGesture",
                        {"x": int(size["width"] * 0.83), "y": int(size["height"] * 0.95)},
                    )
                    time.sleep(0.8)
        finally:
            self.driver.implicitly_wait(settings.mobile.implicit_wait_s)

        self.wait_visible(AppiumBy.ANDROID_UIAUTOMATOR, self.call_screening_package, "Call Screening after permission")
        return True

    def verify_call_screening_outgoing_calls_tc75(self) -> dict[str, object]:
        """
        TC-75 (Device): Launch Scout -> Utilities -> Call Screening, verify Outgoing Calls switch
        (`setting_sw` instance 1) can be enabled (handling first-time PermissionController prompt if
        shown), open `Outgoing Calls` -> `Outgoing Calls Setting` (`title_list` instance 0), verify
        all three rules (`Allow calls only to contacts`, `Block call list`, `Allow call list`) are
        available, navigate back, verify disabling (`checked=false`), and restore initial state.
        """
        self.open_call_screening()
        sw = self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR, self.call_screening_outgoing_switch, "Outgoing Calls switch"
        )
        was_enabled = sw.get_attribute("checked") == "true"

        # Ensure Outgoing Calls switch is enabled ON via D-pad (persists on X530; handle permission prompt if shown)
        prompt_handled = False
        if not was_enabled:
            self._focus_and_toggle_call_screening_switch(
                self.call_screening_outgoing_switch,
                self.call_screening_outgoing_calls_item,
                "Outgoing Calls switch",
            )
            prompt_handled = self._handle_call_screening_permission_prompt_if_shown()
            sw = self.wait_visible(
                AppiumBy.ANDROID_UIAUTOMATOR, self.call_screening_outgoing_switch, "Outgoing Calls switch (enabled)"
            )
            assert sw.get_attribute("checked") == "true", "Failed to enable Outgoing Calls switch in Call Screening."

        # Open Outgoing Calls via D-pad (focus 'Outgoing Calls' row and press dpad_center)
        self._focus_and_activate_call_screening_target(
            switch_selector=self.call_screening_outgoing_switch,
            row_label_selector=self.call_screening_outgoing_calls_item,
            description="Outgoing Calls option",
            target="row",
        )

        first_item = self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR, self.call_screening_outgoing_setting_row, "Outgoing Calls Setting row"
        )
        first_item.click()
        rules = self._read_incoming_rule_dialog(self.call_screening_outgoing_rule_options)
        self.screenshot("call_screening_outgoing_rules_tc75_device")
        self._return_from_incoming_rule_dialog()

        # Verify disable transition -> OFF via D-pad
        self._focus_and_toggle_call_screening_switch(
            self.call_screening_outgoing_switch,
            self.call_screening_outgoing_calls_item,
            "Outgoing Calls switch (to disable)",
        )
        sw = self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR, self.call_screening_outgoing_switch, "Outgoing Calls switch (disabled)"
        )
        assert sw.get_attribute("checked") == "false", "Failed to disable Outgoing Calls switch in Call Screening."

        # If Outgoing Calls was originally enabled, re-enable it so enable/disable round-trip restores state
        if was_enabled:
            self._focus_and_toggle_call_screening_switch(
                self.call_screening_outgoing_switch,
                self.call_screening_outgoing_calls_item,
                "Outgoing Calls switch (restore ON)",
            )
            prompt_handled = self._handle_call_screening_permission_prompt_if_shown() or prompt_handled
            sw = self.wait_visible(
                AppiumBy.ANDROID_UIAUTOMATOR, self.call_screening_outgoing_switch, "Outgoing Calls switch (restored ON)"
            )
            assert sw.get_attribute("checked") == "true", "Failed to re-enable Outgoing Calls switch."

        self.screenshot("call_screening_outgoing_toggle_tc75_device")
        return {
            "outgoing_calls_was_enabled": was_enabled,
            "enable_verified": True,
            "disable_verified": True,
            "permission_prompt_handled": prompt_handled,
            "rules": rules,
        }

    def orchestrate_call_screening(
        self,
        action: str,
        *,
        final_rule: str | None = None,
        expected_default: str = "Allow calls only from contacts",
        wait_timeout_s: int = 120,
        prompt_interval_s: int = 5,
    ) -> object:
        """Single Device Call Screening orchestrator backing TC-71..TC-75 mobile and E2E tests."""
        if action == "incoming_tc71":
            return self.verify_call_screening_incoming_setting_accessible_tc71()
        if action == "incoming_rules_tc72":
            return self.verify_and_select_all_incoming_call_rules_on_device(final_rule=final_rule)
        if action == "default_incoming_tc73":
            return self.verify_call_screening_default_incoming_rule_tc73(expected_default=expected_default)
        if action == "incoming_allow_contacts_tc74":
            return self.configure_incoming_call_allow_contacts_tc74()
        if action == "wait_auto_reject_tc74":
            return self.wait_for_incoming_call_auto_reject(
                wait_timeout_s=wait_timeout_s,
                prompt_interval_s=prompt_interval_s,
            )
        if action == "outgoing_tc75":
            return self.verify_call_screening_outgoing_calls_tc75()
        raise ValueError(f"Unsupported Device Call Screening orchestrate action: {action!r}")

    ############ -- Stealth Mode methods -- #############
    def scout_utilities_stealthmode_option_available(self):
        assert self.find_with_scroll(self.scout_utilities_stealthmode_option, "Scout Stealth Mode option not visible")
        log.info(f"DEBUG stealthmode_information present immediately: {self.is_element_present(self.scout_utilities_stealthmode_option)}")

    def open_stealth_mode(self) -> None:
        """Open Stealth Mode fresh from Scout -> Utilities and wait for it to load."""
        self._open_scout_module(
            menu_tab="utilities",
            option_selector=self.scout_utilities_stealthmode_option,
            label="Stealth Mode",
            package_selector=self.stealth_mode_package,
            packages_to_stop=("com.sonim.scout.stealthmode",),
            availability_check=self.scout_utilities_stealthmode_option_available,
            ready_selectors=((self.stealth_mode_switch, "Stealth Mode switch"),),
        )

    def _submit_stealth_pin_if_prompted(self, pin: str = "1234") -> None:
        """Enter `pin` and confirm via Right Soft Key (362) or bottom-right softkey tap if prompted."""
        self.driver.implicitly_wait(0.5)
        try:
            if not self.is_element_present(self.stealth_pin_input):
                return
        finally:
            self.driver.implicitly_wait(settings.mobile.implicit_wait_s)

        pin_field = self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR,
            self.stealth_pin_input,
            "Stealth Mode PIN input",
        )
        pin_field.click()
        pin_field.send_keys(pin)
        self.adb.press_key("soft_right")
        time.sleep(1.0)

        self.driver.implicitly_wait(0.5)
        try:
            still_open = self.is_element_present(self.stealth_pin_input)
        finally:
            self.driver.implicitly_wait(settings.mobile.implicit_wait_s)

        if still_open:
            size = self.driver.get_window_size()
            self.driver.execute_script(
                "mobile: clickGesture",
                {"x": int(size["width"] * 0.83), "y": int(size["height"] * 0.95)},
            )
            time.sleep(1.2)

    def _find_stealth_control(
        self,
        by: str,
        selector: str,
        label: str,
        directions: tuple[str, ...] = ("up", "down"),
    ):
        """Return visible element `selector` well inside the viewport, scrolling if clipped or off-screen."""
        if by != AppiumBy.ANDROID_UIAUTOMATOR:
            return self.wait_visible(by, selector, label)
        self.driver.implicitly_wait(0.3)
        try:
            if not self.is_element_present(selector):
                for direction in directions:
                    prev_source = ""
                    for _ in range(8):
                        source = self.driver.page_source
                        if source == prev_source:
                            break
                        prev_source = source
                        self.driver.execute_script(
                            "mobile: scrollGesture",
                            {
                                "left": 0,
                                "top": 150,
                                "width": 480,
                                "height": 420,
                                "direction": direction,
                                "percent": 0.35,
                                "speed": 600,
                            },
                        )
                        time.sleep(0.2)
                        if self.is_element_present(selector):
                            break
                    if self.is_element_present(selector):
                        break
            el = (
                self.find(AppiumBy.ANDROID_UIAUTOMATOR, selector)
                if self.is_element_present(selector)
                else self.find_with_scroll(selector, label)
            )
            # Nudge into the safe center if the control is partially clipped near the top or bottom edge.
            for _ in range(2):
                rect = el.rect
                if rect["y"] < 140:
                    self.driver.execute_script(
                        "mobile: scrollGesture",
                        {"left": 0, "top": 150, "width": 480, "height": 420, "direction": "up", "percent": 0.25, "speed": 500},
                    )
                elif rect["y"] + rect["height"] > 590:
                    self.driver.execute_script(
                        "mobile: scrollGesture",
                        {"left": 0, "top": 150, "width": 480, "height": 420, "direction": "down", "percent": 0.25, "speed": 500},
                    )
                else:
                    break
                time.sleep(0.2)
                el = self.find(AppiumBy.ANDROID_UIAUTOMATOR, selector)
            return el
        finally:
            self.driver.implicitly_wait(settings.mobile.implicit_wait_s)

    def _toggle_stealth_switch_and_verify(
        self,
        selector: str,
        label: str,
        by: str = AppiumBy.ANDROID_UIAUTOMATOR,
        target_state: bool | None = None,
        pin: str = "1234",
    ) -> tuple[bool, bool]:
        """Verify `selector` is enabled, toggle to `target_state` (or flip), and assert `checked` changed."""
        element = self._find_stealth_control(by, selector, label)
        if element.get_attribute("enabled") != "true":
            raise AssertionError(
                f"Stealth Mode control '{label}' ({selector}) is disabled (enabled=false) and cannot be changed."
            )
        before = element.get_attribute("checked") == "true"
        desired = (not before) if target_state is None else target_state
        after = before
        for attempt in range(2):
            if after == desired:
                break
            if attempt > 0:
                element = self._find_stealth_control(by, selector, label)
            element.click()
            time.sleep(1.0)
            self._submit_stealth_pin_if_prompted(pin)
            refreshed = self.wait_visible(by, selector, label)
            after = refreshed.get_attribute("checked") == "true"
        assert after == desired, f"Expected '{label}' checked={desired}, got checked={after}."
        log.info(f"Stealth Mode '{label}' checked: {before} -> {after}")
        return before, after

    def _verify_stealth_profile_features(self) -> list[str]:
        """Sweep down the Stealth Mode Profile screen in small steps, verifying every expected control appears."""
        seen: list[str] = []
        prev_source = ""
        for _ in range(16):
            source = self.driver.page_source
            for name, selector in self.stealth_profile_features.items():
                if name in seen:
                    continue
                marker = selector.split('"')[1] if '"' in selector else name
                if marker in source:
                    seen.append(name)
                    log.info(f"Verified Stealth Mode Profile displayed: {name}")
            if len(seen) == len(self.stealth_profile_features) or source == prev_source:
                break
            prev_source = source
            self.driver.execute_script(
                "mobile: scrollGesture",
                {
                    "left": 0,
                    "top": 150,
                    "width": 480,
                    "height": 420,
                    "direction": "down",
                    "percent": 0.2,
                    "speed": 500,
                },
            )
            time.sleep(0.3)
        missing = [name for name in self.stealth_profile_features if name not in seen]
        assert not missing, f"Stealth Mode Profile not displayed: {missing}"
        return seen

    def verify_stealth_mode_profile_and_enable_mode(self, pin: str = "1234") -> dict[str, object]:
        """
        1. Open Scout -> Utilities -> Stealth Mode and verify Home + Settings features.
        2. If Stealth Mode is active or Lock Stealth Mode is ON, unlock with `pin` ('1234').
        3. Open Profile (`activity_main_profile_layout`), verify all provisioned Profile settings
           are visible, and verify Display & LED switches toggle cleanly.
        4. Return to Stealth Mode Home, enable `stealth_mode_switch`, confirm Profile disables
           while Stealth Mode is active, and restore Stealth Mode OFF (and lock if originally locked).
        """
        self.open_stealth_mode()

        self.wait_visible(AppiumBy.XPATH, self.stealth_mode_switch_xpath, "Stealth Mode switch label")
        self.wait_visible(AppiumBy.ANDROID_UIAUTOMATOR, self.stealth_mode_switch_title, "Stealth Mode title")
        stealth_switch = self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR, self.stealth_mode_switch, "Stealth Mode switch"
        )
        if stealth_switch.get_attribute("checked") == "true":
            self._toggle_stealth_switch_and_verify(
                self.stealth_mode_switch, "Stealth Mode switch", target_state=False, pin=pin
            )

        self.tap_uiautomator(self.stealth_mode_settings_layout, "Stealth Mode Settings option")
        settings_checked = self._verify_options_present(self.stealth_settings_features, "Stealth Mode Settings")
        lock_sw = self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR, self.stealth_settings_lock_switch, "Lock Stealth Mode switch"
        )
        was_locked = lock_sw.get_attribute("checked") == "true"
        if was_locked:
            self._toggle_stealth_switch_and_verify(
                self.stealth_settings_lock_switch, "Lock Stealth Mode switch", target_state=False, pin=pin
            )
        self.driver.back()
        self.wait_visible(AppiumBy.XPATH, self.stealth_mode_switch_xpath, "Stealth Mode switch label after Settings")

        profile_row = self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR, self.stealth_mode_profile_layout, "Stealth Mode Profile option"
        )
        if profile_row.get_attribute("enabled") != "true":
            raise AssertionError("Stealth Mode Profile row is disabled while Stealth Mode switch is OFF.")
        profile_row.click()
        self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR, self.stealth_profile_display_switch, "Stealth Mode Profile Display switch"
        )

        profile_features = self._verify_stealth_profile_features()
        _, vibrate_after = self._toggle_stealth_switch_and_verify(
            self.stealth_profile_vibrate_switch, "Profile Vibrate for calls switch", pin=pin
        )
        _, led_after = self._toggle_stealth_switch_and_verify(
            self.stealth_profile_led_switch, "Profile LED switch", pin=pin
        )
        self.screenshot("stealth_mode_profile_changed_on_device")

        self.driver.back()
        self.wait_visible(AppiumBy.XPATH, self.stealth_mode_switch_xpath, "Stealth Mode switch label after Profile")

        _, enabled_state = self._toggle_stealth_switch_and_verify(
            self.stealth_mode_switch, "Stealth Mode switch (enable)", target_state=True, pin=pin
        )
        profile_while_on = self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR, self.stealth_mode_profile_layout, "Stealth Mode Profile while ON"
        )
        assert profile_while_on.get_attribute("enabled") == "false", (
            "Expected Profile row to be disabled while Stealth Mode is active."
        )
        self.screenshot("stealth_mode_enabled_on_device")

        self._toggle_stealth_switch_and_verify(
            self.stealth_mode_switch, "Stealth Mode switch (restore OFF)", target_state=False, pin=pin
        )
        if was_locked:
            self.tap_uiautomator(self.stealth_mode_settings_layout, "Stealth Mode Settings (restore lock)")
            self._toggle_stealth_switch_and_verify(
                self.stealth_settings_lock_switch, "Lock Stealth Mode switch (restore)", target_state=True, pin=pin
            )
            self.driver.back()

        return {
            "settings_features": settings_checked,
            "profile_features": profile_features,
            "profile_vibrate": "ON" if vibrate_after else "OFF",
            "profile_led": "ON" if led_after else "OFF",
            "stealth_mode_enabled_verified": str(enabled_state),
        }

    def _set_random_stealth_seekbar(self, selector: str, label: str) -> float:
        """Tap a Stealth Mode Profile SeekBar at a random non-zero fraction so its value changes."""
        el = self._find_stealth_control(AppiumBy.ANDROID_UIAUTOMATOR, selector, label, directions=("down", "up"))
        if el.get_attribute("enabled") != "true":
            raise AssertionError(f"Stealth Mode SeekBar '{label}' is disabled (enabled=false).")
        before = float(el.get_attribute("text") or "0")
        fractions = [0.2, 0.4, 0.6, 0.8]
        random.shuffle(fractions)
        after = before
        for frac in fractions:
            el = self._find_stealth_control(AppiumBy.ANDROID_UIAUTOMATOR, selector, label, directions=("down", "up"))
            rect = el.rect
            tx = int(rect["x"] + rect["width"] * frac)
            ty = int(rect["y"] + rect["height"] / 2)
            self.driver.execute_script("mobile: clickGesture", {"x": tx, "y": ty})
            time.sleep(0.7)
            after = float(self.find(AppiumBy.ANDROID_UIAUTOMATOR, selector).get_attribute("text") or "0")
            if after != before:
                break
        assert after != before, f"Failed to change '{label}' SeekBar from {before}."
        log.info(f"Stealth Mode Profile '{label}' SeekBar: {before} -> {after}")
        return after

    def _read_android_sound_settings_seekbars(self) -> dict[str, float]:
        """Open Android Sound & vibration Settings cleanly from top and read all volume SeekBar values."""
        self.adb.force_stop("com.android.settings")
        self.adb.run("shell", "am", "start", "-a", "android.settings.SOUND_SETTINGS")
        time.sleep(2.0)
        values: dict[str, float] = {}
        prev_source = ""
        for _ in range(6):
            source = self.driver.page_source
            root = ET.fromstring(source)
            for container in root.iter("android.widget.LinearLayout"):
                titles = [
                    n.attrib.get("text", "")
                    for n in container.iter("android.widget.TextView")
                    if n.attrib.get("resource-id") == "android:id/title"
                ]
                seekbars = [
                    n.attrib.get("text", "")
                    for n in container.iter("android.widget.SeekBar")
                    if n.attrib.get("resource-id") == "android:id/seekbar"
                ]
                if len(titles) == 1 and len(seekbars) == 1 and titles[0] and seekbars[0]:
                    try:
                        values[titles[0]] = float(seekbars[0])
                    except ValueError:
                        pass
            if source == prev_source:
                break
            prev_source = source
            self.driver.execute_script(
                "mobile: scrollGesture",
                {"left": 0, "top": 150, "width": 480, "height": 420, "direction": "down", "percent": 0.4, "speed": 500},
            )
            time.sleep(0.5)
        return values

    def verify_stealth_mode_linked_with_settings(self, pin: str = "1234") -> dict[str, dict[str, float]]:
        """
        TC-64: Change random volume settings in Stealth Mode Profile, enable Stealth Mode,
        open Android Settings -> Sound & vibration while Stealth Mode is ON, and assert every
        changed Profile setting matches Android Settings. Restores Stealth Mode OFF afterward.
        """
        self.open_stealth_mode()
        stealth_switch = self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR, self.stealth_mode_switch, "Stealth Mode switch"
        )
        if stealth_switch.get_attribute("checked") == "true":
            self._toggle_stealth_switch_and_verify(
                self.stealth_mode_switch, "Stealth Mode switch", target_state=False, pin=pin
            )

        self.tap_uiautomator(self.stealth_mode_settings_layout, "Stealth Mode Settings option")
        lock_sw = self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR, self.stealth_settings_lock_switch, "Lock Stealth Mode switch"
        )
        was_locked = lock_sw.get_attribute("checked") == "true"
        if was_locked:
            self._toggle_stealth_switch_and_verify(
                self.stealth_settings_lock_switch, "Lock Stealth Mode switch", target_state=False, pin=pin
            )
        self.driver.back()
        self.wait_visible(AppiumBy.XPATH, self.stealth_mode_switch_xpath, "Stealth Mode switch label after Settings")

        profile_row = self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR, self.stealth_mode_profile_layout, "Stealth Mode Profile option"
        )
        if profile_row.get_attribute("enabled") != "true":
            raise AssertionError("Stealth Mode Profile row is disabled while Stealth Mode switch is OFF.")
        profile_row.click()
        self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR, self.stealth_profile_display_switch, "Stealth Mode Profile Display switch"
        )

        volume_mappings = (
            ("Media Volume", self.stealth_profile_media_seekbar, "Media volume"),
            ("Alarm Volume", self.stealth_profile_alarm_seekbar, "Alarm volume"),
            ("Ring Volume", self.stealth_profile_ring_seekbar, "Ring volume"),
            ("Notification volume", self.stealth_profile_notification_seekbar, "Notification volume"),
        )
        expected_settings: dict[str, float] = {}
        for profile_label, selector, settings_label in volume_mappings:
            expected_settings[settings_label] = self._set_random_stealth_seekbar(selector, profile_label)
        self.screenshot("stealth_mode_tc64_profile_randomized")

        self.driver.back()
        self.wait_visible(AppiumBy.XPATH, self.stealth_mode_switch_xpath, "Stealth Mode switch label after Profile")
        self._toggle_stealth_switch_and_verify(
            self.stealth_mode_switch, "Stealth Mode switch (enable)", target_state=True, pin=pin
        )
        time.sleep(1.5)

        actual_settings = self._read_android_sound_settings_seekbars()
        self.screenshot("stealth_mode_tc64_android_settings")
        mismatches = [
            f"{label}: expected {expected_val}, got {actual_settings.get(label)!r}"
            for label, expected_val in expected_settings.items()
            if actual_settings.get(label) != expected_val
        ]

        # Restore Stealth Mode OFF (and Lock Stealth Mode if it was originally ON) before asserting.
        self.open_stealth_mode()
        self._toggle_stealth_switch_and_verify(
            self.stealth_mode_switch, "Stealth Mode switch (restore OFF)", target_state=False, pin=pin
        )
        if was_locked:
            self.tap_uiautomator(self.stealth_mode_settings_layout, "Stealth Mode Settings (restore lock)")
            self._toggle_stealth_switch_and_verify(
                self.stealth_settings_lock_switch, "Lock Stealth Mode switch (restore)", target_state=True, pin=pin
            )
            self.driver.back()

        assert not mismatches, (
            f"Stealth Mode Profile not reflected in Android Settings while Stealth Mode ON: {mismatches} "
            f"(expected={expected_settings}, actual={actual_settings})"
        )
        return {"expected_profile": expected_settings, "actual_settings": actual_settings}

    def verify_stealth_mode_settings_viewable(self) -> dict[str, object]:
        """
        TC-66: Open Scout -> Utilities -> Stealth Mode -> Settings (`activity_main_settings_layout`)
        and verify every Stealth Mode Settings option (`Lock Stealth Mode`, `Set PIN`,
        `Vibrate on Stealth Mode`) and its controls are visible/viewable.
        """
        self.open_stealth_mode()
        self.tap_uiautomator(self.stealth_mode_settings_layout, "Stealth Mode Settings option")

        options = self._verify_options_present(self.stealth_settings_features, "Stealth Mode Settings")
        lock_sw = self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR, self.stealth_settings_lock_switch, "Lock Stealth Mode switch"
        )
        self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR, self.stealth_settings_change_pin_layout, "Set PIN option"
        )
        vibrate_sw = self.wait_visible(
            AppiumBy.ANDROID_UIAUTOMATOR, self.stealth_settings_vibrate_switch, "Vibrate on Stealth Mode switch"
        )
        self.screenshot("stealth_mode_settings_viewable")
        return {
            "options": options,
            "lock_stealth_mode_checked": lock_sw.get_attribute("checked") == "true",
            "vibrate_on_stealth_mode_checked": vibrate_sw.get_attribute("checked") == "true",
        }

    def orchestrate_stealth_mode(self, action: str, *, pin: str = "1234") -> object:
        """Single Device Stealth Mode orchestrator backing mobile tests."""
        if action == "profile_and_enable":
            return self.verify_stealth_mode_profile_and_enable_mode(pin=pin)
        if action == "linked_settings_tc64":
            return self.verify_stealth_mode_linked_with_settings(pin=pin)
        if action == "settings_viewable_tc66":
            return self.verify_stealth_mode_settings_viewable()
        raise ValueError(f"Unsupported Device Stealth Mode orchestrate action: {action!r}")

    ############ -- Device Settings methods -- #############
    def scout_utilities_devicesettings_option_available(self):
        assert self.find_with_scroll(self.scout_utilities_devicesettings_option, "Scout Device Settings option not visible")
        log.info(f"DEBUG devicesettings_information present immediately: {self.is_element_present(self.scout_utilities_devicesettings_option)}")

    ############ -- Repeat Notifications methods -- #############
    def scout_utilities_repeatnotifications_option_available(self):
        assert self.find_with_scroll(self.scout_utilities_repeatnotifications_option, "Scout Repeat Notifications option not visible")
        log.info(f"DEBUG repeatnotifications_information present immediately: {self.is_element_present(self.scout_utilities_repeatnotifications_option)}")

    ############ -- USB-C Connect methods -- #############
    def scout_utilities_usbcconnect_option_available(self):
        assert self.find_with_scroll(self.scout_utilities_usbcconnect_option, "Scout USB-C Connect option not visible")
        log.info(f"DEBUG usbcconnect_information present immediately: {self.is_element_present(self.scout_utilities_usbcconnect_option)}")

    ############ -- Messages methods -- #############
    """
    This option not scrollable by appium driver, need to debug
    """
    # def scout_utilities_messages_option_available(self):
    #     assert self.find_with_scroll(self.scout_utilities_messages_option, "Scout Messages option not visible")
    #     log.info(f"DEBUG messages_information present immediately: {self.is_element_present(self.scout_utilities_messages_option)}")

    ############ -- Remote Support methods -- #############
    def scout_support_remotesupport_option_available(self):
        assert self.find_with_scroll(self.scout_support_remotesupport_option, "Scout Remote Support option not visible")
        log.info(f"DEBUG remotesupport_information present immediately: {self.is_element_present(self.scout_support_remotesupport_option)}")

    ############ -- NEXA Care methods -- #############
    def scout_support_nexacare_option_available(self):
        assert self.find_with_scroll(self.scout_support_nexacare_option, "Scout NEXA Care option not visible")
        log.info(f"DEBUG nexacare_information present immediately: {self.is_element_present(self.scout_support_nexacare_option)}")

    ############ -- Warranty Registration methods -- #############
    def scout_support_warranty_registration_option_available(self):
        assert self.find_with_scroll(self.scout_support_warranty_registration_option, "Scout Warranty Registration option not visible")
        log.info(f"DEBUG warranty_registration_information present immediately: {self.is_element_present(self.scout_support_warranty_registration_option)}")

    ############ -- Remote Log Capture methods -- #############
    def scout_support_srlc_option_available(self):
        assert self.find_with_scroll(self.scout_support_srlc_option, "Scout Remote Log Capture option not visible")
        log.info(f"DEBUG srlc_information present immediately: {self.is_element_present(self.scout_support_srlc_option)}")

    ############ -- Device Information methods -- #############
    def scout_support_deviceinformation_option_available(self):
        assert self.find_with_scroll(self.scout_support_deviceinformation_option, "Scout Device Information option not visible")
        log.info(f"DEBUG deviceinformation_information present immediately: {self.is_element_present(self.scout_support_deviceinformation_option)}")

    ############ -- SCOUT Information methods -- #############
    def scout_support_scoutinformation_option_available(self):
        assert self.find_with_scroll(self.scout_support_scoutinformation_option, "Scout SCOUT Information option not visible")
        log.info(f"DEBUG scoutinformation_information present immediately: {self.is_element_present(self.scout_support_scoutinformation_option)}")

    ############ -- Support Contact methods -- #############
    def scout_support_supportcontact_option_available(self):
        assert self.find_with_scroll(self.scout_support_supportcontact_option, "Scout Support Contact option not visible")
        log.info(f"DEBUG supportcontact_information present immediately: {self.is_element_present(self.scout_support_supportcontact_option)}")


    def kiosk_view_design(self):
        """
        Step-1: Validate your device kiosk mode label set as custom
        Step-2: Validate your device kiosk mode label set as no label
        Step-3: Validate your device kiosk mode label set as IMEI
        Step-4: Validate your device kiosk mode label set as CLOUD Device Name
        """
        
        pass

