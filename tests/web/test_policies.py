import allure
import pytest


@allure.feature("Policies")
@allure.story("Create Policy")
@pytest.mark.regression
@pytest.mark.web
def test_create_policy(logged_in_page, dashboard_page, management_page, devices_page, policies_page):
    policy_name = "Automation-Policy-1"

    dashboard_page.open_management()
    management_page.verify_loaded()
    management_page.open_feature_phone()
    devices_page.verify_loaded()

    devices_page.open_policies()
    policies_page.verify_loaded()
    policies_page.create_policy(policy_name)
