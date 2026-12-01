"""All Appium/device activity for the Scout app lives here.

Mirrors `mobile.pages.X530.settings.settings_page.SettingsPage`'s structure:
one page object per app, built on `MobileBasePage`. The UI selectors below
are placeholders — capture the real ones with Appium Inspector once Scout
is running on-device and its actual screen hierarchy is known.
"""

from appium.webdriver.common.appiumby import AppiumBy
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
        
        # Unique reference locators used only to identify which Scout home
        # tab (Setup / Utilities / Support) is currently on screen — each
        # text is unique to its tab, so whichever one is present tells you
        # where you are.
        # self.scout_setup_menu_ref = 'new UiSelector().text("SafeGuard")'
        # self.scout_utilities_menu_ref = 'new UiSelector().text("Contact Transfer")'
        # self.scout_support_menu_ref = 'new UiSelector().text("Remote Support")'
        self.scout_setup_safeguard_option = 'new UiSelector().text("SafeGuard")'
        self.scout_setup_appupdater_option = 'new UiSelector().text("App Updater")'
        self.scout_setup_kiosk_option = 'new UiSelector().text("Kiosk Mode")'
        self.scout_setup_mdmhelper_option = 'new UiSelector().text("MDM Helper")'
        self.scout_utilities_contacttransfer_option ='new UiSelector().text("Contact Transfer")'
        self.scout_utilities_nexableconnect_option = 'new UiSelector().text("NEXA BLE Connect")'
        self.scout_utilities_callscreening_option = 'new UiSelector().text("Call Screening")'
        self.scout_utilities_stealthmode_option = 'new UiSelector().text("Stealth Mode")'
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

    # -- Scout app navigation ------------------------------------------
    def open_scout(self) -> None:
        """Launch the Scout app via its launcher activity.

        Uses `monkey -c android.intent.category.LAUNCHER` instead of
        `am start -n <package>/<activity>` since the launch activity class
        name isn't known yet — this only needs the package name.
        """
        self.adb.force_stop(SCOUT_PACKAGE)
        self.adb.run("shell", "monkey", "-p", SCOUT_PACKAGE, "-c", "android.intent.category.LAUNCHER", "1")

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

    def get_current_scout_menu(self) -> str:
        """Identify which Scout home tab (Setup, Utilities, or Support) is
        currently displayed, using each tab's unique reference element."""

        if self.is_element_present(self.scout_setup_safeguard_option) or self.is_element_present(self.scout_setup_mdmhelper_option):
            return "setup"
        if self.is_element_present(self.scout_utilities_contacttransfer_option) or self.is_element_present(self.scout_utilities_messages_option) or self.is_element_present(self.scout_utilities_usbcconnect_option):
            return "utilities"
        if self.is_element_present(self.scout_support_remotesupport_option) or self.is_element_present(self.scout_support_supportcontact_option):
            return "support"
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

    ############ -- SafeGuard methods -- #############
    def scout_setup_safeguard_option_available(self):
        assert self.find_with_scroll(self.scout_setup_safeguard_option, "Scout Safeguard option not visible")
        log.info(f"DEBUG safeguard_information present immediately: {self.is_element_present(self.scout_setup_safeguard_option)}")

    ############ -- AppUpdater methods -- #############
    def scout_setup_appupdater_option_available(self):
        assert self.find_with_scroll(self.scout_setup_appupdater_option, "Scout AppUpdater option not visible")
        log.info(f"DEBUG appupdater_information present immediately: {self.is_element_present(self.scout_setup_appupdater_option)}")

    

    ############ -- Kiosk methods -- #############
    def scout_setup_kiosk_option_available(self):
        assert self.find_with_scroll(self.scout_setup_kiosk_option, "Scout Kiosk option not visible")
        log.info(f"DEBUG kiosk_information present immediately: {self.is_element_present(self.scout_setup_kiosk_option)}")

    ############ -- MDM Helper methods -- #############
    def scout_setup_mdmhelper_option_available(self):
        assert self.find_with_scroll(self.scout_setup_mdmhelper_option, "Scout Kiosk option not visible")
        log.info(f"DEBUG mdmhelper_information present immediately: {self.is_element_present(self.scout_setup_mdmhelper_option)}")

    ############ -- Contact Transfer methods -- #############
    def scout_utilities_contacttransfer_option_available(self):
        assert self.find_with_scroll(self.scout_utilities_contacttransfer_option, "Scout Contact Transfer option not visible")
        log.info(f"DEBUG contacttransfer_information present immediately: {self.is_element_present(self.scout_utilities_contacttransfer_option)}")

    ############ -- NEXA BLE Connect methods -- #############
    def scout_utilities_nexableconnect_option_available(self):
        assert self.find_with_scroll(self.scout_utilities_nexableconnect_option, "Scout NEXA BLE Connect option not visible")
        log.info(f"DEBUG nexableconnect_information present immediately: {self.is_element_present(self.scout_utilities_nexableconnect_option)}")

    ############ -- Call Screening methods -- #############
    def scout_utilities_callscreening_option_available(self):
        assert self.find_with_scroll(self.scout_utilities_callscreening_option, "Scout Call Screening option not visible")
        log.info(f"DEBUG callscreening_information present immediately: {self.is_element_present(self.scout_utilities_callscreening_option)}")

    ############ -- Stealth Mode methods -- #############
    def scout_utilities_stealthmode_option_available(self):
        assert self.find_with_scroll(self.scout_utilities_stealthmode_option, "Scout Stealth Mode option not visible")
        log.info(f"DEBUG stealthmode_information present immediately: {self.is_element_present(self.scout_utilities_stealthmode_option)}")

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

