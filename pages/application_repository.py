from pages.base_page import BasePage
from pages.components.sidebar_menu import SidebarMenu


class PolicyComponentsPage(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.heading = page.get_by_role("heading", name="Policy Components")
