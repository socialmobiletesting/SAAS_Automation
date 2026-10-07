from pages.base_page import BasePage


class DashboardPage(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.welcome_text = page.get_by_text("Welcome Avisek")
        self.management_nav = page.get_by_text("Management", exact=True)

    def verify_loaded(self) -> "DashboardPage":
        self.expect_visible(self.welcome_text, "Welcome Avisek dashboard text")
        self.screenshot("dashboard_loaded")
        return self

    def open_management(self) -> None:
        self.click(self.management_nav, "Management sidebar link")
        self.wait_for_url("**/management**")
