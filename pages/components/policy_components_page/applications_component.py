import os
import re

from playwright.sync_api import expect

from config import settings


class ApplicationsComponentMixin:
    @staticmethod
    def _resolve_app_target(app_package: str | None = None, app_label: str | None = None) -> tuple[str, str]:
        pkg = (
            (app_package or "").strip()
            or os.getenv("SAFEGUARD_APP_PACKAGE", "").strip()
            or settings.test_data.safeguard_app_package
        )
        label = (
            (app_label or "").strip()
            or os.getenv("SAFEGUARD_APP_NAME", "").strip()
            or settings.test_data.safeguard_app_name
        )
        assert pkg and label, "Set SAFEGUARD_APP_PACKAGE and SAFEGUARD_APP_NAME in .env."
        return pkg, label

    def _init_applications_locators(self, page) -> None:
        # Applications (Application component) locators
        self.applications_accordion_header = page.locator("div[class*='_header_']:has-text('Applications (')").first
        self.applications_table_wrapper = page.locator("div[class*='_applications_']").first
        self.applications_table_search = self.applications_table_wrapper.locator("input[placeholder='Search']")

    def _expand_and_locate_app_safeguard(
        self,
        app_package: str | None = None,
        app_label: str | None = None,
    ):
        """Expand Applications accordion, locate `app_package` / `app_label` (or fail), expand its row, and return the Enable Safe Guard checkbox."""
        app_package, app_label = self._resolve_app_target(app_package, app_label)
        if not self.applications_table_wrapper.is_visible():
            self.expect_visible(self.applications_accordion_header, "Applications accordion header")
            self.click(self.applications_accordion_header, "Applications accordion header")
            self.expect_visible(self.applications_table_wrapper, "Applications table")

        self.expect_visible(self.applications_table_search, "Applications table search input")
        row = self.applications_table_wrapper.locator(f"table tbody tr:has-text('{app_package}')").first
        for query in (app_package, app_label):
            self.fill(self.applications_table_search, query, f"Applications search ({query})")
            self.page.wait_for_timeout(500)
            row = self.applications_table_wrapper.locator(f"table tbody tr:has-text('{app_package}')").first
            if row.count() > 0 and row.is_visible():
                break
            row = self.applications_table_wrapper.locator(f"table tbody tr:has-text('{app_label}')").first
            if row.count() > 0 and row.is_visible():
                break

        if row.count() == 0 or not row.is_visible():
            raise AssertionError(
                f"Application '{app_label}' ({app_package}) not found in Applications table."
            )

        safeguard_checkbox = self.applications_table_wrapper.locator("[data-testid$='.enableSafeGuard']").first
        if safeguard_checkbox.count() == 0 or not safeguard_checkbox.is_visible():
            self.click(row.locator("td").first, f"Expand row for {app_label} ({app_package})")
            self.expect_visible(safeguard_checkbox, f"{app_label} 'Enable Safe Guard' checkbox")
        return safeguard_checkbox

    def enable_application_safeguard(
        self,
        app_package: str | None = None,
        app_label: str | None = None,
    ) -> str:
        """On the currently open Applications component edit page, enable Safe Guard for `app_package`, Update, and verify persistence."""
        app_package, app_label = self._resolve_app_target(app_package, app_label)
        comp_name = self.page.locator("h1").first.inner_text().strip()
        safeguard_checkbox = self._expand_and_locate_app_safeguard(app_package=app_package, app_label=app_label)
        self.check_if_unchecked(safeguard_checkbox, f"{app_label} ({app_package}) 'Enable Safe Guard'")
        expect(safeguard_checkbox.locator("span[class*='_checked_']")).to_have_count(1, timeout=5000)

        self.screenshot("app_safeguard_enabled")
        self.click(self.update_button, "Update button")
        self.page.wait_for_timeout(1000)
        if self.form_error_banner.count() > 0 and self.form_error_banner.first.is_visible():
            raise AssertionError(
                f"Failed to save Applications component '{comp_name}': {self.form_error_banner.first.inner_text()}"
            )
        self.expect_visible(self.heading, "Policy Components heading after Update")

        self.search_security_component_name(comp_name)
        self.open_component_for_configuration(comp_name)
        persisted_checkbox = self._expand_and_locate_app_safeguard(app_package=app_package, app_label=app_label)
        expect(persisted_checkbox.locator("span[class*='_checked_']")).to_have_count(1, timeout=5000)
        self.screenshot("app_safeguard_persisted")
        return comp_name

    def verify_applications_listed_with_page_size(
        self,
        expected_apps: list[str] | None = None,
        page_size: str = "200",
    ) -> tuple[str, dict[str, str], int]:
        """Expand Applications accordion, set Page Size to `page_size` (200), and verify `expected_apps` appear."""
        targets = expected_apps or list(settings.test_data.kiosk_whitelisted_apps)
        assert targets, "Set KIOSK_WHITELISTED_APPS in .env."
        comp_name = self.page.locator("h1").first.inner_text().strip()
        if not self.applications_table_wrapper.is_visible():
            self.expect_visible(self.applications_accordion_header, "Applications accordion header")
            self.click(self.applications_accordion_header, "Applications accordion header")
            self.expect_visible(self.applications_table_wrapper, "Applications table")

        page_size_trigger = self.applications_table_wrapper.locator(
            "div[class*='_columnsSelectAndPagination_'] span[class*='_selectedLabel_']"
        ).first
        self.expect_visible(page_size_trigger, "Applications table Page Size dropdown")
        if page_size_trigger.is_visible():
            self.click(page_size_trigger, f"Applications Page Size dropdown (set {page_size})")
            option = self.page.locator(
                f"//span[normalize-space()='{page_size}'] | //div[normalize-space()='{page_size}']"
            ).last
            option.wait_for(state="visible", timeout=5000)
            self.click(option, f"Applications Page Size '{page_size}'")
            self.page.wait_for_timeout(800)

        rows = self.applications_table_wrapper.locator("table tbody tr")
        row_count = rows.count()
        assert row_count > 0, f"No application rows rendered in '{comp_name}' Applications table."
        row_texts = [" ".join(rows.nth(i).inner_text().split()) for i in range(row_count)]
        self.screenshot("safeguard_applications_page_size_200")

        alias_map = {
            "nexa scout": ("nexa scout", "sonim scout", "com.sonim.scout"),
            "settings": ("settings", "com.android.settings"),
        }
        matched: dict[str, str] = {}
        missing: list[str] = []
        for app in targets:
            candidates = alias_map.get(app.strip().casefold(), (app.strip().casefold(),))
            hit = next(
                (
                    text
                    for text in row_texts
                    if any(re.search(rf"(?<![\w.]){re.escape(cand)}(?![\w.])", text.casefold()) for cand in candidates)
                ),
                None,
            )
            if hit:
                matched[app] = hit
            else:
                missing.append(app)

        assert not missing, (
            f"{missing} not found in Applications table of '{comp_name}' "
            f"(page_size={page_size}, rows={row_count}, available={row_texts})"
        )
        return comp_name, matched, row_count
