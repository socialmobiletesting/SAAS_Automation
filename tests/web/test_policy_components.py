import allure
import pytest


@allure.feature("Policy Components")
@allure.story("Security Component — Developer Options & USB Debugging")
@pytest.mark.regression
@pytest.mark.web
def test_create_security_component_with_usb_debugging(
    logged_in_page, dashboard_page, management_page, devices_page, policy_components_page
):
    component_name = "Automation-test-1"

    dashboard_page.open_management()
    management_page.verify_loaded()
    management_page.open_feature_phone()
    devices_page.verify_loaded()

    devices_page.open_policy_components()
    policy_components_page.verify_loaded()

    policy_components_page.create_security_component(component_name)
    policy_components_page.open_component_for_configuration(component_name)
    policy_components_page.enable_usb_debugging()
