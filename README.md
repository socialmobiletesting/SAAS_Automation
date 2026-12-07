# EMM Portal Automation Framework

Enterprise-grade test automation for the Mambo IoT EMM web portal, with
on-device validation via Appium. Pytest + Playwright (web) + Appium (mobile)
+ Page Object Model + Allure reporting + pytest-xdist parallelism.

## Setup

```bash
python -m venv .venv
. .venv/Scripts/activate       # Windows
pip install -r requirements.txt
playwright install chromium
cp .env.example .env           # fill in PORTAL_USERNAME / PORTAL_PASSWORD
```

For mobile tests, also run an Appium server (`appium`) and fill in the
`MOBILE_*` variables in `.env` plus `mobile/capabilities/android.json` /
`ios.json` once a device and EMM agent app build are available.

## Running tests

```bash
pytest -m smoke                                   # fast PR gate
pytest -m regression                              # full web regression
pytest -m mobile                                  # device-only checks (skips if no device)
pytest -m e2e                                      # web push -> device validation
pytest -n auto                                    # parallel, all markers
pytest -n auto --alluredir=reports/allure-results  # with Allure results
allure serve reports/allure-results                # view report (requires Allure CLI)
pytest -m regression > test_out1.log 2>&1
```

## Layout

- `config/` — single source of truth for env-driven settings (`.env`).
- `pages/` — Playwright Page Objects for the web portal.
- `mobile/` — Appium driver factory, capability files, and mobile Page Objects.
- `utils/` — logging and screenshot helpers shared by both layers.
- `tests/web`, `tests/mobile`, `tests/e2e` — grouped by what they exercise.
- `conftest.py` — fixtures + Allure/trace/screenshot-on-failure hooks.
- `azure-pipelines.yml` — PR smoke gate, nightly regression, mobile stage.

See the chat response for full design rationale, scalability notes, and
best practices.

## To generate allure report

allure generate reports/allure-results -o reports/allure-report --open


"Appium server is running on port 4723"
Set-Location 'D:\Kisonim\Test-auto\SAAS_Automation'
$env:MOBILE_PLATFORM_VERSION = (adb shell getprop ro.build.version.release).Trim()
pytest tests/mobile/test_device_settings_validation.py::test_app_updater_no_update_refreshes_last_checked -q -s


"Kiosk mode is applied on the device"
pytest tests/mobile/test_device_settings_validation.py::test_kiosk_mode_applied_on_device -q -s



"Kiosk whitelisted apps are displayed on the homescreen"
pytest tests/mobile/test_device_settings_validation.py::test_kiosk_whitelisted_apps_displayed_on_homescreen -q -s



"kiosk notification bar"
pytest tests/mobile/test_device_settings_validation.py::test_kiosk_notification_opens_on_device -q -s



"kiosk schedule start and end time"
 $env:KIOSK_START_TIME = "<16:06>"   
 $env:KIOSK_END_TIME = "<16:07>"
 pytest tests/mobile/test_device_settings_validation.py::test_kiosk_schedule_start_and_end_time -q -s


"kiosk mode exit with pin"
pytest tests/mobile/test_device_settings_validation.py::test_exit_kiosk_mode_with_pin -q -s



"contact transfer all options accessible"
pytest tests/mobile/test_device_settings_validation.py::test_contact_transfer_all_options_accessible -q -s



"contact transfer notification icon and summary"
pytest tests/mobile/test_device_settings_validation.py::test_contact_transfer_notification_icon_and_summary -q -s



"contact transfer summary displayed in history"
 pytest tests/mobile/test_device_settings_validation.py::test_contact_transfer_summary_displayed_in_history -q -s



"contact transfer bluetooth scan"
 pytest tests/mobile/test_device_settings_validation.py::test_contact_transfer_bluetooth_scan -q -s



"contact transfer vcf storage navigation"
pytest tests/mobile/test_device_settings_validation.py::test_contact_transfer_vcf_import_select_all -q -s



"contact transfer mdb import select all"
pytest tests/mobile/test_device_settings_validation.py::test_contact_transfer_mdb_import_select_all -q -s



"contact transfer csv import select all"
pytest tests/mobile/test_device_settings_validation.py::test_contact_transfer_csv_import_select_all -q -s




"contact transfer csv duplicate review and delete"
pytest tests/mobile/test_device_settings_validation.py::test_contact_transfer_csv_duplicate_review_and_delete -q -s


"contact transfer mdb duplicate review and delete"
pytest tests/mobile/test_device_settings_validation.py::test_contact_transfer_mdb_duplicate_review_and_delete -q -s




"safeguard all options displayed"
pytest tests/mobile/test_device_settings_validation.py::test_safeguard_all_options_displayed -q -s


"safeguard applications listed"
pytest tests/mobile/test_device_settings_validation.py::test_safeguard_applications_listed -q -s


"safeguard activation off no pin prompt"
pytest tests/mobile/test_device_settings_validation.py::test_safeguard_activation_off_no_pin_prompt -q -s

"safeguard bluetooth change prompts pin"
pytest tests/mobile/test_device_settings_validation.py::test_safeguard_bluetooth_change_prompts_pin -q -s


"safeguard usb option prompts pin"
pytest tests/mobile/test_device_settings_validation.py::test_safeguard_usb_option_prompts_pin -q -s



"safeguard wifi change prompts pin"
pytest tests/mobile/test_device_settings_validation.py::test_safeguard_wifi_change_prompts_pin -q -s


"USB option is disabled on the device"
pytest tests/mobile/test_device_settings_validation.py::test_safeguard_usb_option_prompts_pin -q -s

