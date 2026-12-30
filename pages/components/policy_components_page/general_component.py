import os
import re

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import expect

from pages.base_page import log


class GeneralComponentMixin:
    def _init_general_locators(self, page) -> None:
        # Contact Transfer (General component) + File Manager modal locators
        self.contact_transfer_label = page.locator("//span[normalize-space()='Upload Contact Transfer File']")
        self.contact_transfer_select_area = page.locator(
            "//span[normalize-space()='Upload Contact Transfer File']/following-sibling::div[contains(@class, '_selectArea_')]"
        )
        self.contact_transfer_template_button = page.locator(
            "//span[normalize-space()='Upload Contact Transfer File']/parent::div//button[contains(., 'Download sample template')]"
        )
        self.contact_transfer_chip_names = self.contact_transfer_select_area.locator("span[class*='_fileName_']")
        self.file_manager_dialog = page.locator("div[class*='_dialog_']:has(div[class*='_fileManager_'])")
        self.file_manager_search_input = self.file_manager_dialog.locator("input[placeholder='Search files...']")
        self.file_manager_files_list = self.file_manager_dialog.locator("div[class*='_filesList_']")
        self.file_manager_file_cards = self.file_manager_files_list.locator("div[class*='_fileCard_']")
        self.file_manager_upload_zone = self.file_manager_dialog.locator("div[class*='_uploadZone_']")
        self.file_manager_file_input = self.file_manager_upload_zone.locator("input[type='file']")
        self.file_manager_cancel_button = self.file_manager_dialog.get_by_test_id("cancel-undefined-undefined")
        self.file_manager_select_button = self.file_manager_dialog.get_by_test_id("select-undefined-undefined")

    def open_first_general_component(self) -> str:
        """Find the newest General-type component in the table, open Configure, and return its name."""
        return self._open_first_component_by_type("general")

    def _open_general_component(self, name: str | None = None) -> str:
        """Open General component `name` (or newest General component) and assert Contact Transfer section exists."""
        if name:
            self.search_security_component_name(name)
            self.open_component_for_configuration(name)
        else:
            name = self.open_first_general_component()

        try:
            self.contact_transfer_label.wait_for(state="visible", timeout=5000)
        except PlaywrightTimeoutError as exc:
            raise AssertionError(
                f"Component '{name}' does not expose 'Upload Contact Transfer File' (must be a General component)."
            ) from exc
        return name

    def _open_contact_transfer_file_manager(self) -> None:
        """Clear any attached Contact Transfer chip, open File Manager, and verify all controls."""
        clear_buttons = self.contact_transfer_select_area.locator("[class*='_clearButton_']")
        while clear_buttons.count() > 0 and clear_buttons.first.is_visible():
            self.click(clear_buttons.first, "Clear existing Contact Transfer file")
            self.page.wait_for_timeout(200)

        self.click(self.contact_transfer_select_area, "Upload Contact Transfer File area")
        try:
            self.file_manager_dialog.wait_for(state="visible", timeout=5000)
        except PlaywrightTimeoutError:
            box = self.contact_transfer_select_area.bounding_box()
            if box:
                self.contact_transfer_select_area.click(
                    position={"x": max(5.0, box["width"] - 12), "y": box["height"] / 2}
                )
        self.expect_visible(self.file_manager_dialog, "File Manager modal")
        self.expect_visible(self.file_manager_search_input, "File Manager Search files input")
        expect(self.file_manager_search_input).to_be_enabled(timeout=self.timeout)
        self.expect_visible(self.file_manager_upload_zone, "File Manager upload drop zone")
        expect(self.file_manager_file_input).to_be_attached(timeout=self.timeout)
        accept_attr = (self.file_manager_file_input.get_attribute("accept") or "").lower()
        assert ".csv" in accept_attr and ".vcf" in accept_attr, (
            f"Expected upload input to accept .csv,.vcf, got {accept_attr!r}"
        )
        self.expect_visible(self.file_manager_cancel_button, "File Manager Cancel button")
        self.expect_visible(self.file_manager_select_button, "File Manager Select button")

    def verify_and_upload_contact_transfer_file(
        self,
        name: str | None = None,
        file_or_path: str | None = None,
    ) -> tuple[str, str]:
        """Verify Contact Transfer web options are accessible, select/upload a file, save, and verify persistence."""
        name = self._open_general_component(name)
        self.contact_transfer_label.scroll_into_view_if_needed()
        self.expect_visible(self.contact_transfer_select_area, "Upload Contact Transfer File select box")
        self.expect_visible(self.contact_transfer_template_button, "Download sample template button")
        expect(self.contact_transfer_template_button).to_be_enabled(timeout=self.timeout)

        # Verify Download sample template works cleanly
        with self.page.expect_download(timeout=15000) as dl_info:
            self.click(self.contact_transfer_template_button, "Download sample template button")
        download = dl_info.value
        assert download.suggested_filename.lower().endswith(".csv"), (
            f"Expected sample template CSV download, got {download.suggested_filename!r}"
        )

        self._open_contact_transfer_file_manager()

        candidate = (file_or_path or "").strip()
        if candidate and os.path.isfile(candidate):
            self._validate_contact_transfer_file(candidate)
            target_filename = self._upload_file_in_file_manager(candidate)
        else:
            try:
                self.file_manager_file_cards.first.wait_for(state="visible", timeout=10000)
            except PlaywrightTimeoutError as exc:
                raise AssertionError("No files found in Contact Transfer File Manager.") from exc

            if candidate:
                self.fill(self.file_manager_search_input, candidate, "File Manager Search files")
                self.page.wait_for_timeout(600)
                matching_cards = self.file_manager_file_cards.filter(has_text=candidate)
                if matching_cards.count() == 0:
                    raise AssertionError(f"Contact Transfer file '{candidate}' not found in File Manager.")
                target_card = matching_cards.first
            else:
                ct_cards = self.file_manager_file_cards.filter(
                    has_text=re.compile(r"contact", re.IGNORECASE)
                )
                target_card = ct_cards.first if ct_cards.count() > 0 else self.file_manager_file_cards.first

            target_filename = target_card.locator("div[class*='_fileName_']").inner_text().strip()
            if self.file_manager_select_button.is_disabled():
                self.click(target_card, f"Contact Transfer file '{target_filename}'")

        self._save_and_verify_contact_transfer_file(name, target_filename)
        return name, target_filename

    def get_contact_transfer_file_names(self) -> list[str]:
        """Return currently attached Contact Transfer file names inside an open General component."""
        self.contact_transfer_label.scroll_into_view_if_needed()
        self.expect_visible(self.contact_transfer_select_area, "Upload Contact Transfer File select box")
        return [
            t.strip()
            for t in self.contact_transfer_chip_names.all_inner_texts()
            if t.strip()
        ]

    def restore_contact_transfer_state(self, name: str, initial_files: list[str]) -> list[str]:
        """Reset General component `name` back to its `initial_files` (empty if none before)."""
        self.menu.open_policy_components()
        self.expect_visible(self.heading, "Policy Components heading")
        self._open_general_component(name)
        self.contact_transfer_label.scroll_into_view_if_needed()
        current_files = self.get_contact_transfer_file_names()
        if current_files == list(initial_files):
            log.info("Contact Transfer on '%s' already matches initial state %s — no reset needed.", name, initial_files)
            self.menu.open_policy_components()
            return current_files

        clear_buttons = self.contact_transfer_select_area.locator("[class*='_clearButton_']")
        while clear_buttons.count() > 0 and clear_buttons.first.is_visible():
            self.click(clear_buttons.first, "Clear Contact Transfer file during reset")
            self.page.wait_for_timeout(200)

        if initial_files:
            target = initial_files[0]
            self.click(self.contact_transfer_select_area, "Upload Contact Transfer File area")
            self.expect_visible(self.file_manager_dialog, "File Manager modal")
            self.fill(self.file_manager_search_input, target, "File Manager Search files")
            self.page.wait_for_timeout(600)
            card = self.file_manager_file_cards.filter(has_text=target).first
            card.wait_for(state="visible", timeout=10000)
            if self.file_manager_select_button.is_disabled():
                self.click(card, f"Restore Contact Transfer file '{target}'")
            self._save_and_verify_contact_transfer_file(name, target)
            return [target]

        self.screenshot("contact_transfer_reset_cleared")
        if self.update_button.is_enabled():
            self.click(self.update_button, "Update button (reset Contact Transfer)")
            self.page.wait_for_timeout(1000)
            if self.form_error_banner.count() > 0 and self.form_error_banner.first.is_visible():
                raise AssertionError(
                    f"Failed to reset General component '{name}': {self.form_error_banner.first.inner_text()}"
                )
            self.expect_visible(self.heading, "Policy Components heading after reset")
        self._open_general_component(name)
        restored = self.get_contact_transfer_file_names()
        assert not restored, f"Expected empty Contact Transfer files after reset on '{name}', got {restored}"
        self.screenshot("contact_transfer_reset_verified")
        return restored

    def _upload_file_in_file_manager(self, local_path: str) -> str:
        """Upload `local_path` in the open File Manager modal, wait for completion/refresh, and ensure selected."""
        target_filename = os.path.basename(local_path)
        with self.page.expect_response(
            lambda r: "upload-complete" in r.url and r.status < 400,
            timeout=self.timeout,
        ):
            self.file_manager_file_input.set_input_files(local_path)

        matching_card = self.file_manager_file_cards.filter(has_text=target_filename).first
        try:
            matching_card.wait_for(state="visible", timeout=15000)
        except PlaywrightTimeoutError as exc:
            raise AssertionError(
                f"Uploaded file '{target_filename}' did not appear in File Manager list."
            ) from exc

        try:
            expect(self.file_manager_select_button).to_be_enabled(timeout=5000)
        except AssertionError:
            self.click(matching_card, f"Uploaded file card '{target_filename}'")
        return target_filename

    def _save_and_verify_contact_transfer_file(self, name: str, expected_filename: str) -> None:
        """Select modal file, verify chip appears, click Update, reopen `name`, and verify persistence."""
        expect(self.file_manager_select_button).to_be_enabled(timeout=5000)
        self.screenshot("contact_transfer_file_selected_in_modal")
        self.click(self.file_manager_select_button, "File Manager Select button")
        expect(self.file_manager_dialog).to_be_hidden(timeout=self.timeout)

        expect(self.contact_transfer_chip_names).to_contain_text([expected_filename], timeout=5000)
        self.screenshot("contact_transfer_chip_attached")
        self.click(self.update_button, "Update button")
        self.page.wait_for_timeout(1000)
        if self.form_error_banner.count() > 0 and self.form_error_banner.first.is_visible():
            raise AssertionError(
                f"Failed to save General component '{name}': {self.form_error_banner.first.inner_text()}"
            )
        self.expect_visible(self.heading, "Policy Components heading after Update")

        self._open_general_component(name)
        self.contact_transfer_label.scroll_into_view_if_needed()
        expect(self.contact_transfer_chip_names).to_contain_text([expected_filename], timeout=5000)
        self.screenshot("contact_transfer_file_persisted")

    @staticmethod
    def _validate_contact_transfer_file(path: str) -> None:
        """Validate extension (.csv/.vcf) and ensure CSV files use Mambo Contact Transfer template headers."""
        assert os.path.isfile(path), f"Contact Transfer file not found: {path!r}"
        ext = os.path.splitext(path)[1].lower()
        assert ext in (".csv", ".vcf"), (
            f"Unsupported Contact Transfer file type {ext!r} for {path!r}; accepted: .csv,.vcf"
        )
        if ext == ".csv":
            with open(path, encoding="utf-8-sig") as fh:
                header = fh.readline().strip()
            cols = {c.strip() for c in header.split(",") if c.strip()}
            assert {"First Name", "Mobile Phone 1"}.issubset(cols), (
                f"CSV file '{os.path.basename(path)}' has invalid headers ({header!r}); "
                "expected Mambo Contact Transfer template headers ('First Name,...,Mobile Phone 1,...')."
            )

    def upload_contact_transfer_files_and_update(
        self,
        file_paths: list[str] | tuple[str, ...],
        name: str | None = None,
    ) -> tuple[str, list[str]]:
        """Open General component `name`, upload each valid `.csv`/`.vcf` file in turn, Select, Update, and verify persistence."""
        normalized_paths = [p.strip() for p in file_paths if p.strip()]
        assert normalized_paths, "At least one Contact Transfer file path must be provided."
        for path in normalized_paths:
            self._validate_contact_transfer_file(path)

        name = self._open_general_component(name)
        uploaded_files: list[str] = []

        for step_idx, path in enumerate(normalized_paths, start=1):
            self.contact_transfer_label.scroll_into_view_if_needed()
            self._open_contact_transfer_file_manager()
            try:
                filename = self._upload_file_in_file_manager(path)
            except AssertionError as exc:
                raise AssertionError(f"{exc} (step {step_idx})") from exc
            self._save_and_verify_contact_transfer_file(name, filename)
            uploaded_files.append(filename)

        return name, uploaded_files
