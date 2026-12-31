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



====== One-Shot Kiosk Suites ======

"All Kiosk Web tests in one shot (7 tests)"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:KIOSK_COMPONENT_NAME="dev-kiosk-1"; $env:POLICY_NAME="dev"; $env:KIOSK_WHITELISTED_APPS="com.sonim.scout,Settings"; $env:KIOSK_START_TIME="11:15"; $env:KIOSK_END_TIME="11:17"; $env:HEADLESS="false"; $env:SLOW_MO="250"; pytest tests/web/test_webapp.py -k kiosk -q -s

"All Kiosk E2E tests in one shot (8 tests: Web -> Policy sync -> Device; TC-55 waits 45s for manual SMS/Email)"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:KIOSK_COMPONENT_NAME="dev-kiosk-1"; $env:POLICY_NAME="dev"; $env:KIOSK_WHITELISTED_APPS="com.sonim.scout,Settings"; $env:KIOSK_RESTORE_ENGLISH="true"; $env:KIOSK_NOTIFICATION_WAIT_S="45"; $env:HEADLESS="false"; $env:SLOW_MO="250"; pytest tests/e2e/test_web_to_mobile_config_sync.py -k kiosk -q -s

"Unattended Kiosk E2E tests in one shot (excludes TC-55 manual SMS wait & TC-56/57 schedule wait)"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:KIOSK_COMPONENT_NAME="dev-kiosk-1"; $env:POLICY_NAME="dev"; $env:KIOSK_WHITELISTED_APPS="com.sonim.scout,Settings"; $env:KIOSK_RESTORE_ENGLISH="true"; $env:HEADLESS="false"; $env:SLOW_MO="250"; pytest tests/e2e/test_web_to_mobile_config_sync.py -k "kiosk and not show_none and not schedule" -q -s

"All Kiosk Device-only tests in one shot (note: device-only tests do not push server changes, so Show Notifications ON vs Show None and Exit Kiosk tests require matching device state)"
$env:KIOSK_WHITELISTED_APPS="com.sonim.scout,Settings"; pytest tests/mobile/test_device_settings_validation.py -k kiosk -q -s

"All 23 Kiosk tests (Web + E2E + Mobile) in one shot"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:KIOSK_COMPONENT_NAME="dev-kiosk-1"; $env:POLICY_NAME="dev"; $env:KIOSK_WHITELISTED_APPS="com.sonim.scout,Settings"; $env:KIOSK_RESTORE_ENGLISH="true"; $env:KIOSK_NOTIFICATION_WAIT_S="45"; $env:HEADLESS="false"; $env:SLOW_MO="250"; pytest -k kiosk -q -s



====== One-Shot Call Screening Suites ======

"All Call Screening E2E tests in one shot (5 tests: TC-71..TC-75; TC-74 waits CALL_WAIT_TIMEOUT_S for live MT call)"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:POLICY_NAME="dev"; $env:CALL_WAIT_TIMEOUT_S="120"; $env:HEADLESS="false"; $env:SLOW_MO="250"; pytest tests/e2e/test_web_to_mobile_config_sync.py -k call_screening -q -s

"Hands-off Call Screening E2E tests (4 tests, excluding TC-74 live MT call wait)"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:POLICY_NAME="dev"; $env:HEADLESS="false"; $env:SLOW_MO="250"; pytest tests/e2e/test_web_to_mobile_config_sync.py -k "call_screening and not allow_contacts" -q -s

"All Call Screening Web tests in one shot (5 tests)"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:HEADLESS="false"; $env:SLOW_MO="250"; pytest tests/web/test_webapp.py -k call_screening -q -s

"All Call Screening Device-only tests in one shot (5 tests)"
pytest tests/mobile/test_device_settings_validation.py -k call_screening -q -s

"All 15 Call Screening tests (Web + E2E + Mobile) in one shot"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:POLICY_NAME="dev"; $env:CALL_WAIT_TIMEOUT_S="120"; $env:HEADLESS="false"; $env:SLOW_MO="250"; pytest -k call_screening -q -s



====== One-Shot Contact Transfer Suites ======

"All Contact Transfer E2E tests in one shot (8 tests)"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:GENERAL_COMPONENT_NAME="Auto-test1"; $env:CONTACT_TRANSFER_FILE="D:\Kisonim\Test-auto\SAAS_Automation\template_prov_contact_transfer.csv"; $env:CONTACT_TRANSFER_FILES="D:\Kisonim\Test-auto\SAAS_Automation\template_prov_contact_transfer.csv;D:\Kisonim\Test-auto\SAAS_Automation\duplicate_contacts_test.vcf"; $env:HEADLESS="false"; $env:SLOW_MO="250"; pytest tests/e2e/test_web_to_mobile_config_sync.py -k contact_transfer -q -s

"All Contact Transfer Web tests in one shot (6 tests)"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:GENERAL_COMPONENT_NAME="Auto-test1"; $env:CONTACT_TRANSFER_FILE="D:\Kisonim\Test-auto\SAAS_Automation\template_prov_contact_transfer.csv"; $env:CONTACT_TRANSFER_FILES="D:\Kisonim\Test-auto\SAAS_Automation\template_prov_contact_transfer.csv;D:\Kisonim\Test-auto\SAAS_Automation\duplicate_contacts_test.vcf"; $env:HEADLESS="false"; $env:SLOW_MO="250"; pytest tests/web/test_webapp.py -k contact_transfer -q -s

"All Contact Transfer Device-only tests in one shot (11 tests)"
pytest tests/mobile/test_device_settings_validation.py -k contact_transfer -q -s

"All 21 Contact Transfer tests (Web + E2E + Mobile) in one shot"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:GENERAL_COMPONENT_NAME="Auto-test1"; $env:CONTACT_TRANSFER_FILE="D:\Kisonim\Test-auto\SAAS_Automation\template_prov_contact_transfer.csv"; $env:CONTACT_TRANSFER_FILES="D:\Kisonim\Test-auto\SAAS_Automation\template_prov_contact_transfer.csv;D:\Kisonim\Test-auto\SAAS_Automation\duplicate_contacts_test.vcf"; $env:HEADLESS="false"; $env:SLOW_MO="250"; pytest -k contact_transfer -q -s



====== One-Shot App Updater Suites ======

"App Updater Device-only test (1 test: Check for updates & refresh Last Checked timestamp)"
pytest tests/mobile/test_device_settings_validation.py -k app_updater -q -s

"All App Updater tests (Device + E2E, 2 tests)"
pytest -k "app_updater or app_updates" -q -s



====== One-Shot Safe Guard & Stealth Mode Suites ======

"All Safe Guard Web tests in one shot"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:KIOSK_WHITELISTED_APPS="NEXA SCOUT,Settings"; $env:HEADLESS="false"; $env:SLOW_MO="250"; pytest tests/web/test_webapp.py -k safeguard -q -s

"All Safe Guard Device-only tests in one shot"
$env:KIOSK_WHITELISTED_APPS="NEXA SCOUT,Settings"; pytest tests/mobile/test_device_settings_validation.py -k safeguard -q -s

"All Safe Guard E2E tests in one shot"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:POLICY_NAME="dev"; $env:KIOSK_WHITELISTED_APPS="NEXA SCOUT,Settings"; $env:HEADLESS="false"; $env:SLOW_MO="250"; pytest tests/e2e/test_web_to_mobile_config_sync.py -k safeguard -q -s

"All Stealth Mode Web tests in one shot"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:GENERAL_COMPONENT_NAME="Auto-test1"; $env:HEADLESS="false"; $env:SLOW_MO="250"; pytest tests/web/test_webapp.py -k stealth_mode -q -s

"All Stealth Mode Device-only tests in one shot"
pytest tests/mobile/test_device_settings_validation.py -k stealth_mode -q -s



====== web tests ======

--- Policy & General Security (Web) ---

"Policy Sync Check via Web (enable Developer Options & USB Debugging on Security component, assign to Policy, verify device policy)"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_check_policy_version_matches -q -s


--- Kiosk Mode (Web) ---

"Kiosk Mode: Open KIOSK_COMPONENT_NAME, enable Kiosk + set PIN 1234 if OFF (or verify/fix PIN 1234 if ON) without touching other settings or Policies (krishna-priya-team)"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:KIOSK_COMPONENT_NAME="dev-kiosk-1"; $env:HEADLESS="false"; $env:SLOW_MO="1000"; pytest tests/web/test_webapp.py::test_enable_kiosk_mode_via_web -q -s

"Kiosk Mode: Create Kiosk component, enable Kiosk Mode, attach to Policy, and save (avisek-team)"
$env:BASE_URL="https://avisek-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="avisek.saha@nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@1234"; pytest tests/web/test_webapp.py::test_enable_kiosk_mode_via_web -q -s

"Kiosk Mode: Add whitelisted apps (NEXA SCOUT / Settings), update component & Policy (POLICY_NAME), and verify on Web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:KIOSK_COMPONENT_NAME="check"; $env:POLICY_NAME="dev"; $env:KIOSK_WHITELISTED_APPS="com.sonim.scout,Settings"; $env:HEADLESS="false"; $env:SLOW_MO="1000"; pytest tests/web/test_webapp.py::test_kiosk_whitelisted_apps_listed -q -s

"Kiosk Mode: Ensure Kiosk & Show Notifications are ON and updated via Web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:KIOSK_COMPONENT_NAME="dev-kiosk-1"; $env:HEADLESS="false"; $env:SLOW_MO="1000"; pytest tests/web/test_webapp.py::test_kiosk_show_notifications_enabled -q -s

"Kiosk Mode (TC 55): Disable Show Notifications ('Show None') if ON (or leave OFF if already disabled) via Web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:KIOSK_COMPONENT_NAME="dev-kiosk-1"; $env:HEADLESS="false"; $env:SLOW_MO="250"; pytest tests/web/test_webapp.py::test_kiosk_show_notifications_disabled -q -s

"Kiosk Mode (TC 56 / TC 57): Enable Kiosk Schedule and set Start Time & End Time via Web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:KIOSK_COMPONENT_NAME="check"; $env:KIOSK_START_TIME="11:15"; $env:KIOSK_END_TIME="11:17"; $env:HEADLESS="false"; $env:SLOW_MO="1000"; pytest tests/web/test_webapp.py::test_kiosk_schedule_set_time -q -s

"Kiosk Mode (TC 58): Open Kiosk component, turn Kiosk ON if OFF, set random Exit PIN, Update & verify via Web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:KIOSK_COMPONENT_NAME="dev-kiosk-1"; $env:HEADLESS="false"; $env:SLOW_MO="1000"; pytest tests/web/test_webapp.py::test_kiosk_set_exit_pin -q -s

"Kiosk Mode (TC 59): Verify and set default Kiosk Exit PIN (1234) via Web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:KIOSK_COMPONENT_NAME="dev-kiosk-1"; $env:KIOSK_DEFAULT_PIN="1234"; $env:HEADLESS="false"; $env:SLOW_MO="1000"; pytest tests/web/test_webapp.py::test_kiosk_default_pin -q -s


--- Contact Transfer (Web) ---

"Contact Transfer: Verify all upload options are accessible and upload/select file on General component via Web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:GENERAL_COMPONENT_NAME="Auto-test1"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_contact_transfer_upload_web -q -s

"Contact Transfer: Upload CSV file (template_prov_contact_transfer.csv) via Web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:GENERAL_COMPONENT_NAME="Auto-test1"; $env:CONTACT_TRANSFER_FILE="D:\Kisonim\Test-auto\SAAS_Automation\template_prov_contact_transfer.csv"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_contact_transfer_upload_web -q -s


"Contact Transfer (TC 24 - Web): Open General component & upload VCF from .env (BASE_URL, PORTAL_USERNAME, PORTAL_PASSWORD, GENERAL_COMPONENT_NAME, CONTACT_TRANSFER_VCF_FILE), Update & verify via Web"
pytest tests/web/test_webapp.py::test_contact_transfer_vcf_upload_web -q -s

"Contact Transfer (TC 25 - Web): Open General component & upload duplicate VCF from .env (CONTACT_TRANSFER_VCF_DUPLICATE_FILE), Update & verify via Web"
pytest tests/web/test_webapp.py::test_contact_transfer_vcf_duplicate_upload_web -q -s

"Contact Transfer (TC 28 - Web): Open General component & upload CSV from .env (CONTACT_TRANSFER_CSV_FILE), Update & verify via Web"
pytest tests/web/test_webapp.py::test_contact_transfer_csv_upload_web -q -s

"Contact Transfer (TC 29 - Web): Open General component & upload duplicate CSV from .env (CONTACT_TRANSFER_CSV_DUPLICATE_FILE), Update & verify via Web"
pytest tests/web/test_webapp.py::test_contact_transfer_csv_duplicate_upload_web -q -s

"Contact Transfer: Upload VCF file with duplicate contacts via Web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:GENERAL_COMPONENT_NAME="Auto-test1"; $env:CONTACT_TRANSFER_FILE="D:\Kisonim\Test-auto\SAAS_Automation\duplicate_contacts_test.vcf"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_contact_transfer_upload_web -q -s

"Contact Transfer: Upload CSV template file (template_prov_contact_transfer.csv) via Web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:GENERAL_COMPONENT_NAME="Auto-test1"; $env:CONTACT_TRANSFER_FILE="D:\Kisonim\Test-auto\SAAS_Automation\template_prov_contact_transfer.csv"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_contact_transfer_upload_web -q -s

"Contact Transfer: Re-upload multiple contact files (CSV & VCF) and click Update twice via Web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:GENERAL_COMPONENT_NAME="Auto-test1"; $env:CONTACT_TRANSFER_FILES="D:\Kisonim\Test-auto\SAAS_Automation\template_prov_contact_transfer.csv;D:\Kisonim\Test-auto\SAAS_Automation\mvgos_aman_1 (2) 5.vcf"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_contact_transfer_reupload_and_update_web -q -s

"Contact Transfer: Re-upload CSV & VCF duplicate contact files and click Update twice via Web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:GENERAL_COMPONENT_NAME="Auto-test1"; $env:CONTACT_TRANSFER_FILES="D:\Kisonim\Test-auto\SAAS_Automation\template_prov_contact_transfer.csv;D:\Kisonim\Test-auto\SAAS_Automation\duplicate_contacts_test.vcf"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_contact_transfer_reupload_and_update_web -q -s


--- Safe Guard & Factory Reset (Web) ---

"Safe Guard: Create temp Security component, verify all Safe Guard options are accessible, then delete it via Web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_safeguard_all_options_accessible_web -q -s

"Safe Guard: Update existing Security component Safe Guard features & PIN for manual device check via Web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:SAFEGUARD_PIN="1234"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_safeguard_update_existing_component_web -q -s

"Safe Guard (TC 32): Turn Safe Guard ON, set default PIN (1234), and apply random timeout change via Web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:SAFEGUARD_DEFAULT_PIN="1234"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_safeguard_default_pin_tc32_web -q -s

"Safe Guard (TC 33): Enable Wi-Fi Restriction checkbox and save via Web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:SAFEGUARD_DEFAULT_PIN="1234"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_safeguard_wifi_restriction_tc33_web -q -s

"Safe Guard: Enable Bluetooth Restriction checkbox and save via Web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:SAFEGUARD_DEFAULT_PIN="1234"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_safeguard_bluetooth_restriction_web -q -s

"Safe Guard / Factory Reset: Enable Factory Reset with PIN protection and save via Web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:SAFEGUARD_DEFAULT_PIN="1234"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_factory_reset_pin_web -q -s

"Safe Guard: Enable USB Restriction checkbox and save via Web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:SAFEGUARD_DEFAULT_PIN="1234"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_safeguard_usb_restriction_web -q -s

"Safe Guard: Set random Application PIN Timeout and save via Web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:SAFEGUARD_DEFAULT_PIN="1234"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_safeguard_random_pin_timeout_web -q -s

"Safe Guard (TC 41): Set random Safe Guard PIN and allow manual PIN/Profile changes via Web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_safeguard_random_pin_tc41_web -q -s

"Safe Guard: Restrict Phone app (org.codeaurora.dialer) in Applications and enable Safe Guard PIN for Emergency Call test via Web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:POLICY_NAME="dev"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:SAFEGUARD_DEFAULT_PIN="1234"; $env:SAFEGUARD_PIN_TIMEOUT="0"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_safeguard_emergency_call_restriction_web -q -s

"Safe Guard: Open Policy -> Applications -> Edit Component, set Page Size 200, and verify KIOSK_WHITELISTED_APPS (NEXA SCOUT, Settings) are listed via Web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:POLICY_NAME="dev"; $env:KIOSK_WHITELISTED_APPS="NEXA SCOUT,Settings"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_safeguard_applications_listed_web -q -s

"Safe Guard (TC 32 Web): Turn OFF Safe Guard on server component and verify Settings & NEXA Scout open without PIN on device"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_safeguard_off_apps_open_no_pin_web -q -s


--- Stealth Mode (Web) ---

"Stealth Mode (TC 63): Enable Stealth Mode, change Profile settings, and save Security component via Web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_stealth_mode_configure_tc63_web -q -s

"Stealth Mode (TC 64 prep): Change all Stealth Mode Profile sliders & switches to verify Settings link on device via Web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_stealth_mode_profile_settings_link_web -q -s

"Stealth Mode (TC 66): Enable Lock Stealth Mode and verify Policy tabs, Safe Guard & Stealth Settings are viewable via Web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:POLICY_NAME="dev"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_stealth_mode_locked_view_settings_tc66_web -q -s


--- Call Screening (Web) ---

"Call Screening (TC 71 & TC 74 prep): Enable Screen Incoming Calls, check all Voicemail & Call Restriction options, save 'Allow calls only from contacts' via Web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_call_screening_incoming_calls_tc71_web -q -s

"Call Screening: Open Incoming Call Restrictions dropdown and verify all 3 rules (Allow calls only from contacts, Block call list, Allow call list) are offered via Web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_call_screening_incoming_restriction_rules_web -q -s

"Call Screening (TC 73): Create temp Security component, turn on Screen Incoming Calls, verify default rule is 'Allow calls only from contacts', then delete temp component via Web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_call_screening_default_incoming_restriction_web -q -s

"Call Screening (TC 75): Enable/disable Screen Outgoing Calls switch and verify all Outgoing Call Restrictions options are accessible via Web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_call_screening_outgoing_calls_tc75_web -q -s

"Call Screening (Outgoing Auto-Reject Setup): Enable Screen Outgoing Calls, select 'Allow calls only from contacts', and save Security component via Web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_call_screening_outgoing_allow_contacts_web -q -s


                            -----------E2E tests----------

"E2E Policy Sync: Enable Developer Options & USB Debugging on Web, push Policy to device, and verify policy name on Scout"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/e2e/test_web_to_mobile_config_sync.py::test_check_policy_version_matches -q -s

"E2E Kiosk Sync & Applied: Apply/check Kiosk on Web (dev-kiosk-1), poll SCOUT Information every 10s (up to 3 min) until Policy Name & Version match Web, and verify Kiosk on device"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:KIOSK_COMPONENT_NAME="dev-kiosk-1"; $env:POLICY_NAME="dev"; $env:HEADLESS="false"; $env:SLOW_MO="250"; pytest tests/e2e/test_web_to_mobile_config_sync.py::test_kiosk_mode_policy_version_sync_and_applied_e2e -q -s

"E2E Kiosk (TC 58): Enable Kiosk if OFF, set random Exit PIN on Web, check Version sync on SCOUT Information, verify Kiosk applied, and exit Kiosk Mode with that PIN on device"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:KIOSK_COMPONENT_NAME="dev-kiosk-1"; $env:POLICY_NAME="dev"; $env:HEADLESS="false"; $env:SLOW_MO="250"; pytest tests/e2e/test_web_to_mobile_config_sync.py::test_kiosk_exit_with_random_pin -q -s

"E2E Kiosk (TC 59): Enable Kiosk if OFF, set Kiosk Exit PIN (1234) on Web, check Version sync on SCOUT Information, verify Kiosk applied, and exit Kiosk Mode with PIN on device"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:KIOSK_COMPONENT_NAME="dev-kiosk-1"; $env:POLICY_NAME="dev"; $env:KIOSK_EXIT_PIN="1234"; $env:HEADLESS="false"; $env:SLOW_MO="250"; pytest tests/e2e/test_web_to_mobile_config_sync.py::test_kiosk_exit_with_pin -q -s

"E2E Kiosk Localization (TC 60): Ensure Kiosk + Settings app on Web, sync Policy Version, switch language via Settings -> System -> Languages on device, and verify Kiosk UI localization"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:KIOSK_COMPONENT_NAME="dev-kiosk-1"; $env:POLICY_NAME="dev"; $env:KIOSK_WHITELISTED_APPS="com.sonim.scout,Settings"; $env:HEADLESS="false"; $env:SLOW_MO="250"; pytest tests/e2e/test_web_to_mobile_config_sync.py::test_kiosk_device_language_localization -q -s

"E2E Kiosk (TC 57): Enable Kiosk & Schedule on Web (set Start/End time or leave unset to auto-schedule), update Policy & verify Version sync, then confirm Kiosk starts & ends on device"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:KIOSK_COMPONENT_NAME="dev-kiosk-1"; $env:POLICY_NAME="dev"; $env:KIOSK_START_TIME="15:50"; $env:KIOSK_END_TIME="15:52"; $env:HEADLESS="false"; $env:SLOW_MO="250"; pytest tests/e2e/test_web_to_mobile_config_sync.py::test_kiosk_schedule_auto_enable_disable -q -s

"E2E Kiosk Notifications: Enable Kiosk & Show Notifications on Web, update Policy & check Version sync on SCOUT Information, verify Kiosk & Notification Bar on device"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:KIOSK_COMPONENT_NAME="dev-kiosk-1"; $env:POLICY_NAME="dev"; $env:HEADLESS="false"; $env:SLOW_MO="250"; pytest tests/e2e/test_web_to_mobile_config_sync.py::test_kiosk_notifications_e2e -q -s

"E2E Kiosk Whitelisted Apps: Enable Kiosk & add apps on Web, update Policy & check Version sync on SCOUT Information, verify Kiosk applied & whitelisted apps on Homescreen"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:KIOSK_COMPONENT_NAME="check"; $env:POLICY_NAME="dev"; $env:KIOSK_WHITELISTED_APPS="com.sonim.scout,Settings"; $env:HEADLESS="false"; $env:SLOW_MO="250"; pytest tests/e2e/test_web_to_mobile_config_sync.py::test_kiosk_whitelisted_apps_e2e -q -s

"E2E Kiosk Show None (TC 55): Ensure Show Notifications is OFF on Web, sync Policy Version, verify hidden in Kiosk, wait for SMS/MMS/Email, exit Kiosk, and verify notifications shown"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:KIOSK_COMPONENT_NAME="dev-kiosk-1"; $env:POLICY_NAME="dev"; $env:KIOSK_NOTIFICATION_WAIT_S="45"; $env:HEADLESS="false"; $env:SLOW_MO="250"; pytest tests/e2e/test_web_to_mobile_config_sync.py::test_kiosk_show_none_notifications_after_exit_tc55_e2e -q -s

"E2E Contact Transfer: Verify all Contact Transfer options on General component (Web), enable Bluetooth if OFF, and verify all Contact Transfer options on device"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:GENERAL_COMPONENT_NAME="Auto-test1"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/e2e/test_web_to_mobile_config_sync.py::test_contact_transfer_all_options_accessible_e2e -q -s

"E2E Contact Transfer Notifications: Upload Contact Transfer CSV on General component (Web), import on device, and verify notification icon & 'Completed contact import' in My Notifications"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:GENERAL_COMPONENT_NAME="Auto-test1"; $env:CONTACT_TRANSFER_FILE="D:\Kisonim\Test-auto\SAAS_Automation\template_prov_contact_transfer.csv"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/e2e/test_web_to_mobile_config_sync.py::test_contact_transfer_notification_icon_and_summary_e2e -q -s

"E2E Contact Transfer History Summary: Upload Contact Transfer CSV on General component (Web), import on device, and verify import summary in History screen"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:GENERAL_COMPONENT_NAME="Auto-test1"; $env:CONTACT_TRANSFER_FILE="D:\Kisonim\Test-auto\SAAS_Automation\template_prov_contact_transfer.csv"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/e2e/test_web_to_mobile_config_sync.py::test_contact_transfer_summary_displayed_in_history_e2e -q -s

"E2E Contact Transfer VCF: Upload mvgos_aman_1 (2) 5.vcf on General component (Web), import all contacts via VCF on device, and verify all contacts transferred"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:GENERAL_COMPONENT_NAME="Auto-test1"; $env:CONTACT_TRANSFER_FILE="D:\Kisonim\Test-auto\SAAS_Automation\mvgos_aman_1 (2) 5.vcf"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/e2e/test_web_to_mobile_config_sync.py::test_contact_transfer_vcf_e2e -q -s

"E2E Contact Transfer Duplicate VCF: Upload duplicate_contacts_test.vcf on General component (Web), deduplicate & import on device, and verify all contacts transferred"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:GENERAL_COMPONENT_NAME="Auto-test1"; $env:CONTACT_TRANSFER_FILE="D:\Kisonim\Test-auto\SAAS_Automation\duplicate_contacts_test.vcf"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/e2e/test_web_to_mobile_config_sync.py::test_contact_transfer_vcf_duplicate_e2e -q -s

"E2E Contact Transfer MDB (Device only - no Web): Access Import via MDB, choose ECSDatabase (2).mdb from storage, enable Select All & import, verify History summary, open Contacts from Home, and verify all contacts transferred"
pytest tests/e2e/test_web_to_mobile_config_sync.py::test_contact_transfer_mdb_e2e -q -s

"E2E Contact Transfer CSV (TC 28): Import all CSV contacts on device, verify History layout & Contacts from Home, upload CSV on Web, and re-verify contacts on device"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:GENERAL_COMPONENT_NAME="Auto-test1"; $env:CONTACT_TRANSFER_FILE="D:\Kisonim\Test-auto\SAAS_Automation\template_prov_contact_transfer.csv"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/e2e/test_web_to_mobile_config_sync.py::test_contact_transfer_csv_e2e -q -s

"E2E Contact Transfer Duplicate CSV (TC 29): Review & delete CSV duplicates on device, verify History layout & Contacts from Home, sequentially upload CSV & VCF with Update on Web, and re-verify contacts on device"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:GENERAL_COMPONENT_NAME="Auto-test1"; $env:CONTACT_TRANSFER_FILES="D:\Kisonim\Test-auto\SAAS_Automation\template_prov_contact_transfer.csv;D:\Kisonim\Test-auto\SAAS_Automation\duplicate_contacts_test.vcf"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/e2e/test_web_to_mobile_config_sync.py::test_contact_transfer_csv_duplicate_review_delete_e2e -q -s

"E2E Safe Guard (TC 30): Create temporary Security component & verify all Safe Guard options on Web, clean up component, and verify all 7 SafeGuard menu options on device"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/e2e/test_web_to_mobile_config_sync.py::test_safeguard_all_options_e2e -q -s

"E2E Safe Guard Applications: Verify KIOSK_WHITELISTED_APPS (NEXA SCOUT, Settings) on Web Policy Applications (Page Size 200) and on Device Launcher + SafeGuard"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:POLICY_NAME="dev"; $env:KIOSK_WHITELISTED_APPS="NEXA SCOUT,Settings"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/e2e/test_web_to_mobile_config_sync.py::test_safeguard_applications_listed_e2e -q -s

"E2E Safe Guard (TC 32): Turn OFF Safe Guard on server component, verify Settings & NEXA Scout + restricted Calculator & Settings open without PIN on device"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/e2e/test_web_to_mobile_config_sync.py::test_safeguard_activation_off_no_pin_e2e -q -s

"E2E Call Screening (TC 71): Enable & verify Screen Incoming Calls options on Web (dev-sec), sync Policy Version, and verify Incoming Calls Setting & all rule options accessible on device"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:POLICY_NAME="dev"; $env:HEADLESS="false"; $env:SLOW_MO="250"; pytest tests/e2e/test_web_to_mobile_config_sync.py::test_call_screening_incoming_calls_tc71_e2e -q -s

"E2E Call Screening (TC 72): Verify all 3 Incoming Call Restriction rules on Web (dev-sec), sync Policy Version, and select each rule on device"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:POLICY_NAME="dev"; $env:HEADLESS="false"; $env:SLOW_MO="250"; pytest tests/e2e/test_web_to_mobile_config_sync.py::test_call_screening_incoming_rules_tc72_e2e -q -s

"E2E Call Screening (TC 73): Verify default Incoming Call Restriction ('Allow calls only from contacts') on Web and on device"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:HEADLESS="false"; $env:SLOW_MO="250"; pytest tests/e2e/test_web_to_mobile_config_sync.py::test_call_screening_default_incoming_rule_tc73_e2e -q -s

"E2E Call Screening (TC 74): Set 'Allow calls only from contacts' on Web (dev-sec), sync Policy Version, verify on device, wait for MT call (5s message), and confirm automatic rejection"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:POLICY_NAME="dev"; $env:CALL_WAIT_TIMEOUT_S="120"; $env:HEADLESS="false"; $env:SLOW_MO="250"; pytest tests/e2e/test_web_to_mobile_config_sync.py::test_call_screening_incoming_allow_contacts_tc74_e2e -q -s

"E2E Call Screening (TC 75): Verify Screen Outgoing Calls toggle & Outgoing Call Restrictions on Web (dev-sec), sync Policy Version, and verify Outgoing Calls toggle & rules on device"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:POLICY_NAME="dev"; $env:HEADLESS="false"; $env:SLOW_MO="250"; pytest tests/e2e/test_web_to_mobile_config_sync.py::test_call_screening_outgoing_calls_tc75_e2e -q -s


                            -----------Mobile (Device) tests----------

--- Scout & Device Setup (Device) ---

"Device Settings: Check Developer Options is enabled on connected device"
pytest tests/mobile/test_device_settings_validation.py::test_developer_options_enabled_on_device -q -s

"Sonim SCOUT: Launch Scout, sync device, and verify policy name matches"
pytest tests/mobile/test_device_settings_validation.py::test_scout_app_launches -q -s

"Sonim SCOUT: Verify Setup, Utilities, and Support tabs are accessible"
pytest tests/mobile/test_device_settings_validation.py::test_ensure_user_should_able_to_access_sonim_scout_application_from_main_menu -q -s

"Sonim SCOUT: Verify all applications listed under Setup, Utilities, and Support tabs"
pytest tests/mobile/test_device_settings_validation.py::test_verify_the_applications_listed_under_the_particulate_tabs -q -s

"App Updater: Check for updates and verify Last Checked timestamp refreshes when no update is available"
pytest tests/mobile/test_device_settings_validation.py::test_app_updater_no_update_refreshes_last_checked -q -s


--- Kiosk Mode (Device) ---

"Kiosk Mode: Verify Kiosk Mode is applied on the device"
pytest tests/mobile/test_device_settings_validation.py::test_kiosk_mode_applied_on_device -q -s

"Kiosk Mode: Verify whitelisted applications are displayed on Kiosk homescreen"
pytest tests/mobile/test_device_settings_validation.py::test_kiosk_whitelisted_apps_displayed_on_homescreen -q -s

"Kiosk Mode: Verify Notification Bar opens in Kiosk Mode on device"
pytest tests/mobile/test_device_settings_validation.py::test_kiosk_notification_opens_on_device -q -s

"Kiosk Mode (TC 55): Verify no notification option in Kiosk ('Show None'), wait 30s for SMS/MMS/Email, exit Kiosk, and verify notifications in My Notifications"
pytest tests/mobile/test_device_settings_validation.py::test_kiosk_show_none_notifications_after_exit_tc55_on_device -q -s

"Kiosk Mode: Verify Kiosk schedule activates/deactivates at Start & End time on device"
$env:KIOSK_START_TIME="16:06"; $env:KIOSK_END_TIME="16:07"; pytest tests/mobile/test_device_settings_validation.py::test_kiosk_schedule_start_and_end_time -q -s

"Kiosk Mode (TC 58): Exit Kiosk Mode using random/custom Exit PIN on device (prompts for PIN before exit)"
pytest tests/mobile/test_device_settings_validation.py::test_exit_kiosk_mode_with_pin -q -s

"Kiosk Mode (TC 59): Exit Kiosk Mode using default Exit PIN (1234) on device"
pytest tests/mobile/test_device_settings_validation.py::test_exit_kiosk_mode_with_default_pin -q -s

"Kiosk Mode: Verify Kiosk Mode UI matches the selected device language"
pytest tests/mobile/test_device_settings_validation.py::test_kiosk_supports_device_language -q -s


--- Contact Transfer (Device) ---

"Contact Transfer: Verify all Contact Transfer options are accessible on device"
pytest tests/mobile/test_device_settings_validation.py::test_contact_transfer_all_options_accessible -q -s

"Contact Transfer: Verify notification icon and import summary after transfer on device"
pytest tests/mobile/test_device_settings_validation.py::test_contact_transfer_notification_icon_and_summary -q -s

"Contact Transfer: Verify import summary is displayed in Contact Transfer History on device"
pytest tests/mobile/test_device_settings_validation.py::test_contact_transfer_summary_displayed_in_history -q -s

"Contact Transfer: Verify Bluetooth scan option works in Contact Transfer on device"
pytest tests/mobile/test_device_settings_validation.py::test_contact_transfer_bluetooth_scan -q -s

"Contact Transfer: Verify VCF file storage navigation on device"
pytest tests/mobile/test_device_settings_validation.py::test_contact_transfer_vcf_storage_navigation -q -s

"Contact Transfer: Verify MDB file storage navigation on device"
pytest tests/mobile/test_device_settings_validation.py::test_contact_transfer_mdb_storage_navigation -q -s

"Contact Transfer: Select all contacts and import from MDB file on device"
pytest tests/mobile/test_device_settings_validation.py::test_contact_transfer_mdb_import_select_all -q -s

"Contact Transfer: Select all contacts and import from VCF file on device"
pytest tests/mobile/test_device_settings_validation.py::test_contact_transfer_vcf_import_select_all -q -s

"Contact Transfer: Select all contacts and import from CSV file on device"
pytest tests/mobile/test_device_settings_validation.py::test_contact_transfer_csv_import_select_all -q -s

"Contact Transfer: Review and delete duplicate contacts from CSV file import on device"
pytest tests/mobile/test_device_settings_validation.py::test_contact_transfer_csv_duplicate_review_and_delete -q -s

"Contact Transfer: Review and delete duplicate contacts from MDB file import on device"
pytest tests/mobile/test_device_settings_validation.py::test_contact_transfer_mdb_duplicate_review_and_delete -q -s


--- Safe Guard (Device) ---

"Safe Guard: Verify all Safe Guard options are displayed on device"
pytest tests/mobile/test_device_settings_validation.py::test_safeguard_all_options_displayed -q -s

"Safe Guard: Verify KIOSK_WHITELISTED_APPS (NEXA SCOUT, Settings) exist in both Launcher and SafeGuard Applications on device"
$env:KIOSK_WHITELISTED_APPS="NEXA SCOUT,Settings"; pytest tests/mobile/test_device_settings_validation.py::test_safeguard_applications_listed -q -s

"Safe Guard (TC 32): Verify restricted apps do NOT prompt PIN when Safe Guard activation is OFF"
pytest tests/mobile/test_device_settings_validation.py::test_safeguard_activation_off_no_pin_prompt -q -s

"Safe Guard (TC 33): Verify changing Wi-Fi status prompts Safe Guard PIN on device"
pytest tests/mobile/test_device_settings_validation.py::test_safeguard_wifi_change_prompts_pin -q -s

"Safe Guard: Verify toggling Bluetooth prompts Safe Guard PIN on device"
pytest tests/mobile/test_device_settings_validation.py::test_safeguard_bluetooth_change_prompts_pin -q -s

"Safe Guard: Verify accessing restricted USB option prompts Safe Guard PIN on device"
pytest tests/mobile/test_device_settings_validation.py::test_safeguard_usb_option_prompts_pin -q -s

"Safe Guard: Verify restricted app PIN prompt obeys Application PIN Timeout setting"
pytest tests/mobile/test_device_settings_validation.py::test_safeguard_application_pin_timeout -q -s


--- Stealth Mode (Device) ---

"Stealth Mode (TC 63): Open Scout -> Stealth Mode -> change Profile settings and toggle Stealth Mode switch on device"
pytest tests/mobile/test_device_settings_validation.py::test_stealth_mode_profile_and_toggle_on_device -q -s

"Stealth Mode (TC 64): Randomize Profile volumes, turn Stealth Mode ON, and verify Android Sound Settings match"
pytest tests/mobile/test_device_settings_validation.py::test_stealth_mode_linked_with_settings_tc64_on_device -q -s

"Stealth Mode (TC 66): Open Stealth Mode -> Settings and verify all options (Lock Stealth Mode, Set PIN, Vibrate) are viewable on device"
pytest tests/mobile/test_device_settings_validation.py::test_stealth_mode_settings_viewable_tc66_on_device -q -s


--- Call Screening (Device) ---

"Call Screening (TC 71): Enable Incoming Calls and verify Incoming Calls Setting menu & all 3 rules are accessible on device"
pytest tests/mobile/test_device_settings_validation.py::test_call_screening_incoming_setting_tc71_on_device -q -s

"Call Screening: Open Incoming Calls Setting, select and verify every rule (Allow calls only from contacts, Block call list, Allow call list) on device"
pytest tests/mobile/test_device_settings_validation.py::test_call_screening_select_all_incoming_rules_on_device -q -s

"Call Screening (TC 73): Verify 'Allow calls only from contacts' is selected by default under Incoming Calls Setting on device"
pytest tests/mobile/test_device_settings_validation.py::test_call_screening_default_incoming_rule_tc73_on_device -q -s

"Call Screening (TC 74): Enable Incoming Calls, set 'Allow calls only from contacts' (rb_rule1), and return cleanly for MT call check"
pytest tests/mobile/test_device_settings_validation.py::test_call_screening_incoming_allow_contacts_tc74_on_device -q -s

"Call Screening (TC 75): Enable/disable Outgoing Calls switch and verify Outgoing Calls Setting options on device"
pytest tests/mobile/test_device_settings_validation.py::test_call_screening_outgoing_calls_tc75_on_device -q -s
