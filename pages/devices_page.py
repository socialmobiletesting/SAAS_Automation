from pages.base_page import BasePage
from pages.components.sidebar_menu import SidebarMenu


class DevicesPage(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.devices_heading = page.get_by_role("heading", name="Devices")
        self.imei_column = page.get_by_text("IMEI")
        self.menu = SidebarMenu(page)

    def verify_loaded(self) -> "DevicesPage":
        self.expect_visible(self.devices_heading, "Devices heading")
        self.expect_visible(self.imei_column, "IMEI column")
        self.screenshot("devices_page")
        return self

    def open_policy_components(self) -> None:
        self.menu.open_policy_components()

    def open_policies(self) -> None:
        self.menu.open_policies()
