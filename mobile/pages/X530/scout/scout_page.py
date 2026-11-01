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
        self.scout_setup_menu_ref = 'new UiSelector().text("SafeGuard")'
        self.scout_utilities_menu_ref = 'new UiSelector().text("Contact Transfer")'
        self.scout_support_menu_ref = 'new UiSelector().text("Remote Support")'

        # Locators (UiAutomator2 selectors) — fill in as real screens/options
        # are captured. e.g. self.some_option = 'new UiSelector().text("Some Option")'

    # -- Scout app navigation ------------------------------------------
    def open_scout(self) -> None:
        """Launch the Scout app via its launcher activity.

        Uses `monkey -c android.intent.category.LAUNCHER` instead of
        `am start -n <package>/<activity>` since the launch activity class
        name isn't known yet — this only needs the package name.
        """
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
        

    def policy_name_check(self) -> None:
        policy_name_value_expected = "test dub"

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

        self.adb.press_key("dpad_right")
        self.adb.press_key("dpad_right")
        self.adb.press_key("dpad_right")
        self.tap_with_scroll(self.scout_information, "Clicks scout information")
        self.find_with_scroll(self.scout_information_policy_name, "Policy name is visible")
        """
        policy_name = self.find_with_scroll(self.scout_information_policy_name_value)
        policy_name_value = policy_name.text
        log.info(f"Policy name populating: {policy_name_value}")
        # assert policy_name_value == policy_name_value_expected, (
        #     f"Expected policy name '{policy_name_value_expected}' but found '{policy_name_value}'"
        # )
        """

    def get_current_scout_menu(self) -> str:
        """Identify which Scout home tab (Setup, Utilities, or Support) is
        currently displayed, using each tab's unique reference element."""
        if self.is_element_present(self.scout_setup_menu_ref):
            return "setup"
        if self.is_element_present(self.scout_utilities_menu_ref):
            return "utilities"
        if self.is_element_present(self.scout_support_menu_ref):
            return "support"

        raise AssertionError("Could not determine which Scout page is currently displayed")

    def navigate_to_scout_menu(self, target_page: str) -> None:
        """Move left/right across the Setup / Utilities / Support tabs to
        land on `target_page`.

        The distance between the current tab's index and the target tab's
        index in `SCOUT_PAGE_ORDER` gives both the direction and the exact
        press count in one go, e.g. setup -> support is 2x dpad_right,
        support -> setup is 2x dpad_left.
        """
        assert target_page in self.SCOUT_PAGE_ORDER, f"Unknown Scout page: {target_page}"

        current_page = self.get_current_scout_menu()

        presses = self.SCOUT_PAGE_ORDER.index(target_page) - self.SCOUT_PAGE_ORDER.index(current_page)
        key = "dpad_right" if presses > 0 else "dpad_left"
        log.info(f"key to press: {key}")

        for _ in range(abs(presses)):
            self.adb.press_key(key)

        final_page = self.get_current_scout_menu()
        assert final_page == target_page, f"Expected to land on '{target_page}' but found '{final_page}'"
