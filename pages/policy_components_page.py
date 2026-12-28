from pages.base_page import BasePage
from pages.components.sidebar_menu import SidebarMenu


class PolicyComponentsPage(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.heading = page.get_by_role("heading", name="Policy Components")
        self.add_component_button = page.get_by_role("button", name="Add Component")
        self.add_component_trigger = page.locator("//span[text()='Add Component']")
        self.add_popup_heading = page.get_by_text("Add Policy Component")
        self.type_dropdown = page.locator("[data-testid='type'] div[class*='dropdown']")
        self.name_input = page.locator("[data-testid='name'] input")
        self.submit_button = page.get_by_test_id("add-undefined-undefined")
        self.search_input = page.locator("input[placeholder='Search']")

        self.developer_options_section = page.locator("//div[text()='Developer Options Settings']")
        self.dev_enable_by_default = page.get_by_test_id("developerOptionsSettings.enableByDefault")
        self.dev_allow_user_to_change = page.get_by_test_id("developerOptionsSettings.allowUserToChange")
        self.usb_enable_by_default = page.get_by_test_id(
            "developerOptionsSettings.usbDebuggingSettings.enableByDefault"
        )
        self.usb_allow_user_to_change = page.get_by_test_id(
            "developerOptionsSettings.usbDebuggingSettings.allowUserToChange"
        )
        self.update_button = page.get_by_role("button", name="Update")
        self.usb_connection_settings = page.get_by_text("USB Connection Settings", exact=True)
        self.usb_connection_enable_by_default = page.get_by_test_id("usbConnectionSettings.enableByDefault")
        self.usb_connection_allow_user_to_change = page.get_by_test_id("usbConnectionSettings.allowUserToChange") 

        self.menu = SidebarMenu(page)

    def verify_loaded(self) -> "PolicyComponentsPage":
        self.expect_visible(self.heading, "Policy Components heading")
        self.expect_visible(self.add_component_button, "Add Component button")
        self.screenshot("policy_components_page")
        return self

    def create_component(self, name: str, component_type: str) -> None:
        """Create a Policy Component of the given type (e.g. 'Security',
        'General', 'Application' — whatever option text the 'type' dropdown
        shows), with the given name."""
        self.click(self.add_component_trigger, "Add Component trigger")
        self.expect_visible(self.add_popup_heading, "Add Policy Component popup heading")

        self.click(self.type_dropdown, "component type dropdown")
        dropdown_type_option = self.page.locator(f"//span[text()='{component_type}']")
        self.click(dropdown_type_option, f"{component_type} option")

        self.fill(self.name_input, name, "component name")
        self.click(self.submit_button, "Add/submit button")
        # self.fill(self.search_input, name, "component search box")

    def search_component_name(self, name: str) -> None:
        # self.fill(self.search_input, name, "component search box")
        self.search(name, "component search box")

    def open_component_for_configuration(self, name: str) -> None:
        row = self.page.locator(f"//tr[.//td[@title='{name}']]")
        row.wait_for(timeout=self.timeout)

        if row.count() == 0 or not row.first.is_visible():
            raise AssertionError(f"Component '{name}' not found in the list.")

        self.click(row.locator("button[title='Configure']"), f"Configure button for '{name}'")


#-------Security component configs------------------------------------------------------------------

    def enable_usb_debugging(self) -> None:
        """Enable Developer Options + USB Debugging, both 'enable by default'
        and 'allow user to change', then save. Idempotent — safe to re-run
        against a component that already has these settings on."""
        self.expect_visible(self.developer_options_section, "Developer Options Settings section")
        self.screenshot("developer_options_visible")

        self.toggle_switch_on(self.dev_enable_by_default, "Developer Options 'Enable by Default'")
        self.screenshot("dev_options_enable_by_default")

        self.check_if_unchecked(self.dev_allow_user_to_change, "Developer Options 'Allow user to change'")
        self.screenshot("dev_options_allow_user_change")

        self.toggle_switch_on(self.usb_enable_by_default, "USB Debugging 'Enable by Default'")
        self.screenshot("usb_debugging_enable_by_default")

        self.check_if_unchecked(self.usb_allow_user_to_change, "USB Debugging 'Allow user to change'")
        self.screenshot("usb_debugging_allow_user_change")

        self.expect_visible(self.usb_connection_settings, "USB Connection Settings")
        self.toggle_switch_off(self.usb_connection_enable_by_default, "USB Connection Settings disabled")
        self.uncheck_if_checked(self.usb_connection_allow_user_to_change, "USB Connection Settings change allowed")


        self.click(self.update_button, "Update button")

    # def disable_usb_connection_settings(self) -> None:
    #     self.expect_visible(self.usb_connection_settings, "USB Connection Settings")
    #     self.toggle_switch_off(self.usb_connection_settings, "USB Connection Settings disabled")
    #     self.uncheck_if_checked(self.usb_connection_enable_by_default, "USB Connection Settings change allowed")
   
   