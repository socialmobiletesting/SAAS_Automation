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



====== web tests ======

"Enable Kiosk Mode via Web krishna-priya-team"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; pytest tests/web/test_webapp.py::test_enable_kiosk_mode_via_web -q -s


"Enable Kiosk Mode via Web avisek-team"
$env:BASE_URL="https://avisek-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="avisek.saha@nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@1234"; pytest tests/web/test_webapp.py::test_enable_kiosk_mode_via_web -q -s



"Enable Kiosk Mode via Web krishna-priya-team with whitelisted apps"
 $env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:KIOSK_COMPONENT_NAME="check"; $env:KIOSK_WHITELISTED_APPS="com.sonim.scout,Settings"; $env:HEADLESS="false"; $env:SLOW_MO="1000"; pytest tests/web/test_webapp.py::test_kiosk_whitelisted_apps_listed -q -s



"Enable Kiosk Mode via Web krishna-priya-team with notifications enabled"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:KIOSK_COMPONENT_NAME="check"; $env:HEADLESS="false"; $env:SLOW_MO="1000"; pytest tests/web/test_webapp.py::test_kiosk_show_notifications_enabled -q -s



"set start and end time for kiosk mode via web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:KIOSK_COMPONENT_NAME="check"; $env:KIOSK_START_TIME="11:15"; $env:KIOSK_END_TIME="11:17"; $env:HEADLESS="false"; $env:SLOW_MO="1000"; pytest tests/web/test_webapp.py::test_kiosk_schedule_set_time -q -s 

"set exit pin for kiosk mode via web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:KIOSK_COMPONENT_NAME="dev-kiosk-1"; $env:KIOSK_EXIT_PIN="1234"; $env:HEADLESS="false"; $env:SLOW_MO="1000"; pytest tests/web/test_webapp.py::test_kiosk_set_exit_pin -q -s


"TC 59: verify/set default exit pin for kiosk mode via web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:KIOSK_COMPONENT_NAME="dev-kiosk-1"; $env:KIOSK_DEFAULT_PIN="1234"; $env:HEADLESS="false"; $env:SLOW_MO="1000"; pytest tests/web/test_webapp.py::test_kiosk_default_pin -q -s



"contact transfer via web accessible"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:GENERAL_COMPONENT_NAME="Auto-test1"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_contact_transfer_upload_web -q -s


"contact transfer reupload and update via web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:GENERAL_COMPONENT_NAME="Auto-test1"; $env:CONTACT_TRANSFER_FILES="D:\Kisonim\Test-auto\SAAS_Automation\ECSDatabase (2).mdb;D:\Kisonim\Test-auto\SAAS_Automation\mvgos_aman_1 (2) 5.vcf"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_contact_transfer_reupload_and_update_web -q -s


"contact transfer upload via web  vcf file with duplicate contacts"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:GENERAL_COMPONENT_NAME="Auto-test1"; $env:CONTACT_TRANSFER_FILE="D:\Kisonim\Test-auto\SAAS_Automation\duplicate_contacts_test.vcf"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_contact_transfer_upload_web -q -s



    "contact transfer reupload and update via web  csv file with duplicate contacts"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:GENERAL_COMPONENT_NAME="Auto-test1"; $env:CONTACT_TRANSFER_FILES="D:\Kisonim\Test-auto\SAAS_Automation\template_prov_contact_transfer.csv;D:\Kisonim\Test-auto\SAAS_Automation\duplicate_contacts_test.vcf"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_contact_transfer_reupload_and_update_web -q -s



"contact transfer upload via web csv file (template_prov_contact_transfer.csv)"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:GENERAL_COMPONENT_NAME="Auto-test1"; $env:CONTACT_TRANSFER_FILE="D:\Kisonim\Test-auto\SAAS_Automation\template_prov_contact_transfer.csv"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_contact_transfer_upload_web -q -s


"safeguard all options accessible via web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_safeguard_all_options_accessible_web -q -s


"safeguard update existing component via web and verify on device"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:SAFEGUARD_PIN="1234"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_safeguard_update_existing_component_web -q -s


"TC 32: safeguard ON, set default PIN (1234), and apply random timeout change via web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:SAFEGUARD_DEFAULT_PIN="1234"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_safeguard_default_pin_tc32_web -q -s


"TC 33: safeguard enable Wi-Fi Restriction via web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:SAFEGUARD_DEFAULT_PIN="1234"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_safeguard_wifi_restriction_tc33_web -q -s


"safeguard enable Bluetooth Restriction via web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:SAFEGUARD_DEFAULT_PIN="1234"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_safeguard_bluetooth_restriction_web -q -s


"factory reset enable with PIN protection via web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:SAFEGUARD_DEFAULT_PIN="1234"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_factory_reset_pin_web -q -s


"safeguard enable USB Restriction via web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:SAFEGUARD_DEFAULT_PIN="1234"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_safeguard_usb_restriction_web -q -s


"safeguard set random Application PIN Timeout via web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:SAFEGUARD_DEFAULT_PIN="1234"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_safeguard_random_pin_timeout_web -q -s


"safeguard TC-41 set random PIN and enable manual PIN/profile change via web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_safeguard_random_pin_tc41_web -q -s


"safeguard enable Phone (org.codeaurora.dialer) in Applications and apply Security Safe Guard via web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:POLICY_NAME="dev"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:SAFEGUARD_DEFAULT_PIN="1234"; $env:SAFEGUARD_PIN_TIMEOUT="0"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_safeguard_emergency_call_restriction_web -q -s


"stealth mode TC-63 enable, modify profile settings, and update Security component via web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_stealth_mode_configure_tc63_web -q -s


"stealth mode update all Profile sliders & switches to verify linked Settings on device via web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_stealth_mode_profile_settings_link_web -q -s


"stealth mode TC-66 enable Lock Stealth Mode and verify all Policy components, Safe Guard, and Settings viewable via web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:POLICY_NAME="dev"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_stealth_mode_locked_view_settings_tc66_web -q -s


"call screening TC-71 verify Screen Incoming Calls options are accessible, selectable, and persisted via web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_call_screening_incoming_calls_tc71_web -q -s


"call screening verify Incoming Call Restrictions dropdown offers the three rule options via web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:SECURITY_COMPONENT_NAME="dev-sec"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_call_screening_incoming_restriction_rules_web -q -s


"call screening verify new Security component defaults Incoming Call Restrictions to Allow calls only from contacts via web"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/web/test_webapp.py::test_call_screening_default_incoming_restriction_web -q -s






                            -----------E2E tests----------


E2E tests are in progress and will be added soon.
"Test kiosk exit with pin IN E2E"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:KIOSK_COMPONENT_NAME="dev-kiosk-1"; $env:KIOSK_EXIT_PIN="1234"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/e2e/test_web_to_mobile_config_sync.py::test_kiosk_exit_with_pin -q -s


"Test kiosk device language localization in E2E"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:KIOSK_COMPONENT_NAME="dev-kiosk-1"; $env:KIOSK_WHITELISTED_APPS="NEXA SCOUT,Settings"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/e2e/test_web_to_mobile_config_sync.py::test_kiosk_device_language_localization -q -s


"Test kiosk schedule auto enable and disable in E2E"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:KIOSK_COMPONENT_NAME="dev-kiosk-1"; $env:KIOSK_START_TIME="13:05"; $env:KIOSK_END_TIME="13:07"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/e2e/test_web_to_mobile_config_sync.py::test_kiosk_schedule_auto_enable_disable -q -s


"nottification bar is displayed in kiosk mode in E2E"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:KIOSK_COMPONENT_NAME="dev-kiosk-1"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/e2e/test_web_to_mobile_config_sync.py::test_kiosk_notifications_e2e -q -s


"whitelisted apps displayed on kiosk homescreen in E2E"
$env:BASE_URL="https://krishna-priya-team.iot.stg.balloonemm.us/"; $env:PORTAL_USERNAME="krishnapriya.s@ext.nexamobility.com"; $env:PORTAL_PASSWORD="Nexamobility@123"; $env:KIOSK_COMPONENT_NAME="dev-kiosk-1"; $env:KIOSK_WHITELISTED_APPS="NEXA SCOUT,Settings"; $env:HEADLESS="false"; $env:SLOW_MO="500"; pytest tests/e2e/test_web_to_mobile_config_sync.py::test_kiosk_whitelisted_apps_e2e -q -s


                            -----------Mobile (Device) tests----------


"stealth mode device test: open Scout -> Stealth Mode -> change Profile setting -> enable & verify Stealth Mode switch"
$env:MOBILE_DEVICE_NAME="X530"; $env:MOBILE_UDID="5f9b0d0b"; pytest tests/mobile/test_device_settings_validation.py::test_stealth_mode_profile_and_toggle_on_device -q -s


"stealth mode TC-64 device test: change random Profile volumes, enable Stealth Mode, and verify Settings matches"
$env:MOBILE_DEVICE_NAME="X530"; $env:MOBILE_UDID="5f9b0d0b"; pytest tests/mobile/test_device_settings_validation.py::test_stealth_mode_linked_with_settings_tc64_on_device -q -s


"stealth mode TC-66 device test: open Scout -> Stealth Mode -> Settings and verify all options are viewable"
pytest tests/mobile/test_device_settings_validation.py::test_stealth_mode_settings_viewable_tc66_on_device -q -s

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