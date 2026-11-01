from pages.base_page import BasePage
from pages.components.sidebar_menu import SidebarMenu


class DevicesPage(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.devices_heading = page.get_by_role("heading", name="Devices")
        self.imei_column = page.get_by_text("IMEI")
        self.menu = SidebarMenu(page)
        self.tabs_header_change_policy = page.locator("//div[contains(@class,'title') and normalize-space()='Change policy']")
        self.dropdown_menu_change_policy = page.locator("//span[normalize-space(text())='Policy']/following-sibling::div[contains(@class,'dropdown')][1]")

    def verify_loaded(self) -> "DevicesPage":
        self.expect_visible(self.devices_heading, "Devices heading")
        self.expect_visible(self.imei_column, "IMEI column")
        self.screenshot("devices_page")
        return self

    def open_policy_components(self) -> None:
        self.menu.open_policy_components()

    def open_policies(self) -> None:
        self.menu.open_policies()

    def search(self, value, description = "search box"):
        return super().search(value, description)

    def verify_device_search_result(self, device_serial_number: str) -> None:
        row = self.page.locator(f"//tr[.//td[@title='{device_serial_number}']]")
        row.wait_for(timeout=self.timeout)

        if row.count() == 0 or not row.first.is_visible():
            raise AssertionError(f"Device '{device_serial_number}' not found in the list.")

    # def verify_and_assign_device_policy(self, policy_name: str) -> None:
    #     row = self.page.locator(f"//tr[.//td[@title='{policy_name}']]")
    #     row.wait_for(timeout=self.timeout)

        # if row.count() == 0 or not row.first.is_visible():
        #     raise AssertionError(f"Device '{policy_name}' not found in the list.")

    def change_device_policy(self, device_serial_number, policy_name: str) -> None:
        row = self.page.locator(f"//tr[.//td[@title='{device_serial_number}']]//button[@title='Change Policy']")
        row.wait_for(timeout=self.timeout)

        row.click()

        self.expect_visible(self.tabs_header_change_policy, "Change policy tabs header")
        self.click(self.dropdown_menu_change_policy, "Select dropdown")
        self.screenshot("policies list")

        print(f"policy_name: {policy_name!r}")
        selected_policy = self.page.locator(f"//span[normalize-space()='{policy_name}']")
        print(f"selected_policy count: {selected_policy.count()}")

        self.click(selected_policy, f"'{selected_policy}' from the policy dropdown")
        self.click(self.update_button, "Update button")
