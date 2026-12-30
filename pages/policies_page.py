from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import expect

from pages.base_page import BasePage, log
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
        self.tabs_header_general = page.locator("//div[normalize-space()='General']")
        self.dropdown_menu_general = page.locator("//span[contains(text(),'Select General Component')]")
        self.general_component_dropdown = page.locator(
            "//span[contains(text(),'Select General Component')]/following-sibling::div[contains(@class,'dropdown')][1]"
        )
        self.tabs_header_security = page.locator("//div[text()='Security']")
        self.tabs_header_applications = page.locator("//div[normalize-space()='Applications']")
        self.edit_component_link = page.get_by_text("Edit Component", exact=False).first
        self.dropdown_menu_security = page.locator("//span[text()='Select Security Component']")
        self.security_component_dropdown = page.locator(
            "//span[contains(text(),'Select Security Component')]/following-sibling::div[contains(@class,'dropdown')][1]"
        )
        self.tabs_header_kiosk = page.locator("//div[text()='Kiosk']")
        self.dropdown_menu_kiosk = page.locator("//span[contains(text(),'Select Kiosk Component')]")
        self.kiosk_component_dropdown = page.locator(
            "//span[contains(text(),'Select Kiosk Component')]/following-sibling::div[contains(@class,'dropdown')][1]"
        )
        self.pre_default_component = page.locator("//span[text()='Default']")
        self.update_button = page.get_by_role("button", name="Update")
        self.confirm_dialog = page.locator("div[class*='_dialog_']")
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

    def attach_custom_security_component(self, component_name: str) -> None:
        self.click(self.tabs_header_security, "Security tabs header")
        self.expect_visible(self.dropdown_menu_security, "Security dropdown header")
        self.click(self.pre_default_component, "Select dropdown")
        self.screenshot("policies")

        component_option = self.page.locator(f"//span[text()='{component_name}']")
        self.click(component_option, f"'{component_name}' option")
        self.screenshot("policies")
        self.click(self.update_button, "Update button")

    def _attach_component_in_tab(
        self,
        tab_header,
        dropdown_menu_header,
        dropdown,
        component_name: str,
        tab_label: str,
        screenshot_name: str,
    ) -> None:
        """Open `tab_label` tab in Policy configuration, attach `component_name` if needed, and save."""
        try:
            tab_header.wait_for(state="visible", timeout=self.timeout)
        except PlaywrightTimeoutError as exc:
            raise AssertionError(f"{tab_label} tab is not available on Policy configuration.") from exc
        self.click(tab_header, f"{tab_label} tabs header")
        self.expect_visible(dropdown_menu_header, f"{tab_label} dropdown header")
        if component_name not in dropdown.inner_text().strip():
            self.click(dropdown, f"Select {tab_label} Component dropdown")

            component_option = self.page.locator(f"//span[normalize-space()='{component_name}']").last
            try:
                component_option.wait_for(state="visible", timeout=5000)
            except PlaywrightTimeoutError as exc:
                raise AssertionError(
                    f"{tab_label} component '{component_name}' not found in Policy {tab_label} dropdown."
                ) from exc
            self.click(component_option, f"'{component_name}' {tab_label} option")
        expect(dropdown).to_contain_text(component_name, timeout=5000)
        self.screenshot(screenshot_name)
        if self.update_button.is_enabled():
            self.click(self.update_button, "Update button")
            self.expect_visible(self.heading, "Policies heading after Update")
        else:
            self.menu.open_policies()
            self.expect_visible(self.heading, "Policies heading (no changes needed)")

    def attach_custom_kiosk_component(self, component_name: str) -> None:
        """Select the Kiosk tab in Policy configuration, attach `component_name`, and save."""
        self._attach_component_in_tab(
            self.tabs_header_kiosk,
            self.dropdown_menu_kiosk,
            self.kiosk_component_dropdown,
            component_name,
            "Kiosk",
            "policy_kiosk_attached",
        )

    def ensure_general_component_attached(self, policy_name: str, component_name: str) -> str:
        """Open `policy_name`, ensure `component_name` is attached on General tab, save if changed, and return Web Policy Version."""
        self.search_policy(policy_name)
        self.open_policy_for_configuration(policy_name)
        self._attach_component_in_tab(
            self.tabs_header_general,
            self.dropdown_menu_general,
            self.general_component_dropdown,
            component_name,
            "General",
            "policy_general_attached",
        )
        return self.get_policy_version(policy_name)

    def ensure_security_component_attached(self, policy_name: str, component_name: str) -> str:
        """Open `policy_name`, ensure `component_name` is attached on Security tab, save if changed, and return Web Policy Version."""
        self.search_policy(policy_name)
        self.open_policy_for_configuration(policy_name)
        self._attach_component_in_tab(
            self.tabs_header_security,
            self.dropdown_menu_security,
            self.security_component_dropdown,
            component_name,
            "Security",
            "policy_security_attached",
        )
        return self.get_policy_version(policy_name)

    def refresh_policy_version(self, policy_name: str, kiosk_component_name: str | None = None) -> None:
        """Open `policy_name` in Policies, ensure `kiosk_component_name` (if given), and click Update to push new version."""
        self.search_policy(policy_name)
        self.open_policy_for_configuration(policy_name)
        if kiosk_component_name:
            self.attach_custom_kiosk_component(kiosk_component_name)
            return
        self.screenshot("policy_before_version_update")
        self.click(self.update_button, "Update button")
        self.expect_visible(self.heading, "Policies heading after Update")

    def verify_kiosk_component_attached(self, policy_name: str, component_name: str) -> None:
        """Re-open `policy_name`, open Kiosk tab, and assert `component_name` is attached."""
        self.search_policy(policy_name)
        self.open_policy_for_configuration(policy_name)
        self.click(self.tabs_header_kiosk, "Kiosk tabs header")
        self.expect_visible(self.dropdown_menu_kiosk, "Kiosk dropdown header")
        try:
            expect(self.kiosk_component_dropdown).to_contain_text(component_name, timeout=5000)
        except AssertionError as exc:
            selected = self.kiosk_component_dropdown.inner_text().strip()
            raise AssertionError(
                f"Expected Kiosk component '{component_name}' attached to policy '{policy_name}', got {selected!r}"
            ) from exc

    def get_policy_version(self, policy_name: str) -> str:
        """Search `policy_name` in Policies table and return its Version column value (th:nth-child(3))."""
        self.search_policy(policy_name)
        row = self.page.locator(f"//tbody/tr[.//td[@title='{policy_name}']]").first
        try:
            row.wait_for(state="visible", timeout=self.timeout)
        except PlaywrightTimeoutError as exc:
            raise AssertionError(f"Policy '{policy_name}' not found in Policies table.") from exc

        version_col_idx = 2  # Default 3rd column (table > thead > tr > th:nth-child(3))
        headers = self.page.locator("div[class*='_tableHolder_'] table thead tr th")
        for idx in range(headers.count()):
            if "version" in headers.nth(idx).inner_text().strip().lower():
                version_col_idx = idx
                break

        version_cell = row.locator("td").nth(version_col_idx)
        self.expect_visible(version_cell, f"Version cell for policy '{policy_name}'")
        version_text = version_cell.inner_text().strip()
        assert version_text, f"Version cell is empty for policy '{policy_name}'."
        log.info(f"Web Policy '{policy_name}' table Version: {version_text!r}")
        self.screenshot("policy_version_checked")
        return version_text

    def delete_policy(self, name: str) -> None:
        """Delete policy `name` via confirmation modal."""
        self.search_policy(name)
        row = self.page.locator(f"//tr[.//td[@title='{name}']]")
        try:
            row.first.wait_for(state="visible", timeout=5000)
        except PlaywrightTimeoutError:
            return
        self.click(row.first.locator("button[title='Delete']"), f"Delete button for '{name}'")
        expect(self.confirm_dialog).to_be_visible(timeout=self.timeout)
        confirm_input = self.confirm_dialog.get_by_placeholder("Enter Confirmation Text")
        if confirm_input.count() > 0:
            confirm_input.fill(f"Delete {name}")
        self.confirm_dialog.locator("button").last.click()
        expect(self.confirm_dialog).to_be_hidden(timeout=self.timeout)

    def open_policy_tab_edit_component(self, policy_name: str, tab_name: str) -> None:
        """Open `policy_name` in Policies, switch to `tab_name`, and click `Edit Component`."""
        self.search_policy(policy_name)
        self.open_policy_for_configuration(policy_name)
        tab = self.page.locator(f"//div[normalize-space()='{tab_name}']").first
        self.expect_visible(tab, f"Policy '{tab_name}' tab")
        self.click(tab, f"Policy '{tab_name}' tab")
        self.expect_visible(self.edit_component_link, f"Edit Component link on '{tab_name}' tab")
        self.click(self.edit_component_link, f"Edit Component link on '{tab_name}' tab")

    def verify_policy_security_safeguard_applied(
        self,
        policy_name: str,
        security_component_name: str | None = None,
    ) -> None:
        """Open `policy_name` -> Security tab, attach `security_component_name` if needed, Update if enabled, and verify Safe Guard preview."""
        self.search_policy(policy_name)
        self.open_policy_for_configuration(policy_name)
        self.click(self.tabs_header_security, "Security tabs header")
        self.expect_visible(self.dropdown_menu_security, "Security dropdown header")

        if security_component_name:
            selected = self.security_component_dropdown.inner_text().strip()
            if security_component_name not in selected:
                self.click(self.security_component_dropdown, "Select Security Component dropdown")
                option = self.page.locator(f"//span[normalize-space()='{security_component_name}']").last
                option.wait_for(state="visible", timeout=5000)
                self.click(option, f"'{security_component_name}' Security option")
                expect(self.security_component_dropdown).to_contain_text(security_component_name, timeout=5000)

        self.expect_visible(self.page.get_by_text("Safe Guard Settings", exact=True), "Safe Guard Settings preview")
        if self.update_button.is_enabled():
            self.click(self.update_button, "Policy Update button")
            self.expect_visible(self.heading, "Policies heading after Update")
            self.search_policy(policy_name)
            self.open_policy_for_configuration(policy_name)
            self.click(self.tabs_header_security, "Security tabs header")
            self.expect_visible(self.page.get_by_text("Safe Guard Settings", exact=True), "Safe Guard Settings preview")

        self.screenshot("policy_security_safeguard_applied")

    def verify_policy_locked_stealth_and_safeguard_viewable(
        self,
        policy_name: str,
        security_component_name: str | None = None,
    ) -> list[str]:
        """Open `policy_name`, check all component tabs, and verify Safe Guard + Locked Stealth Mode settings are viewable."""
        self.verify_policy_security_safeguard_applied(policy_name, security_component_name)

        verified_tabs: list[str] = []
        for tab_name in ("General", "Network", "Applications", "Security", "Kiosk", "Advanced"):
            tab = self.page.locator(f"//div[normalize-space()='{tab_name}']").first
            self.expect_visible(tab, f"Policy '{tab_name}' tab")
            self.click(tab, f"Policy '{tab_name}' tab")
            verified_tabs.append(tab_name)

        self.click(self.tabs_header_security, "Security tabs header")
        self.expect_visible(self.page.get_by_text("Safe Guard Settings", exact=True), "Safe Guard Settings preview")
        self.expect_visible(self.page.get_by_text("Stealth Mode", exact=True), "Stealth Mode preview")
        expect(self.page.get_by_role("switch", name="Enable Safe Guard by Default")).to_have_attribute(
            "aria-checked", "true", timeout=5000
        )
        expect(self.page.get_by_role("switch", name="Enable Stealth Mode by Default")).to_have_attribute(
            "aria-checked", "true", timeout=5000
        )
        expect(self.page.get_by_role("switch", name="Lock Stealth Mode")).to_have_attribute(
            "aria-checked", "true", timeout=5000
        )
        for label in ("Media Volume:", "Alarm Volume:", "Ring Volume:", "Notification Volume:", "Brightness Level:"):
            self.expect_visible(self.page.get_by_text(label, exact=False).first, f"Stealth Mode preview '{label}'")

        self.screenshot("policy_locked_stealth_and_safeguard_viewable")
        return verified_tabs