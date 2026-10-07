from pages.base_page import BasePage


class ManagementPage(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.device_management_heading = page.get_by_text("Device Management")
        self.feature_phone_card = page.locator("div._deviceCard_a04rw_12").filter(
            has=page.get_by_text("Feature Phone")
        )

    def verify_loaded(self) -> "ManagementPage":
        self.expect_visible(self.device_management_heading, "Device Management heading")
        self.expect_visible(self.feature_phone_card, "Feature Phone card")
        self.screenshot("management_page")
        return self

    def open_feature_phone(self) -> None:
        self.click(self.feature_phone_card, "Feature Phone card")
        self.wait_for_url("**/devices**")
