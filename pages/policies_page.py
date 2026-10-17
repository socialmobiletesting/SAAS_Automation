from pages.base_page import BasePage
from pages.components.sidebar_menu import SidebarMenu


class PoliciesPage(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.heading = page.get_by_role("heading", name="Policies")
        self.add_policy_button = page.get_by_role("button", name="Add Policy")
        self.add_popup_heading = page.locator("//div[text()='Add Policy']")
        self.name_input = page.locator("[data-testid='name'] input")
        self.submit_button = page.get_by_test_id("add-undefined-undefined")
        self.search_input = page.locator("input[placeholder='Search']")
        self.menu = SidebarMenu(page)
        self.tabs_header_security = page.locator("//div[text()='Security']")
        self.dropdown_menu_security = page.locator("//span[text()='Select Security Component']")
        self.pre_default_component = page.locator("//span[text()='Default']")
        # self.dropdown_table_search = page.locator("//input[@placeholder='Search']") # Bug: Not working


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
        # self.fill(self.search_input, name, "policy search box")

    def search_policy(self, name: str) -> None:
        self.fill(self.search_input, name, "policy search box")

    def open_policy_for_configuration(self, name: str) -> None:
        row = self.page.locator(f"//tr[.//td[@title='{name}']]")
        row.wait_for(timeout=self.timeout)

        if row.count() == 0 or not row.first.is_visible():
            raise AssertionError(f"Policy '{name}' not found in the list.")

        self.click(row.locator("button[title='View Components']"), f"Configure button for '{name}'")

    def attach_custom_security_component(self) -> None:
        self.click(self.tabs_header_security, "Security tabs header")
        self.expect_visible(self.dropdown_menu_security, "Security dropdown header")
        self.click(self.pre_default_component, "Select dropdown")
        


    # def search_and_select_component(
    #     page: Page,
    #     component_name: str
    # ) -> None:

    #     dropdown = page.locator(
    #         "div[class*='_dropdownOptions_']:visible"
    #     )

    #     expect(dropdown).to_be_visible()

    #     search_box = dropdown.get_by_placeholder("Search")
    #     search_box.fill(component_name)

    #     option_rows = dropdown.locator(
    #         ":scope > div[class*='_option_']"
    #     )

    #     component_found = False

    #     for index in range(option_rows.count()):

    #         current_row = option_rows.nth(index)
    #         current_name = current_row.inner_text().strip()

    #         if current_name.casefold() == component_name.strip().casefold():
    #             current_row.click()
    #             component_found = True
    #             break

    #     if not component_found:
    #         raise AssertionError(
    #             f"Component '{component_name}' is not available "
    #             "in the component dropdown."
    #         )



