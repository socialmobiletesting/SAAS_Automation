import re

from pages.base_page import BasePage
from pages.components.sidebar_menu import SidebarMenu


class DashboardPage(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.welcome_text = page.get_by_text(re.compile(r"^Welcome\b", re.IGNORECASE))
        self.menu = SidebarMenu(page)

    def verify_loaded(self) -> "DashboardPage":
        self.expect_visible(self.welcome_text, "Welcome dashboard text")
        self.screenshot("dashboard_loaded")
        return self

    def open_management(self) -> None:
        self.menu.open_management()

    



