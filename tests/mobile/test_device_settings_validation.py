import os
import time

import allure
import pytest

from config import settings
from flows.mobile_flows import enable_developer_options_via_build_number_taps


@allure.feature("Device Settings")
@allure.story("Developer Options / USB Debugging state on-device")
# @pytest.mark.mobile
def test_developer_options_enabled_on_device(settings_page):
    """Standalone mobile check: confirms Developer Options is enabled on a
    connected device, independent of any web push. Skips automatically
    (via the `mobile_driver` fixture) when no device/Appium server is
    configured — see mobile/driver_factory.py and mobile/capabilities/."""
    assert settings_page.is_developer_options_enabled()



# @pytest.mark.mobile
def test_scout_app_launches(scout_page):
    policy_name = settings.test_data.web_test_policy_name

    scout_page.open_scout()
    scout_page.device_sync()
    scout_page.navigate_to_scout_menu("support")
    scout_page.policy_name_check(policy_name)

# @pytest.mark.mobile
def test_ensure_user_should_able_to_access_sonim_scout_application_from_main_menu(scout_page):
    """
    Test Steps:
            1.Go to device's main menu.
            2.Open Sonim SCOUT and observe.
    Expected Results:
            1.Sonim SCOUT application should launch successfully and following tabs should be present:
            Setup
            Utilities 
            Support
            2. All the tabs should be accessible.
    """
    # with allure.step("Ensure_user_should_able_to_access_sonim_scout_application_from_main_menu"):
    scout_page.open_scout()
    scout_page.navigate_to_scout_menu("setup")
    scout_page.navigate_to_scout_menu("utilities")
    scout_page.navigate_to_scout_menu("support")

@pytest.mark.mobile
def test_verify_the_applications_listed_under_the_particulate_tabs(scout_page):
    
    """
    Test Steps:
            1. Launch the application and respective tabs.
    Expected Results:
            The apps should be listed as per the following tab-wise and No crash is observed
            Setup- Safe Guard, App Updater, Kiosk mode, MDM Helper
            Utilities- Contact Transfer, Sonim BLE Connect, Call Screening, Stealth mode, Device settings
            Support- Remote Support, Nexa Care, Warranty Registration, Device information, Scout Information, Support Contact
    """

    # with allure.step("verify_the_applications_listed_under_the_particulate_tabs"):
    scout_page.open_scout()
    scout_page.navigate_to_scout_menu("setup")
    scout_page.scout_setup_safeguard_option_available()
    scout_page.scout_setup_appupdater_option_available()
    scout_page.scout_setup_kiosk_option_available()
    scout_page.scout_setup_mdmhelper_option_available()

    scout_page.navigate_to_scout_menu("utilities")
    scout_page.scout_utilities_contacttransfer_option_available()
    scout_page.scout_utilities_nexableconnect_option_available()
    scout_page.scout_utilities_callscreening_option_available()
    scout_page.scout_utilities_stealthmode_option_available()
    scout_page.scout_utilities_devicesettings_option_available()
    scout_page.scout_utilities_repeatnotifications_option_available()
    scout_page.scout_utilities_usbcconnect_option_available()

    scout_page.navigate_to_scout_menu("support")
    scout_page.scout_support_remotesupport_option_available()
    scout_page.scout_support_nexacare_option_available()
    scout_page.scout_support_warranty_registration_option_available()
    scout_page.scout_support_srlc_option_available()
    scout_page.scout_support_deviceinformation_option_available()
    scout_page.scout_support_scoutinformation_option_available()
    scout_page.scout_support_supportcontact_option_available()

@allure.feature("Policy sync with DUT")
@allure.story("Validate AppUpdater timestamp when no update is available")
@pytest.mark.e2e
def test_app_updater_no_update_refreshes_last_checked(scout_page):
    """
    Test Steps:
        1. Open Scout and navigate to Setup.
        2. Open App Updater.
        3. Save the last checked timestamp and tap Check for Updates.
        4. Wait for the check to complete.
        5. When no update is available, confirm the timestamp advanced.

    Expected Results:
        The refreshed last checked timestamp is later than the previous one.
    """
    with allure.step("Open App Updater and record the previous check time"):
        scout_page.open_scout()
        scout_page.navigate_to_scout_menu("setup")
        scout_page.open_scout_appupdater()
        previous_timestamp = scout_page.scout_appupdater_last_checked_time()
        print(f"Last update before check: {previous_timestamp:%Y-%m-%d %H:%M:%S}")

    with allure.step("Check for updates and wait for the refreshed timestamp"):
        scout_page.scout_appupdater_check_for_updates()
        refreshed_timestamp = scout_page.wait_for_scout_appupdater_check(previous_timestamp)

    if scout_page.scout_appupdater_update_available():
        print("An update is available; this test will not download or install it.")
        pytest.skip("Update-available flow is intentionally not automated.")

    assert refreshed_timestamp > previous_timestamp, (
        f"Expected refreshed timestamp {refreshed_timestamp} to be later than "
        f"previous timestamp {previous_timestamp}"
    )
    print("No update available.")
    print(f"Last update timestamp refreshed: {refreshed_timestamp:%Y-%m-%d %H:%M:%S}")


@allure.feature("Kiosk Mode")
@allure.story("Verify whether Kiosk mode is applied on the device")
@pytest.mark.mobile
def test_kiosk_mode_applied_on_device(scout_page):
    
    """
    Test Steps:
       1.DUT should be flashed with appropriate latest software.
       2.Create OTA for kiosk mode resource
       3Login as Enterprise Admin,Create OTA for kiosk mode resources
       
       Expected Results:
         1. Kiosk mode should be applied on the device.
       
       """
    with allure.step("Check if Kiosk mode is applied on the device"):
        in_kiosk = scout_page.is_kiosk_applied()
        print("Device is in Kiosk mode." if in_kiosk else "Device is not in Kiosk mode.")

    assert in_kiosk, "Device is not in Kiosk mode"


@allure.feature("Kiosk Mode")
@allure.story("Verify Kiosk mode is enabled and whitelisted apps are displayed on Homescreen")
@pytest.mark.mobile
def test_kiosk_whitelisted_apps_displayed_on_homescreen(scout_page):

    """
    Test Steps:
        1.DUT should be flashed with appropriate latest software.
        2.Create OTA for kiosk mode resource
        3.Login as Enterprise Admin,Create OTA for kiosk mode resources
        4.add the whitelisted apps in the Kiosk mode resource
        5. Apply the Kiosk mode resource on the device.

    Expected Results:
        1. Kiosk mode should be enabled on the device.
        2. The whitelisted apps should be displayed on the device homescreen.
    """
    expected_apps = list(settings.test_data.kiosk_whitelisted_apps)

    with allure.step(f"Verify Kiosk mode and whitelisted apps on homescreen: {expected_apps}"):
        scout_page.verify_kiosk_whitelisted_apps(expected_apps)
        print(f"Kiosk mode is enabled and whitelisted apps are displayed: {expected_apps}")


@allure.feature("Kiosk Mode")
@allure.story("Verify Kiosk notification icon is visible and opens notifications")
@pytest.mark.mobile
def test_kiosk_notification_opens_on_device(scout_page):


    """
    Test Steps:
        1.DUT should be flashed with appropriate latest software.
        2.Create OTA for kiosk mode resource
        3.Login as Enterprise Admin,Create OTA for kiosk mode resources
        4.enable the notification icon in the Kiosk mode resource
        5. Apply the Kiosk mode resource on the device.

    Expected Results:
         1.notification icon should be visible on the device.
         2. Tapping the notification icon should open the notifications panel.
    """

    with allure.step("Check Kiosk mode, tap notification icon, and verify notifications open"):
        scout_page.open_and_verify_kiosk_notifications()
        print("Kiosk notification icon clicked and notification panel verified.")


@allure.feature("Kiosk Mode")
@allure.story("Verify Kiosk Schedule Settings applies at Start Time and exits at End Time")
@pytest.mark.mobile
def test_kiosk_schedule_start_and_end_time(scout_page):
    """
    Test Steps:
        1.DUT should be flashed with appropriate latest software.
        2.Create OTA for kiosk mode resource
        3.Login as Enterprise Admin,Create OTA for kiosk mode resources
        4.Set the Kiosk schedule start and end times in the mambo IOT.
        5. Apply the Kiosk mode resource on the device.

    Expected Results:
        1.Kiosk mode should be enabled on the device.
        2.Kiosk mode should start at the specified start time.
        3.Kiosk mode should exit at the specified end time.
    """
    start_time = settings.test_data.kiosk_start_time
    end_time = settings.test_data.kiosk_end_time
    assert start_time and end_time, (
        "Set KIOSK_START_TIME and KIOSK_END_TIME (e.g. '15:35' and '15:37') before running this test."
    )

    expected_apps = list(settings.test_data.kiosk_whitelisted_apps) if os.getenv("KIOSK_WHITELISTED_APPS") else None

    with allure.step(f"Verify Kiosk schedule Start Time={start_time}, End Time={end_time}"):
        scout_page.verify_kiosk_schedule(start_time, end_time, expected_apps=expected_apps)
        print(f"Kiosk applied at {start_time} and exited at {end_time}.")


def _verify_exit_kiosk_mode(scout_page, pin: str) -> None:
    """Exit Kiosk mode with `pin` and assert Kiosk exited to the main home screen."""
    with allure.step(f"Exit Kiosk mode using PIN {pin!r} and verify Kiosk exited to main screen"):
        scout_page.exit_kiosk_mode(pin=pin)
        assert not scout_page.is_kiosk_applied(), "Device is still in Kiosk mode after entering PIN."
        assert scout_page.is_main_home_screen_displayed(), (
            "Device did not return to the main home screen after exiting Kiosk mode."
        )
        print(f"Exited Kiosk mode successfully with PIN {pin!r} and verified main home screen.")


@allure.feature("Kiosk Mode")
@allure.story("TC-58: User should be able to exit from Kiosk mode using random/custom PIN")
@pytest.mark.mobile
def test_exit_kiosk_mode_with_pin(scout_page):


    """
    Test Steps (TC 58):
        1.DUT should be flashed with appropriate latest software.
        2.Create OTA for kiosk mode resource
        3.Login as Enterprise Admin,Create OTA for kiosk mode resources
        4. Apply the Kiosk mode resource on the device.
        5. Prompt for the Kiosk Exit PIN (or read KIOSK_PIN) and exit Kiosk mode.
        6. Verify device exited Kiosk mode and returned to the main home screen.

    Expected Results:
           1.when the user enters the correct Kiosk Exit PIN,
            the device should exit Kiosk mode and return to the main home screen.
    """
    pin = os.getenv("KIOSK_PIN", "").strip()
    if not pin:
        try:
            pin = input("Enter Kiosk Exit PIN: ").strip()
        except (EOFError, OSError):
            pin = ""
    assert pin, "Provide the Kiosk Exit PIN at the prompt (run with `-s`) or via KIOSK_PIN."
    _verify_exit_kiosk_mode(scout_page, pin)


@allure.feature("Kiosk Mode")
@allure.story("TC-59: User should be able to exit from Kiosk mode using default PIN (1234)")
@pytest.mark.mobile
def test_exit_kiosk_mode_with_default_pin(scout_page):
    """
    Test Steps (TC 59):
        1.DUT should be flashed with appropriate latest software.
        2.Create OTA for kiosk mode resource
        3.Login as Enterprise Admin,Create OTA for kiosk mode resources
        4. Apply the Kiosk mode resource on the device with default Exit PIN (1234).
        5. Enter the default Kiosk Exit PIN (KIOSK_DEFAULT_PIN, default '1234') and exit Kiosk mode.
        6. Verify device exited Kiosk mode and returned to the main home screen.

    Expected Results:
           1.When the user enters the default Kiosk Exit PIN (1234),
            the device should exit Kiosk mode and return to the main home screen.
    """
    default_pin = os.getenv("KIOSK_DEFAULT_PIN", settings.test_data.kiosk_default_pin).strip() or "1234"
    _verify_exit_kiosk_mode(scout_page, default_pin)


@allure.feature("Kiosk Mode")
@allure.story("Verify Kiosk UI reflects non-English device language")
@pytest.mark.mobile
def test_kiosk_supports_device_language(scout_page):

    """
    Test Steps:
        1.DUT should be flashed with appropriate latest software.
        2.Create OTA for kiosk mode resource
        3.Login as Enterprise Admin,Create OTA for kiosk mode resources
        4. Apply the Kiosk mode resource on the device.
        5. Verify the Kiosk Exit PIN prompt is localized for the device language.
          
    Expected Results:
           1.when the device is set to a non-English language
           every whitelisted app and the Kiosk Exit PIN prompt should be localized for that language.
    """
    
    with allure.step("Check Kiosk mode, device locale, and verify all Exit Kiosk RelativeLayout texts are non-English"):
        localized_details = scout_page.verify_kiosk_localized_language()
        print(f"Kiosk localized Exit dialog details: {localized_details!r}")


@allure.feature("Kiosk Mode")
@allure.story("TC-55: Ensure notifications are hidden in Kiosk ('Show None') and displayed after exiting Kiosk mode")
@pytest.mark.mobile
def test_kiosk_show_none_notifications_after_exit_tc55_on_device(scout_page):
    """
    Test Steps (TC 55 - Device):
        1. Verify the device is in Kiosk mode (and whitelisted apps if `KIOSK_WHITELISTED_APPS` is set).
        2. Verify no notification option/icon (`com.sonim.kiosk:id/notificationIV` / softkey / shade)
           is displayed on the Kiosk homescreen ('Show None'); fail if present.
        3. Wait 30s (`KIOSK_NOTIFICATION_WAIT_S`, printing every 5s) before exiting Kiosk so SMS/MMS/Email
           can be sent to the device while notifications stay hidden in Kiosk.
        4. Exit Kiosk mode with PIN (`KIOSK_PIN` / `KIOSK_DEFAULT_PIN` / `'1234'`), open `My Notifications`,
           and verify the received notification(s) appear after exiting Kiosk mode.
    """
    pin = (
        os.getenv("KIOSK_PIN", "").strip()
        or os.getenv("KIOSK_DEFAULT_PIN", settings.test_data.kiosk_default_pin).strip()
        or "1234"
    )
    wait_timeout_s = int(os.getenv("KIOSK_NOTIFICATION_WAIT_S", "30"))
    prompt_interval_s = int(os.getenv("KIOSK_NOTIFICATION_PROMPT_INTERVAL_S", "5"))
    expected_apps = list(settings.test_data.kiosk_whitelisted_apps) if os.getenv("KIOSK_WHITELISTED_APPS") else None

    with allure.step("Verify 'Show None' in Kiosk, wait 30s for SMS/MMS/Email, exit Kiosk, and check My Notifications"):
        result = scout_page.verify_kiosk_show_none_notifications_after_exit(
            pin=pin,
            wait_timeout_s=wait_timeout_s,
            prompt_interval_s=prompt_interval_s,
            expected_apps=expected_apps,
        )
        print(f"Kiosk TC-55 Show None post-exit notifications verified on device: {result}")


@allure.feature("Contact Transfer")
@allure.story("Check all options are accessible in Contact Transfer application")
@pytest.mark.mobile
def test_contact_transfer_all_options_accessible(scout_page):
    """
    Test Steps:
        1.Verify Bluetooth status in Quick toggle (`android:id/switch_widget` instance 2 /
          `RelativeLayout` instance 4) and turn it ON if OFF.
        2.Open Scout application.
        3.Navigate to Utilities tab.
        4.Select Contact Transfer.
        5.Verify all options are accessible.

    Expected Results:
           1.Bluetooth is verified/enabled if OFF, and all options in Contact Transfer are accessible.
    """
    with allure.step("Verify Bluetooth status in Quick toggle and turn ON if OFF"):
        bt_status = scout_page.ensure_bluetooth_enabled_via_quick_toggle()
        print(f"Bluetooth Quick toggle status: {bt_status}")

    with allure.step("Open Contact Transfer from Scout Utilities tab"):
        scout_page.open_contact_transfer()

    with allure.step("Access all options present in Contact Transfer"):
        accessible = scout_page.verify_contact_transfer_options_accessible()
        print(f"Contact Transfer accessible options: {accessible}")


@allure.feature("Contact Transfer")
@allure.story("Verify notification bar icon during transfer and summary notification after transfer")
@pytest.mark.mobile
def test_contact_transfer_notification_icon_and_summary(scout_page):
    """
    Test Steps:
        1.Open Scout application.
        2.Navigate to Utilities tab.
        3.Select Contact Transfer.
        4.Initiate a contact transfer and observe the notification bar icon.
        5.After transfer completion, check for a summary notification.

    Expected Results:
            1.Notification bar icon should be visible during transfer.
            2.After transfer completion, a summary notification should be displayed.

    """
    with allure.step("Import MDB contacts, check notification bar icon/summary, then verify My Notifications on Home"):
        result = scout_page.verify_contact_transfer_notification_icon_and_summary()
        notif = result["notification"]
        print(
            f"saw_progress={result['saw_progress']}, icon={notif['icon']}, "
            f"title={notif['title']!r}, summary={(notif['big_text'] or notif['text'])!r}"
        )


@allure.feature("Contact Transfer")
@allure.story("Ensure Summary of Contacts transferred is displayed in History screen")
@pytest.mark.mobile
def test_contact_transfer_summary_displayed_in_history(scout_page):
    """
    Test Steps:
        1.Open Scout application.
        2.Navigate to Utilities tab.
        3.Select Contact Transfer.
        4.Initiate a contact transfer.
        5.Wait for transfer completion.
        6.Navigate to History screen.
        7.Verify the summary of the transferred contacts is displayed.

    Expected Results:
            1.Summary of transferred contacts should be displayed in the History screen.

    """
    with allure.step("Wait for transfer completion and verify History screen summary"):
        result = scout_page.verify_contact_transfer_history_screen()
        notif = result["notification"]
        print(f"History screen verified after transfer: {(notif['big_text'] or notif['text'])!r}")


@allure.feature("Contact Transfer")
@allure.story("Verify user can access Import via Bluetooth and device scans for Bluetooth")
@pytest.mark.mobile
def test_contact_transfer_bluetooth_scan(scout_page):
    """
    Test Steps:
        1.Open Scout application.
        2.Navigate to Utilities tab.
        3.Select Contact Transfer.
        4.Access Import via Bluetooth.
        5.Verify device scans for Bluetooth.

    Expected Results:
            1.Device should scan for Bluetooth devices.

    """
    with allure.step("Access Import via Bluetooth and verify Bluetooth scanning"):
        scout_page.access_contact_transfer_bluetooth_and_verify_scan()
        print("Contact Transfer Bluetooth option accessed and Bluetooth scan verified.")


@allure.feature("Contact Transfer")
@allure.story("Verify user can access Import via VCF and navigate to storage folder")
@pytest.mark.mobile
def test_contact_transfer_vcf_storage_navigation(scout_page):
    """
    Test Steps:
        1.Open Scout application.
        2.Navigate to Utilities tab.
        3.Select Contact Transfer.
        4.Access Import via VCF.

    Expected Results:
            1.Device should navigate to the storage folder when importing via VCF.

    """
    with allure.step("Access Import via VCF and verify storage folder opens"):
        scout_page.access_contact_transfer_file_storage("VCF", ".vcf")
        print("Contact Transfer VCF option accessed and storage folder verified.")


@allure.feature("Contact Transfer")
@allure.story("Verify user can access Import via MDB and navigate to storage folder")
@pytest.mark.mobile
def test_contact_transfer_mdb_storage_navigation(scout_page):
    """
    Test Steps:
        1.Open Scout application.
        2.Navigate to Utilities tab.
        3.Select Contact Transfer.
        4.Access Import via MDB.
        

    Expected Results:
            1.Device should navigate to the storage folder when importing via MDB.

    """
    with allure.step("Access Import via MDB and verify storage folder opens"):
        scout_page.access_contact_transfer_file_storage("MDB", ".MDB")
        print("Contact Transfer MDB option accessed and storage folder verified.")


@allure.feature("Contact Transfer")
@allure.story("Select MDB file from Download, enable Select All, tap OK, and import contacts")
@pytest.mark.mobile
def test_contact_transfer_mdb_import_select_all(scout_page):
    """
    Test Steps:
        1.Open Scout application.
        2.Navigate to Utilities tab.
        3.Select Contact Transfer.
        4.Select MDB file.
        5.Enable Select All.
        6.Tap OK.
        7.Verify import.

    Expected Results:
            1.Contacts should be imported successfully.

    """
    with allure.step("Select ECSDatabase (2).mdb, enable Select All, and import contacts"):
        result = scout_page.import_contact_transfer_mdb_file("ECSDatabase (2).mdb")
        notif = result["notification"]
        print(f"MDB import result: title={notif['title']!r}, summary={(notif['big_text'] or notif['text'])!r}")


@allure.feature("Contact Transfer")
@allure.story("Select VCF file from Download, enable Select All, tap OK, and import contacts")
@pytest.mark.mobile
def test_contact_transfer_vcf_import_select_all(scout_page):
    """
    Test Steps:
        1.Open Scout application.
        2.Navigate to Utilities tab.
        3.Select Contact Transfer.
        4.Select VCF file.
        5.Enable Select All.
        6.Tap OK.
        7.Verify import.

    Expected Results:
            1.Contacts should be imported successfully.

    """
    vcf_filename = os.getenv("CONTACT_TRANSFER_VCF_FILE", "").strip() or "duplicate_contacts_test.vcf"
    with allure.step(f"Select {vcf_filename}, enable Select All, and import contacts"):
        result = scout_page.import_contact_transfer_vcf_file(vcf_filename)
        notif = result["notification"]
        print(f"VCF import result: title={notif['title']!r}, summary={(notif['big_text'] or notif['text'])!r}")


@allure.feature("Contact Transfer")
@allure.story("Select CSV file from Download, enable Select All, tap OK, and import contacts")
@pytest.mark.mobile
def test_contact_transfer_csv_import_select_all(scout_page):
    """
    Test Steps:
        1.Open Scout application.
        2.Navigate to Utilities tab.
        3.Select Contact Transfer.
        4.Select CSV file from Download.
        5.Enable Select All.
        6.Tap OK.
        7.Verify import.

    Expected Results:
            1.Contacts should be imported successfully.

    """
    with allure.step("Select template_prov_contact_transfer.csv, enable Select All, and import contacts"):
        result = scout_page.import_contact_transfer_csv_file("template_prov_contact_transfer.csv")
        notif = result["notification"]
        print(f"CSV import result: title={notif['title']!r}, summary={(notif['big_text'] or notif['text'])!r}")


@allure.feature("Contact Transfer")
@allure.story("Select Review on duplicate contacts popup, delete duplicates, and import remaining CSV contacts")
@pytest.mark.mobile
def test_contact_transfer_csv_duplicate_review_and_delete(scout_page):
    """
    Test Steps:
        1.Open Scout application.
        2.Navigate to Utilities tab.
        3.Select Contact Transfer.
        4.Select CSV file from Download.
        5.Select Review on duplicate contacts popup.
        6.Delete duplicates.
        7.Enable Select All.
        8.Tap OK.
        9.Verify import.

    Expected Results:
            1.delete duplicates and remaining contacts should be imported successfully.

    """
    with allure.step("Review and delete duplicate contacts from CSV, then import remaining contacts"):
        result = scout_page.review_and_delete_duplicate_contacts("CSV", ".csv", "template_prov_contact_transfer.csv")
        notif = result["notification"]
        print(f"Duplicate review & import result: title={notif['title']!r}, summary={(notif['big_text'] or notif['text'])!r}")


@allure.feature("Contact Transfer")
@allure.story("Select Review on duplicate contacts popup, delete duplicates, and import remaining MDB contacts")
@pytest.mark.mobile
def test_contact_transfer_mdb_duplicate_review_and_delete(scout_page):
    """
    Test Steps:
        1.Open Scout application.
        2.Navigate to Utilities tab.
        3.Select Contact Transfer.
        4.Select MDB file.
        5.Select Review on duplicate contacts popup.
        6.Delete duplicates.
        7.Enable Select All.
        8.Tap OK.
        9.Verify import.

    Expected Results:
            1.delete duplicates and remaining contacts should be imported successfully.

    """
    with allure.step("Review and delete duplicate contacts from MDB, then import remaining contacts"):
        result = scout_page.review_and_delete_duplicate_contacts(
            "MDB",
            ".MDB",
            "Contacts_DuplicateTest.mdb",
            contacts_type="Contacts",
            name_column="FirstName",
            number_column="Phone",
        )
        notif = result["notification"]
        print(f"MDB duplicate review & import result: title={notif['title']!r}, summary={(notif['big_text'] or notif['text'])!r}")


@allure.feature("SafeGuard")
@allure.story("Check all options present in SafeGuard application")
@pytest.mark.mobile
def test_safeguard_all_options_displayed(scout_page):
    """
    Test Steps:
        1. Launch the SafeGuard application.
        2. Check for all the options present in SafeGuard application.

    Expected Results:
        Following options should be displayed to the user:
        Activation, Applications, Features, Change PIN,
        Application PIN Timeout, Version, Help.
    """
    with allure.step("Launch SafeGuard application from Scout Setup tab"):
        scout_page.open_safeguard()

    with allure.step("Verify all expected options are displayed in SafeGuard"):
        displayed = scout_page.verify_safeguard_options_displayed()
        print(f"SafeGuard displayed options: {displayed}")


@allure.feature("SafeGuard")
@allure.story("Verify KIOSK_WHITELISTED_APPS (NEXA SCOUT, Settings) exist in both Launcher and SafeGuard Applications")
@pytest.mark.mobile
def test_safeguard_applications_listed(scout_page):
    """
    Test Steps:
        1. Open Launcher Menu -> `Applications` folder (`com.sonim.launcher:id/folder_title`) and
           collect all listed applications (`com.sonim.launcher:id/icon_text`).
        2. Launch Sonim SCOUT -> `SafeGuard`, verify Activation (`switch_widget`) is ON (turn ON if OFF),
           open `Applications`, enter default PIN (`1234`), and collect all listed applications.
        3. Assert `KIOSK_WHITELISTED_APPS` (`NEXA SCOUT,Settings` by default) are listed on BOTH sides.
    """
    pin = os.getenv("SAFEGUARD_DEFAULT_PIN", settings.test_data.safeguard_default_pin).strip() or "1234"
    raw_apps = os.getenv("KIOSK_WHITELISTED_APPS", "").strip()
    required_apps = (
        [item.strip() for item in raw_apps.split(",") if item.strip()]
        if raw_apps
        else list(settings.test_data.kiosk_whitelisted_apps)
    )
    with allure.step(f"Verify {required_apps} exist in both Launcher Applications and SafeGuard Applications"):
        result = scout_page.verify_launcher_apps_match_safeguard(pin=pin, required_apps=required_apps)
        print(
            f"SafeGuard & Launcher both contain {result['matched_apps']} "
            f"(launcher={len(result['launcher_apps'])}, safeguard={len(result['safeguard_apps'])})"
        )


@allure.feature("SafeGuard")
@allure.story("When SafeGuard Activation is Off, restricted and enabled apps open without PIN prompt")
@pytest.mark.mobile
def test_safeguard_activation_off_no_pin_prompt(scout_page):
    """
    Test Steps:
        1. Open SafeGuard, ensure a restricted app (Calculator) and enabled app (Settings).
        2. Turn SafeGuard Activation Off (entering PIN 1234 + soft_right 362).
        3. Access restricted and enabled applications and observe.

    Expected Results:
        PIN screen should not be prompted when user tries to access applications.
    """
    with allure.step("Launch SafeGuard from Scout Setup tab"):
        scout_page.open_safeguard()

    with allure.step("Turn SafeGuard Activation Off and access Calculator & Settings without PIN prompt"):
        verified_apps = scout_page.verify_no_pin_prompt_when_activation_off(
            restricted_app=("Calculator", "com.android.calculator2"),
            enabled_app=("Settings", "com.android.settings"),
            pin="1234",
        )
        print(f"Accessed applications with SafeGuard Activation OFF (no PIN prompt): {verified_apps}")


@allure.feature("SafeGuard")
@allure.story("PIN screen is prompted when trying to change restricted Bluetooth status in Settings")
@pytest.mark.mobile
def test_safeguard_bluetooth_change_prompts_pin(scout_page):
    """
    Test Steps:
        1. Ensure SafeGuard Bluetooth restriction is enabled by user/precondition.
        2. Go to Menu > Settings > Bluetooth (Connected devices > Connection preferences > Bluetooth).
        3. Try to change Bluetooth status and observe.

    Expected Results:
        PIN screen should be prompted when user tries to access/change Bluetooth status.
    """
    with allure.step("Open Settings -> Bluetooth, toggle Bluetooth, and verify SafeGuard PIN prompt"):
        scout_page.verify_bluetooth_change_prompts_safeguard_pin()
        print("PIN screen prompted when attempting to change Bluetooth status.")


@allure.feature("SafeGuard")
@allure.story("PIN screen is prompted when accessing restricted USB transfer options from My Notifications")
@pytest.mark.mobile
def test_safeguard_usb_option_prompts_pin(scout_page):
    """
    Test Steps:
        1. Go to Homescreen > My Notifications.
        2. Select USB notification (Charging this device / USB file transfer turned on).
        3. Access Use USB to > Transfer files or any other option and observe.

    Expected Results:
        PIN screen should be prompted when user tries to access USB options.
    """
    with allure.step("Open My Notifications -> USB notification -> Use USB to and verify SafeGuard PIN prompt"):
        scout_page.verify_usb_option_prompts_safeguard_pin()
        print("PIN screen prompted when attempting to access USB options.")


@allure.feature("SafeGuard")
@allure.story("PIN screen is prompted when trying to change Wi-Fi status while SafeGuard is ON")
@pytest.mark.mobile
def test_safeguard_wifi_change_prompts_pin(scout_page):
    """
    Test Steps:
        1. Ensure SafeGuard is enabled on the device.
        2. Go to Menu > Settings > Network & internet > Internet (Wi-Fi).
        3. Try to change Wi-Fi status and observe.

    Expected Results:
        PIN screen should be prompted when user tries to change Wi-Fi status.
    """
    with allure.step("Open Settings -> Network & internet -> Internet, toggle Wi-Fi, and verify SafeGuard PIN prompt"):
        scout_page.verify_wifi_change_prompts_safeguard_pin()
        print("PIN screen prompted when attempting to change Wi-Fi status.")


@allure.feature("SafeGuard")
@allure.story("Restricted app PIN prompt follows Application PIN Timeout setting")
@pytest.mark.mobile
def test_safeguard_application_pin_timeout(scout_page):
    """
    Test Steps:
        1. Check SafeGuard Activation is ON (fail if OFF).
        2. Check Settings is restricted in SafeGuard -> Applications (fail if OFF).
        3. Check Application PIN Timeout setting (Immediate / 30 Seconds / 1 Minute).
        4. Homescreen > Open Settings > Enter PIN > Back to home screen > Access Settings
           before and after the configured timeout and verify PIN prompt behavior.

    Expected Results:
        SafeGuard PIN screen is prompted according to the Application PIN Timeout setting.
    """
    with allure.step("Verify SafeGuard ON, Settings restricted, and Application PIN Timeout behavior"):
        label, seconds = scout_page.verify_application_pin_timeout("Settings", "com.android.settings", pin="1234")
        print(f"Application PIN Timeout verified for {label!r} ({seconds}s).")


@allure.feature("Stealth Mode")
@allure.story("Open Scout -> Stealth Mode, modify Profile setting, and toggle Stealth Mode switch on device")
@pytest.mark.mobile
def test_stealth_mode_profile_and_toggle_on_device(scout_page):
    """
    Test Steps:
        1. Launch Sonim SCOUT -> Utilities -> Stealth Mode.
        2. Open Profile (`com.sonim.scout.stealthmode:id/activity_main_profile_layout`), check
           every provisioned Profile setting, and change Profile switches (`Also vibrate for calls` and `LED`).
        3. Return to Stealth Mode main screen, locate `Stealth Mode` switch
           (`com.sonim.scout.stealthmode:id/stealth_mode_switch`), enable Stealth Mode ON,
           verify Profile becomes disabled while Stealth Mode is active, and toggle OFF.

    Expected Results:
        Provisioned Stealth Mode Profile settings can be modified and Stealth Mode toggle works.
    """
    pin = (
        os.getenv("STEALTH_PIN", "").strip()
        or os.getenv("SAFEGUARD_DEFAULT_PIN", settings.test_data.safeguard_default_pin).strip()
        or "1234"
    )
    with allure.step("Open Stealth Mode on device, check all features, update Profile, and toggle Stealth Mode"):
        result = scout_page.verify_stealth_mode_profile_and_enable_mode(pin=pin)
        print(f"Stealth Mode device verification passed: {result}")


@allure.feature("Stealth Mode")
@allure.story("TC-64: Verify Android Settings is linked with Stealth Mode Profile when Stealth Mode is ON")
@pytest.mark.mobile
def test_stealth_mode_linked_with_settings_tc64_on_device(scout_page):
    """
    Test Steps:
        1. Launch Sonim SCOUT -> Utilities -> Stealth Mode (unlocking with PIN '1234' if needed).
        2. Open Profile and randomly change each volume slider (Media, Alarm, Ring, Notification)
           to a different value from its current value.
        3. Enable Stealth Mode ON (`com.sonim.scout.stealthmode:id/stealth_mode_switch`).
        4. Open Android Settings -> Sound & vibration while Stealth Mode is ON and verify every
           volume matches Stealth Mode Profile; fail on any mismatch, then restore Stealth Mode OFF.
    """
    pin = (
        os.getenv("STEALTH_PIN", "").strip()
        or os.getenv("SAFEGUARD_DEFAULT_PIN", settings.test_data.safeguard_default_pin).strip()
        or "1234"
    )
    with allure.step("Randomize Stealth Mode Profile volumes, enable Stealth Mode, and verify Android Settings"):
        result = scout_page.verify_stealth_mode_linked_with_settings(pin=pin)
        print(f"Stealth Mode linked with Android Settings verified: {result}")


@allure.feature("Stealth Mode")
@allure.story("TC-66: Verify user is able to view all options in Stealth Mode Settings")
@pytest.mark.mobile
def test_stealth_mode_settings_viewable_tc66_on_device(scout_page):
    """
    Test Steps:
        1. Launch Sonim SCOUT -> Utilities -> Stealth Mode (`new UiSelector().text("Stealth Mode")`).
        2. Open Settings (`com.sonim.scout.stealthmode:id/activity_main_settings_layout`).
        3. Verify all options (`Lock Stealth Mode`, `Set PIN`, `Vibrate on Stealth Mode`) and their
           switches/controls are visible and viewable.
    """
    with allure.step("Open Stealth Mode -> Settings and verify all Settings options are viewable"):
        result = scout_page.verify_stealth_mode_settings_viewable()
        print(f"Stealth Mode Settings options viewable on device: {result}")


@allure.feature("Call Screening")
@allure.story("TC-71: Enable Incoming Calls and verify Incoming Calls Setting menu options are accessible on device")
@pytest.mark.mobile
def test_call_screening_incoming_setting_tc71_on_device(scout_page):
    """
    Test Steps:
        1. Launch Sonim SCOUT -> Utilities -> Call Screening (`new UiSelector().text("Call Screening")`).
        2. Enable Incoming Calls (`com.sonim.scout.callscreening:id/setting_sw` instance 0).
        3. Tap `Incoming Calls`, verify `Incoming Calls Setting` and `Voicemail Settings` appear
           (without entering `Voicemail Settings`), then open `Incoming Calls Setting`
           (`com.sonim.scout.callscreening:id/title_list` instance 0).
        4. Verify all options (`Allow calls only from contacts`, `Block call list`, `Allow call list`)
           are visible and accessible, then return cleanly.
    """
    with allure.step("Open Call Screening, enable Incoming Calls, and verify Incoming Calls Setting options"):
        result = scout_page.verify_call_screening_incoming_setting_accessible_tc71()
        print(f"Call Screening TC-71 Incoming Calls Setting verified on device: {result}")


@allure.feature("Call Screening")
@allure.story("Select each of the three Incoming Call restriction rules on device and return cleanly")
@pytest.mark.mobile
def test_call_screening_select_all_incoming_rules_on_device(scout_page):
    """
    Test Steps:
        1. Launch Sonim SCOUT -> Utilities -> Call Screening (`new UiSelector().text("Call Screening")`).
        2. Ensure Incoming Calls switch (`com.sonim.scout.callscreening:id/setting_sw` instance 0) is enabled.
        3. Tap `Incoming Calls`, verify `Incoming Calls Setting` and `Voicemail Settings` appear
           (without entering `Voicemail Settings`), and open `Incoming Calls Setting`
           (`com.sonim.scout.callscreening:id/title_list` instance 0).
        4. Under `Please select a rule`, verify and set all 3 options one by one
           (`Allow calls only from contacts`, `Block call list`, `Allow call list`), confirming each
           selection takes effect when reopened, then restore the initial rule and navigate back cleanly.
    """
    with allure.step("Select and verify all three Incoming Call restriction rules on device"):
        result = scout_page.verify_and_select_all_incoming_call_rules_on_device()
        print(f"Call Screening Incoming Call rules selectable on device: {result}")


@allure.feature("Call Screening")
@allure.story("TC-73: Verify Allow calls only from contacts is selected by default under Incoming Calls Setting")
@pytest.mark.mobile
def test_call_screening_default_incoming_rule_tc73_on_device(scout_page):
    """
    Test Steps:
        1. Launch Sonim SCOUT -> Utilities -> Call Screening (`new UiSelector().text("Call Screening")`).
        2. Enable Incoming Calls (`com.sonim.scout.callscreening:id/setting_sw` instance 0).
        3. Tap `Incoming Calls` and open `Incoming Calls Setting`
           (`com.sonim.scout.callscreening:id/title_list` instance 0).
        4. Verify all three options are present and confirm `Allow calls only from contacts`
           is selected (`checked=true`) by default, then navigate back cleanly.
    """
    with allure.step("Verify Allow calls only from contacts is selected by default on device"):
        result = scout_page.verify_call_screening_default_incoming_rule_tc73()
        print(f"Call Screening TC-73 default Incoming Call rule verified on device: {result}")


@allure.feature("Call Screening")
@allure.story("TC-75: Enable/disable Outgoing Calls and verify Outgoing Calls Setting options on device")
@pytest.mark.mobile
def test_call_screening_outgoing_calls_tc75_on_device(scout_page):
    """
    Test Steps:
        1. Launch Sonim SCOUT -> Utilities -> Call Screening.
        2. Enable `Outgoing Calls` (`com.sonim.scout.callscreening:id/setting_sw` instance 1),
           handling first-time PermissionController role selection (2nd radio option, skipping
           `dont_ask_again`) if shown.
        3. Tap `Outgoing Calls`, open `Outgoing Calls Setting` (`title_list` instance 0), verify
           all rule options (`Allow calls only to contacts`, `Block call list`, `Allow call list`)
           are available, and return cleanly.
        4. Toggle `Outgoing Calls` OFF and confirm disabled (`checked=false`), then restore ON if
           initially enabled.
    """
    with allure.step("Enable/disable Outgoing Calls and verify Outgoing Calls Setting options on device"):
        result = scout_page.verify_call_screening_outgoing_calls_tc75()
        print(f"Call Screening TC-75 Outgoing Calls verified on device: {result}")


@allure.feature("Call Screening")
@allure.story("TC-74: Configure Incoming Calls with Allow calls only from contacts (rb_rule1) on device")
@pytest.mark.mobile
def test_call_screening_incoming_allow_contacts_tc74_on_device(scout_page):
    """
    Test Steps:
        1. Launch Sonim SCOUT -> Utilities -> Call Screening (`new UiSelector().text("Call Screening")`).
        2. Confirm `Incoming Calls` (`com.sonim.scout.callscreening:id/setting_sw` instance 0) state;
           if disabled, enable it and confirm it is enabled.
        3. Tap `Incoming Calls` and open `Incoming Calls Setting` (`title_list` instance 0).
        4. Locate `com.sonim.scout.callscreening:id/rb_rule1` (`Allow calls only from contacts`),
           set it, verify it is selected, and return to the device Home screen.
    """
    with allure.step("Enable Incoming Calls, set rb_rule1 (Allow calls only from contacts), and return Home"):
        result = scout_page.configure_incoming_call_allow_contacts_tc74()
        print(f"Call Screening TC-74 Incoming Calls configured on device: {result}")
