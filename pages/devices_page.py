from pages.base_page import BasePage


class DevicesPage(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.devices_heading = page.get_by_role("heading", name="Devices")
        self.imei_column = page.get_by_text("IMEI")
        self.policy_components_nav = page.locator("//span[text()='Policy Components']")
        self.policies_nav = page.locator("//span[text()='Policies']")

    def verify_loaded(self) -> "DevicesPage":
        self.expect_visible(self.devices_heading, "Devices heading")
        self.expect_visible(self.imei_column, "IMEI column")
        self.screenshot("devices_page")
        return self

    def open_policy_components(self) -> None:
        self.click(self.policy_components_nav, "Policy Components sidebar link")
        self.wait_for_url("**/components**")

    def open_policies(self) -> None:
        self.click(self.policies_nav, "Policies sidebar link")
        self.wait_for_url("**/policies**")
