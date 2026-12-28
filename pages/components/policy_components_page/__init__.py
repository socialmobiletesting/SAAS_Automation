from pages.base_page import BasePage
from pages.components.policy_components_page.applications_component import ApplicationsComponentMixin
from pages.components.policy_components_page.base_component import BasePolicyComponentsMixin
from pages.components.policy_components_page.general_component import GeneralComponentMixin
from pages.components.policy_components_page.kiosk_component import KioskComponentMixin
from pages.components.policy_components_page.security_component import SecurityComponentMixin


class PolicyComponentsPage(
    KioskComponentMixin,
    GeneralComponentMixin,
    SecurityComponentMixin,
    ApplicationsComponentMixin,
    BasePolicyComponentsMixin,
    BasePage,
):
    def __init__(self, page):
        super().__init__(page)
        self._init_base_locators(page)
        self._init_security_locators(page)
        self._init_kiosk_locators(page)
        self._init_general_locators(page)
        self._init_applications_locators(page)


__all__ = [
    "PolicyComponentsPage",
    "BasePolicyComponentsMixin",
    "KioskComponentMixin",
    "GeneralComponentMixin",
    "SecurityComponentMixin",
    "ApplicationsComponentMixin",
]
