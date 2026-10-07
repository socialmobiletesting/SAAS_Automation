from pages.base_page import BasePage


class PoliciesPage(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.heading = page.get_by_role("heading", name="Policies")
        self.add_policy_button = page.get_by_role("button", name="Add Policy")
        self.add_popup_heading = page.locator("//div[text()='Add Policy']")
        self.name_input = page.locator("[data-testid='name'] input")
        self.submit_button = page.get_by_test_id("add-undefined-undefined")
        self.search_input = page.locator("input[placeholder='Search']")

    def verify_loaded(self) -> "PoliciesPage":
        self.expect_visible(self.heading, "Policies heading")
        self.expect_visible(self.add_policy_button, "Add Policy button")
        self.screenshot("policies_page")
        return self

    def create_policy(self, name: str) -> None:
        self.click(self.add_policy_button, "Add Policy button")
        self.expect_visible(self.add_popup_heading, "Add Policy popup heading")

        self.fill(self.name_input, name, "policy name")
        self.click(self.submit_button, "Add/submit button")
        self.fill(self.search_input, name, "policy search box")




