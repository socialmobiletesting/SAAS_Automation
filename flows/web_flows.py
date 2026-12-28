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
from pages.components.policy_components_page import PolicyComponentsPage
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


def _create_and_open_component(page, component_type: str, name: str) -> PolicyComponentsPage:
    """Open Policy Components, create a component of `component_type`, and open Configure."""
    SidebarMenu(page).open_policy_components()

    policy_components_page = PolicyComponentsPage(page)
    policy_components_page.verify_loaded()
    if component_type == "Kiosk":
        policy_components_page.create_kiosk_component(name)
    else:
        policy_components_page.create_security_component(name)
    policy_components_page.open_component_for_configuration(name)
    return policy_components_page


def create_and_open_security_component(page, name: str) -> PolicyComponentsPage:
    """Devices -> Policy Components -> create a Security component -> open it
    for configuration.

    Requires the Devices page to already be open (i.e. call
    `navigate_to_feature_phone_devices` first). Shared by the policy-component
    regression test and the web-to-mobile e2e test. Returns the verified
    PolicyComponentsPage, positioned on the component's configuration screen.
    """
    return _create_and_open_component(page, "Security", name)


def create_and_open_kiosk_component(page, name: str) -> PolicyComponentsPage:
    """Devices -> Policy Components -> create a Kiosk component -> open it for configuration."""
    return _create_and_open_component(page, "Kiosk", name)


def create_policy_and_assign_security_component(page, policy_name: str, component_name: str) -> PoliciesPage:
    # devices_page = DevicesPage(page)
    # devices_page.open_policies()

    side_bar_menu = SidebarMenu(page)
    side_bar_menu.open_policies()

    policies_page = PoliciesPage(page)
    policies_page.verify_loaded()
    policies_page.create_policy(policy_name)
    policies_page.open_policy_for_configuration(policy_name)
    policies_page.attach_custom_security_component(component_name)
    return policies_page


def create_policy_and_assign_kiosk_component(page, policy_name: str, component_name: str) -> PoliciesPage:
    """Policies -> create a Policy -> attach Kiosk component `component_name` -> save."""
    SidebarMenu(page).open_policies()

    policies_page = PoliciesPage(page)
    policies_page.verify_loaded()
    policies_page.create_policy(policy_name)
    policies_page.open_policy_for_configuration(policy_name)
    policies_page.attach_custom_kiosk_component(component_name)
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


def open_policy_applications_for_edit(
    page,
    policy_name: str = "dev",
    app_component: str | None = None,
) -> PolicyComponentsPage:
    """Open `policy_name` -> `Applications` -> `Edit Component`, or configure `app_component` directly."""
    navigate_to_feature_phone_devices(page)
    sidebar = SidebarMenu(page)
    components_page = PolicyComponentsPage(page)
    if app_component:
        sidebar.open_policy_components()
        components_page.verify_loaded()
        components_page.open_component_for_configuration(app_component)
    else:
        sidebar.open_policies()
        policies_page = PoliciesPage(page).verify_loaded()
        policies_page.open_policy_tab_edit_component(policy_name, "Applications")
    return components_page







