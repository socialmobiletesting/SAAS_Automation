"""Shared sidebar navigation menu, present on (almost) every screen.

Any Page Object that needs to navigate away via the sidebar composes this
instead of redeclaring the same `//span[text()='...']` locators itself, e.g.:

    class DevicesPage(BasePage):
        def __init__(self, page):
            super().__init__(page)
            self.menu = SidebarMenu(page)

        def open_policies(self) -> None:
            self.menu.open_policies()

The top-level menu (Dashboard, Management, Team, ...) is always visible.
The nested menu (Policy Components, Policies, Groups, Enrollment, Devices)
only appears after "Management" has been opened, and can be dismissed with
`close_nested_menu()`.
"""

from pages.base_page import BasePage


class SidebarMenu(BasePage):
    def __init__(self, page):
        super().__init__(page)

        # Top-level menu
        self.dashboard = page.locator("//span[text()='Dashboard']")
        self.management = page.locator("//span[text()='Management']")
        self.team = page.locator("//span[text()='Team']")
        self.application_repository = page.locator("//span[text()='Application Repository']")
        self.zero_touch = page.locator("//span[text()='Zero Touch']")
        self.billing = page.locator("//span[text()='Billing']")
        self.developers = page.locator("//span[text()='Developers']")

        # Nested menu (Dashboard > Management)
        self.close = page.locator("//span[text()='Close']")
        self.policy_components = page.locator("//span[text()='Policy Components']")
        self.policies = page.locator("//span[text()='Policies']")
        self.groups = page.locator("//span[text()='Groups']")
        self.enrollment = page.locator("//span[text()='Enrollment']")
        self.devices = page.locator("//span[text()='Devices']")

    # -- top-level ----------------------------------------------------------
    def open_dashboard(self) -> None:
        self.click(self.dashboard, "Dashboard menu")
        self.wait_for_url("**/dashboard**")

    def open_management(self) -> None:
        self.click(self.management, "Management menu")
        self.wait_for_url("**/management**")

    def open_team(self) -> None:
        self.click(self.team, "Team menu")

    def open_application_repository(self) -> None:
        self.click(self.application_repository, "Application Repository menu")

    def open_zero_touch(self) -> None:
        self.click(self.zero_touch, "Zero Touch menu")

    def open_billing(self) -> None:
        self.click(self.billing, "Billing menu")

    def open_developers(self) -> None:
        self.click(self.developers, "Developers menu")

    # -- nested (Management) -------------------------------------------------
    def close_nested_menu(self) -> None:
        self.click(self.close, "Close nested menu")

    def open_policy_components(self) -> None:
        self.click(self.policy_components, "Policy Components menu")
        self.wait_for_url("**/components**")

    def open_policies(self) -> None:
        self.page.wait_for_timeout(2000)  # let any save toast/overlay from the previous screen clear
        self.click(self.policies, "Policies menu")
        self.wait_for_url("**/policies**")

    def open_groups(self) -> None:
        self.click(self.groups, "Groups menu")

    def open_enrollment(self) -> None:
        self.click(self.enrollment, "Enrollment menu")

    def open_devices(self) -> None:
        self.click(self.devices, "Devices menu")
        self.wait_for_url("**/devices**")
