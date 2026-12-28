"""Reusable multi-step web navigation flows, shared across test files.

Each function builds the Page Objects it needs directly from `page`, instead
of receiving them pre-built as arguments — so a test only has to request
`page`/`logged_in_page` to reach a given screen, not a fixture for every
intermediate page along the way. Call these directly from a test body so the
test still reads top-to-bottom as a plain sequence of steps.
"""

from pages.dashboard_page import DashboardPage
from pages.devices_page import DevicesPage
from pages.management_page import ManagementPage
from pages.policy_components_page import PolicyComponentsPage
from pages.policies_page import PoliciesPage
from pages.components.sidebar_menu import SidebarMenu


def navigate_to_feature_phone_devices(page) -> DevicesPage:
    """Dashboard -> Management -> Feature Phone -> Devices.

    Shared by every regression test that needs to reach the Devices page
    before doing something policy/component specific. Returns the verified
    DevicesPage so the caller can continue the chain (e.g. open Policies or
    Policy Components) without re-navigating.
    """
    DashboardPage(page).open_management()

    management_page = ManagementPage(page)
    management_page.verify_loaded()
    management_page.open_feature_phone()

    devices_page = DevicesPage(page)
    devices_page.verify_loaded()
    return devices_page


def create_and_open_component(page, name: str, component_type: str) -> PolicyComponentsPage:
    """Devices -> Policy Components -> create a component of the given type
    (e.g. "Security", "General", "Application") -> open it for configuration.

    Requires the Devices page to already be open (i.e. call
    `navigate_to_feature_phone_devices` first). Shared by the policy-component
    regression test and the web-to-mobile e2e test. Returns the verified
    PolicyComponentsPage, positioned on the component's configuration screen.
    """
    # devices_page = DevicesPage(page)
    # devices_page.open_policy_components()

    side_bar_menu = SidebarMenu(page)
    side_bar_menu.open_policy_components()

    policy_components_page = PolicyComponentsPage(page)
    policy_components_page.verify_loaded()
    policy_components_page.create_component(name, component_type)
    policy_components_page.open_component_for_configuration(name)
    # policy_components_page.enable_usb_debugging()
    return policy_components_page

def create_policy_and_assign_component(page, policy_name: str, component_name: str, component_type: str) -> PoliciesPage:
    # devices_page = DevicesPage(page)
    # devices_page.open_policies()

    side_bar_menu = SidebarMenu(page)
    side_bar_menu.open_policies()

    policies_page = PoliciesPage(page)
    policies_page.verify_loaded()
    policies_page.create_policy(policy_name)
    policies_page.open_policy_for_configuration(policy_name)
    policies_page.attach_custom_component(component_name, component_type)
    return policies_page

def navigate_devices_dashboard_search_serial_number(page, device_serial_number: str, policy_name: str) -> DevicesPage:
    side_bar_menu = SidebarMenu(page)
    side_bar_menu.open_devices()

    device_page = DevicesPage(page)
    device_page.verify_loaded()
    device_page.search(device_serial_number, "device dashboard search box")
    device_page.verify_device_search_result(device_serial_number)
    device_page.change_device_policy(device_serial_number, policy_name=policy_name)
    return device_page

def add_application_in_repo(page):
    side_bar_menu = SidebarMenu(page)
    side_bar_menu.close_nested_menu()

    side_bar_menu.open_application_repository()






