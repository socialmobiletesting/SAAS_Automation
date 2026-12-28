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
        self.menu = SidebarMenu(page)
        self.pre_default_component = page.locator("//span[text()='Default']")
        self.update_button = page.get_by_role("button", name="Update")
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
        # self.fill(self.search_input, name, "policy search box")
        self.search(name, "policy search box")

    def open_policy_for_configuration(self, name: str) -> None:
        row = self.page.locator(f"//tr[.//td[@title='{name}']]")
        row.wait_for(timeout=self.timeout)

        if row.count() == 0 or not row.first.is_visible():
            raise AssertionError(f"Policy '{name}' not found in the list.")

        self.click(row.locator("button[title='View Components']"), f"Configure button for '{name}'")

    def attach_custom_component(self, component_name: str, component_type: str) -> None:
        """Attach a custom component to the policy's given type tab (e.g.
        'Security', 'General', 'Application' — whatever tab text the policy
        configuration screen shows)."""
        tabs_header = self.page.locator(f"//div[text()='{component_type}']")
        dropdown_menu = self.page.locator(f"//span[text()='Select {component_type} Component']")

        self.click(tabs_header, f"{component_type} tabs header")
        self.expect_visible(dropdown_menu, f"{component_type} dropdown header")
        self.click(self.pre_default_component, "Select dropdown")
        self.screenshot("policies")

        component_option = self.page.locator(f"//span[text()='{component_name}']")
        self.click(component_option, f"'{component_name}' option")
        self.screenshot("policies")
        self.click(self.update_button, "Update button")