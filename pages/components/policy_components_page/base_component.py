import re

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import Locator
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import expect

from pages.base_page import log
from pages.components.sidebar_menu import SidebarMenu


class BasePolicyComponentsMixin:
    def _init_base_locators(self, page) -> None:
        self.heading = page.get_by_role("heading", name="Policy Components")
        self.add_component_button = page.get_by_role("button", name="Add Component")
        self.add_component_trigger = page.locator("//span[text()='Add Component']")
        self.add_popup_heading = page.get_by_text("Add Policy Component")
        self.type_dropdown = page.locator("[data-testid='type'] div[class*='dropdown']")
        self.dropdown_security_option = page.locator("//span[text()='Security']")
        self.dropdown_kiosk_option = page.locator("//span[text()='Kiosk']")
        self.name_input = page.locator("[data-testid='name'] input")
        self.submit_button = page.get_by_test_id("add-undefined-undefined")
        self.search_input = page.locator("input[placeholder='Search']")
        self.update_button = page.get_by_role("button", name="Update")
        self.form_error_banner = page.locator("[class*='_errorBanner_']")
        self.confirm_dialog = page.locator("div[class*='_dialog_']")
        self.menu = SidebarMenu(page)

    def verify_loaded(self) -> "BasePolicyComponentsMixin":
        self.expect_visible(self.heading, "Policy Components heading")
        self.expect_visible(self.add_component_button, "Add Component button")
        self.screenshot("policy_components_page")
        return self

    def _create_component(self, type_option_locator, type_label: str, name: str) -> None:
        self.click(self.add_component_trigger, "Add Component trigger")
        self.expect_visible(self.add_popup_heading, "Add Policy Component popup heading")

        self.click(self.type_dropdown, "component type dropdown")
        try:
            type_option_locator.wait_for(state="visible", timeout=5000)
        except PlaywrightTimeoutError as exc:
            raise AssertionError(f"Policy Component type '{type_label}' is not available in the portal.") from exc
        self.click(type_option_locator, f"{type_label} option")

        self.fill(self.name_input, name, "component name")
        self.click(self.submit_button, "Add/submit button")

    def _open_first_component_by_type(self, comp_type: str) -> str:
        """Find the newest component of `comp_type` in the table, open Configure, and return its name."""
        type_rows = self.page.locator(f"//tbody/tr[.//td[normalize-space()='{comp_type}']]")
        if type_rows.count() == 0:
            self.search_security_component_name(comp_type)
            self.page.wait_for_timeout(1000)
        try:
            type_rows.first.wait_for(state="visible", timeout=5000)
        except PlaywrightTimeoutError as exc:
            raise AssertionError(f"No '{comp_type}' component found in Policy Components.") from exc

        first_row = type_rows.first
        name_cell = first_row.locator("td").nth(1)
        component_name = (name_cell.get_attribute("title") or name_cell.inner_text()).strip()
        self.click(first_row.locator("button[title='Configure']"), f"Configure button for '{component_name}'")
        return component_name

    def _click_component_row_button(
        self,
        name: str,
        button_title: str,
        label: str,
        *,
        missing_ok: bool = False,
    ) -> bool:
        """Wait for row `name` (surviving debounced table re-renders) and click its action button."""
        row = self.page.locator(f"//tbody/tr[.//td[@title='{name}']]").first
        try:
            row.wait_for(state="visible", timeout=self.timeout)
        except PlaywrightTimeoutError as exc:
            if missing_ok:
                return False
            raise AssertionError(f"Policy component '{name}' not found in the list.") from exc

        for attempt in range(2):
            try:
                self.click(row.locator(f"button[title='{button_title}']"), f"{label} for '{name}'")
                return True
            except PlaywrightError as exc:
                if attempt == 0 and "not attached to the DOM" in str(exc):
                    self.page.wait_for_timeout(400)
                    row.wait_for(state="visible", timeout=self.timeout)
                    continue
                raise
        return True

    def delete_component(self, name: str) -> None:
        """Delete policy component `name` via confirmation modal."""
        self.search_security_component_name(name)
        if not self._click_component_row_button(name, "Delete", "Delete button", missing_ok=True):
            return
        expect(self.confirm_dialog).to_be_visible(timeout=self.timeout)
        self.confirm_dialog.get_by_placeholder("Enter Confirmation Text").fill(f"Delete {name}")
        self.confirm_dialog.get_by_role("button", name="Delete Policy component").click()
        expect(self.confirm_dialog).to_be_hidden(timeout=self.timeout)

    def search_security_component_name(self, name: str) -> None:
        # self.fill(self.search_input, name, "component search box")
        self.search(name, "component search box")

    def open_component_for_configuration(self, name: str) -> None:
        self._click_component_row_button(name, "Configure", "Configure button")

    def _get_dropdown_options(self, wrapper: Locator, label: str) -> list[str]:
        """Open a custom `_dropdown_` control, read all visible option labels, and close it cleanly."""
        trigger = wrapper.locator("div[class*='_dropdown_']").first
        trigger.scroll_into_view_if_needed()
        self.expect_visible(trigger, f"{label} dropdown")
        trigger.click()
        popover = self.page.locator("div[class*='_dropdownOptions_']").last
        popover.wait_for(state="visible", timeout=self.timeout)
        option_els = popover.locator("div[class*='_option_']")
        count = option_els.count()
        assert count > 0, f"No options found in '{label}' dropdown."
        options = [option_els.nth(i).inner_text().strip() for i in range(count)]
        # Close popover by re-clicking the currently selected option (or trigger)
        selected_opt = popover.locator("div[class*='_selected_']").first
        if selected_opt.count() > 0:
            selected_opt.click()
        else:
            option_els.first.click()
        popover.wait_for(state="hidden", timeout=self.timeout)
        return options

    def _select_custom_dropdown_option(self, wrapper: Locator, label: str, option_text: str) -> str:
        """Open a custom `_dropdown_` control, verify `option_text` is accessible, select it, and verify label."""
        trigger = wrapper.locator("div[class*='_dropdown_']").first
        trigger.scroll_into_view_if_needed()
        trigger.click()
        popover = self.page.locator("div[class*='_dropdownOptions_']").last
        popover.wait_for(state="visible", timeout=self.timeout)
        option_el = popover.locator("div[class*='_option_']").filter(has_text=re.compile(f"^{re.escape(option_text)}$")).first
        self.expect_visible(option_el, f"{label} option '{option_text}'")
        option_el.click()
        popover.wait_for(state="hidden", timeout=self.timeout)
        selected_label = wrapper.locator("span[class*='_selectedLabel_']").first
        expect(selected_label).to_have_text(option_text, timeout=5000)
        log.info("%s -> selected '%s'", label, option_text)
        return option_text
