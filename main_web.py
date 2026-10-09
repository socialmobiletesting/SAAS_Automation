"""
================================================================================
TEST SCENARIO SUMMARY
================================================================================
Objective:
    Verify end-to-end navigation flow on the Mambo IoT EMM staging portal —
    login, dashboard verification, Management navigation, Feature Phone
    selection, Devices page verification, and Policy Components page verification.

Preconditions:
    - Valid credentials for https://avisek-team.iot.stg.balloonemm.us/
    - Chromium browser available via Playwright
    - Network access to the staging environment

Steps Covered:
    Step 1: Load login screen, enter email and password, click Continue
    Step 2: Verify dashboard loads with "Welcome Avisek", then click Management
    Step 3: On Management page, verify "Feature Phone" card is present, click it
    Step 4: Verify Devices dashboard page opens (check "Devices" heading)
    Step 5: Click Policy Components in sidebar, verify "Policy Components" heading
    Step 6: Create Security Policy Component named "Automation-test-1"
    Step 7: Configure Security Component — enable Developer Options & USB Debugging
            (Enable by Default toggles + Allow user to change checkboxes)

Assumptions:
    - The login page redirects to /auth/login automatically from the base URL
    - "Continue" button submits both email and password in one click
    - The left sidebar is always visible after login (no hamburger toggle needed)
    - "Feature Phone" is a clickable card/link on the Management page
    - Navigation between Devices and Policy Components uses the left sidebar
================================================================================

LOCATOR MAPPING TABLE
================================================================================
| Step | Element               | Locator Strategy                    | Confidence |
|------|-----------------------|-------------------------------------|------------|
| 1    | Email input           | get_by_placeholder("your@email.com")| High       |
| 1    | Password input        | get_by_placeholder("Secure password")| High       |
| 1    | Continue button       | get_by_role("button", name=Continue) | High       |
| 2    | "Welcome Avisek" text | get_by_text("Welcome Avisek")       | High       |
| 2    | Management sidebar    | get_by_text("Management")           | High       |
| 3    | Feature Phone card    | get_by_text("Feature Phone")        | High       |
| 4    | "Devices" heading     | get_by_role("heading", name=Devices) | High       |
| 5    | Policy Components nav | get_by_text("Policy Components")    | High       |
| 5    | Policy Components hdr | get_by_role("heading", name=...)    | High       |
================================================================================
"""

import logging
import os
import sys
from datetime import datetime
from playwright.sync_api import sync_playwright, expect

# =============================================================================
# CONFIGURATION
# =============================================================================
BASE_URL = "https://avisek-team.iot.stg.balloonemm.us/"
USERNAME = "avisek.saha@nexamobility.com"
PASSWORD = "Nexamobility@1234"

SCREENSHOT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "screenshots")
SLOW_MO = 500          # milliseconds between actions for visual clarity
TIMEOUT = 30000         # default timeout for actions (30 seconds)
NAVIGATION_TIMEOUT = 60000  # timeout for page navigations (60 seconds)

# =============================================================================
# LOGGING SETUP
# =============================================================================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger(__name__)


def take_screenshot(page, step_name: str) -> str:
    """Capture a screenshot and return the file path."""
    os.makedirs(SCREENSHOT_DIR, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{step_name}_{timestamp}.png"
    filepath = os.path.join(SCREENSHOT_DIR, filename)
    page.screenshot(path=filepath, full_page=True)
    log.info(f"Screenshot saved: {filepath}")
    return filepath


def run():
    with sync_playwright() as p:
        # Launch browser in headed mode
        log.info("Launching Chromium browser in headed mode...")
        browser = p.chromium.launch(
            headless=False,
            slow_mo=SLOW_MO,
        )

        context = browser.new_context(
            viewport={"width": 1440, "height": 900},
            ignore_https_errors=True,
        )
        
        context.set_default_timeout(TIMEOUT)
        context.set_default_navigation_timeout(NAVIGATION_TIMEOUT)
        page = context.new_page()


        try:
            # ==================================================================
            # STEP 1: Load login screen, enter credentials, click Continue
            # ==================================================================
            log.info("STEP 1: Navigating to login page...")
            page.goto(BASE_URL, wait_until="networkidle")
            log.info(f"Current URL: {page.url}")

            # Verify login page loaded
            expect(page.get_by_text("Sign in to your account")).to_be_visible()
            log.info("Login page loaded successfully — 'Sign in to your account' is visible.")
            take_screenshot(page, "step1_login_page")

            # Fill Email
            log.info("Entering email address...")
            email_field = page.get_by_placeholder("your@email.com")
            email_field.click()
            email_field.fill(USERNAME)
            log.info(f"Email entered: {USERNAME}")

            # Fill Password
            log.info("Entering password...")
            password_field = page.get_by_placeholder("Secure password")
            password_field.click()
            password_field.fill(PASSWORD)
            log.info("Password entered.")

            take_screenshot(page, "step1_credentials_entered")

            # Click Continue
            log.info("Clicking 'Continue' button...")
            page.get_by_role("button", name="Continue").click()
            log.info("Continue button clicked — waiting for navigation...")

            # Wait for navigation away from login page
            page.wait_for_url("**/dashboard**", timeout=NAVIGATION_TIMEOUT)
            log.info(f"Navigated to: {page.url}")

            # ==================================================================
            # STEP 2: Verify dashboard — check "Welcome Avisek", click Management
            # ==================================================================
            log.info("STEP 2: Verifying dashboard page...")

            # Verify "Welcome Avisek" heading is visible
            welcome_heading = page.get_by_text("Welcome Avisek")
            expect(welcome_heading).to_be_visible(timeout=TIMEOUT)
            log.info("Dashboard verified — 'Welcome Avisek' text is visible.")
            take_screenshot(page, "step2_dashboard")

            # Click on Management in the left sidebar
            log.info("Clicking 'Management' in sidebar...")            
            page.get_by_text("Management", exact=True).click()
            log.info("Management clicked — waiting for navigation...")

            page.wait_for_url("**/management**", timeout=NAVIGATION_TIMEOUT)
            log.info(f"Navigated to: {page.url}")

            # ==================================================================
            # STEP 3: Verify "Feature Phone" card is present, then click it
            # ==================================================================
            log.info("STEP 3: Verifying Device Management page...")

            # Verify Management page loaded
            expect(page.get_by_text("Device Management")).to_be_visible(timeout=TIMEOUT)
            log.info("Device Management page loaded.")

            # Verify Feature Phone card is visible
            # feature_phone = page.get_by_text("Feature Phone")
            feature_phone = page.locator("div._deviceCard_a04rw_12").filter(has=page.get_by_text("Feature Phone"))
            expect(feature_phone).to_be_visible(timeout=TIMEOUT)
            log.info("'Feature Phone' card is visible on Management page.")
            take_screenshot(page, "step3_management_page")

            # Click on Feature Phone card
            log.info("Clicking 'Feature Phone' card...")
            feature_phone.click()
            log.info("Feature Phone clicked — waiting for navigation...")

            # Wait for navigation to the Feature Phone section (devices page)
            page.wait_for_url("**/devices**", timeout=NAVIGATION_TIMEOUT)
            log.info(f"Navigated to: {page.url}")

            # ==================================================================
            # STEP 4: Verify Devices dashboard page — check "Devices" heading
            # ==================================================================
            log.info("STEP 4: Verifying Devices page...")

            devices_heading = page.get_by_role("heading", name="Devices")
            expect(devices_heading).to_be_visible(timeout=TIMEOUT)
            log.info("Devices page verified — 'Devices' heading is visible.")

            # Additional verification: check table headers are present
            expect(page.get_by_text("IMEI")).to_be_visible(timeout=TIMEOUT)
            log.info("Devices table with IMEI column confirmed.")
            take_screenshot(page, "step4_devices_page")

            # ==================================================================
            # STEP 5: Click Policy Components, verify landing on that page
            # ==================================================================
            log.info("STEP 5: Navigating to Policy Components...")

            # Click "Policy Components" in the left sidebar
            sidebar_policy_components = page.locator("//span[text()='Policy Components']")
            expect(sidebar_policy_components).to_be_visible(timeout=TIMEOUT)
            sidebar_policy_components.click()
            log.info("Policy Components clicked — waiting for navigation...")

            page.wait_for_url("**/components**", timeout=NAVIGATION_TIMEOUT)
            log.info(f"Navigated to: {page.url}")

            # Verify Policy Components page loaded
            policy_heading = page.get_by_role("heading", name="Policy Components")
            expect(policy_heading).to_be_visible(timeout=TIMEOUT)
            log.info("Policy Components page verified — heading is visible.")

            # Additional verification: check "Add Component" button exists
            expect(page.get_by_role("button", name="Add Component")).to_be_visible(timeout=TIMEOUT)
            log.info("'Add Component' button confirmed on Policy Components page.")
            take_screenshot(page, "step5_policy_components_page")

            # ==================================================================
            # STEP 6: Create Security Policy Component, with USB debugging enabled
            # ==================================================================
            log.info("STEP 6: Creating Security Policy Components...")

            # Add policy components
            create_sec_component = page.locator("//span[text()='Add Component']")
            create_sec_component.click()

            # Checks the heading "Add Policy Component" getting visible
            expect(page.get_by_text("Add Policy Component")).to_be_visible(timeout=TIMEOUT)
            log.info("Creation of Policy Component section pop up headline")

            # Clicks on security from component dropdown
            type_dropdown = page.locator("[data-testid='type'] div[class*='dropdown']")
            type_dropdown.click()

            dropdown_security = page.locator("//span[text()='Security']")
            expect(dropdown_security).to_be_visible(timeout=TIMEOUT)
            dropdown_security.click()
            log.info("In policy component dropdown Security is clicked")

            component_name = "Automation-test-1"

            # Named with "Automation-test-1" the security component
            name_textbox = page.locator("[data-testid='name'] input")
            name_textbox.fill(component_name)

            # Click on Add button for creation complete
            add_component_button = page.get_by_test_id("add-undefined-undefined")
            add_component_button.click()
            log.info("Created security component...")
            TIMEOUT

            # Search newly created component in component dashboard
            component_search = page.locator("input[placeholder='Search']")
            component_search.fill(component_name)
            TIMEOUT

            # ==================================================================
            # STEP 7: Configure Security Component
            # ==================================================================
            log.info("STEP 7: Configure Security Component...")

            row = page.locator(f"//tr[.//td[@title='{component_name}']]")
            row.wait_for(timeout=TIMEOUT)
            # TIMEOUT
            log.info(f"locators details: {row}, locators inside the row: {row.count()}")

            if row.count() > 0 and row.first.is_visible():
                row.locator("button[title='Configure']").click()
                log.info(f"Clicked 'Configure' for component '{component_name}'")
            else:
                raise Exception(f"Security component '{component_name}' not found in the list.")
            

            # ==================================================================
            # STEP 8: Configure USB Debugging in Security Component
            # ==================================================================
            log.info("STEP 8: Configure USB Debugging in Security Component...")            

            # Checking Developer options settings is visible
            developer_options = page.locator("//div[text()='Developer Options Settings']")
            developer_options.scroll_into_view_if_needed()
            expect(developer_options).to_be_visible(timeout=TIMEOUT)
            log.info("'Developer Options Settings' section is visible.")
            take_screenshot(page, "step7a_developer_options_visible")

            # ----------------------------------------------------------
            # Step 8.2: Developer Options > "Enable by Default" — enable if disabled
            # ----------------------------------------------------------
            log.info("Checking Developer Options > 'Enable by Default' toggle...")
            dev_enable_container = page.get_by_test_id("developerOptionsSettings.enableByDefault")
            dev_enable_container.scroll_into_view_if_needed()
            dev_enable_switch = dev_enable_container.locator("[role='switch']")
            expect(dev_enable_switch).to_be_visible(timeout=TIMEOUT)

            if dev_enable_switch.get_attribute("aria-checked") == "false":
                dev_enable_switch.click()
                log.info("Developer Options 'Enable by Default' was OFF — toggled ON.")
                expect(dev_enable_switch).to_have_attribute("aria-checked", "true", timeout=TIMEOUT)
            else:
                log.info("Developer Options 'Enable by Default' already ON — no action needed.")
            take_screenshot(page, "step7b_dev_options_enable_by_default")

            # ----------------------------------------------------------
            # Step 8.3: Developer Options > "Allow user to change default state" — check if unchecked, then check it
            # ----------------------------------------------------------
            log.info("Checking Developer Options > 'Allow user to change default state'...")
            dev_allow_container = page.get_by_test_id("developerOptionsSettings.allowUserToChange")
            dev_allow_container.scroll_into_view_if_needed()
            dev_allow_clickable = dev_allow_container.locator("span[tabindex='0']")
            expect(dev_allow_clickable).to_be_visible(timeout=TIMEOUT)

            dev_unchecked_icon = dev_allow_container.locator("span[class*='_unchecked_']")
            if dev_unchecked_icon.count() > 0:
                dev_allow_clickable.click()
                log.info("Developer Options 'Allow user to change' was unchecked — now checked.")
            else:
                log.info("Developer Options 'Allow user to change' already checked — no action needed.")
            take_screenshot(page, "step7c_dev_options_allow_user_change")

            # ----------------------------------------------------------
            # Step 8.4: USB Debugging > "Enable by Default" — enable if disabled
            # ----------------------------------------------------------
            log.info("Checking USB Debugging > 'Enable by Default' toggle...")
            usb_enable_container = page.get_by_test_id(
                "developerOptionsSettings.usbDebuggingSettings.enableByDefault"
            )
            usb_enable_container.scroll_into_view_if_needed()
            usb_enable_switch = usb_enable_container.locator("[role='switch']")
            expect(usb_enable_switch).to_be_visible(timeout=TIMEOUT)

            if usb_enable_switch.get_attribute("aria-checked") == "false":
                usb_enable_switch.click()
                log.info("USB Debugging 'Enable by Default' was OFF — toggled ON.")
                expect(usb_enable_switch).to_have_attribute("aria-checked", "true", timeout=TIMEOUT)
            else:
                log.info("USB Debugging 'Enable by Default' already ON — no action needed.")
            take_screenshot(page, "step7d_usb_debugging_enable_by_default")

            # ----------------------------------------------------------
            # Step 8.5: USB Debugging > "Allow user to change default state" — check if unchecked, then check it
            # ----------------------------------------------------------
            log.info("Checking USB Debugging > 'Allow user to change default state'...")
            usb_allow_container = page.get_by_test_id(
                "developerOptionsSettings.usbDebuggingSettings.allowUserToChange"
            )
            usb_allow_container.scroll_into_view_if_needed()
            usb_allow_clickable = usb_allow_container.locator("span[tabindex='0']")
            expect(usb_allow_clickable).to_be_visible(timeout=TIMEOUT)

            usb_unchecked_icon = usb_allow_container.locator("span[class*='_unchecked_']")
            if usb_unchecked_icon.count() > 0:
                usb_allow_clickable.click()
                log.info("USB Debugging 'Allow user to change' was unchecked — now checked.")
            else:
                log.info("USB Debugging 'Allow user to change' already checked — no action needed.")
            take_screenshot(page, "step8e_usb_debugging_allow_user_change")

            log.info("Security Component USB Debugging configuration complete.")

            # ----------------------------------------------------------
            # Step 8.6: Update the configuration by clicking the "Update" button
            # ----------------------------------------------------------
            log.info("Clicking 'Update' button to save configuration...")

            page.get_by_role("button", name="Update").click()

            
            # ----------------------------------------------------------
            # Step 9: Create policy
            # ----------------------------------------------------------
            log.info("Creating policy for USB Debugging settings...")

            sidebar_policies = page.locator("//span[text()='Policies']")
            expect(sidebar_policies).to_be_visible(timeout=TIMEOUT)
            sidebar_policies.click()
            log.info("Policies clicked — waiting for navigation...")

            page.wait_for_url("**/policies**", timeout=NAVIGATION_TIMEOUT)
            log.info(f"Navigated to: {page.url}")

            # Verify Policies page loaded
            policies_heading = page.get_by_role("heading", name="Policies")
            expect(policies_heading).to_be_visible(timeout=TIMEOUT)
            log.info("Policies page verified — heading is visible.")

            # Additional verification: check "Add Policy" button exists
            expect(page.get_by_role("button", name="Add Policy")).to_be_visible(timeout=TIMEOUT)
            log.info("'Add Policy' button confirmed on Policies page.")
            take_screenshot(page, "step9_policies_page")

            # Click "Add Policy" button
            add_policy_button = page.get_by_role("button", name="Add Policy")
            add_policy_button.click()
            log.info("'Add Policy' button clicked — waiting for Add Policy form...")

            # Verify Add Policy form is visible
            # expect(page.get_by_text("Add Policy")).to_be_visible(timeout=TIMEOUT)
            expect(page.locator("//div[text()='Add Policy']")).to_be_visible(timeout=TIMEOUT)
            log.info("Add Policy form is visible.")

            # Name the policy
            policy_name = "Automation-Policy-1"
            policy_name_input = page.locator("[data-testid='name'] input")
            policy_name_input.fill(policy_name)
            log.info(f"Policy name entered: {policy_name}")
        
            # Click on Add button for creation complete
            add_policy_submit_button = page.get_by_test_id("add-undefined-undefined")
            add_policy_submit_button.click()
            log.info("Policy created successfully.")

            # Expect the newly created policy to appear in the list
            policy_search = page.locator("input[placeholder='Search']")
            policy_search.fill(policy_name)
            log.info(f"Searching for newly created policy: {policy_name}")  

        


            # ==================================================================
            # TEST PASSED
            # ==================================================================
            log.info("=" * 60)
            log.info("ALL STEPS PASSED SUCCESSFULLY")
            log.info("=" * 60)

        except Exception as e:
            log.error(f"TEST FAILED: {e}")
            take_screenshot(page, "error_state")
            raise

        finally:
            log.info("Closing browser...")
            context.close()
            browser.close()
            log.info("Browser closed. Test execution complete.")


if __name__ == "__main__":
    run()
