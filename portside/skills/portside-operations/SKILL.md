---
name: portside-operations
skill_type: skill
domain: connector
description: Operate Portside through its MCP tools. Use when reading or changing Portside records.
---

# Portside operations

Read before you change. Ask for approval before any write; delete only after the user confirms.

The connector wraps the `adb` command-line tool on the machine that serves it: the adb server
must see the device (USB or TLS) before any tool can reach it, and every call runs as a fixed
argv list with its stdin detached. Every host path (`dest`, `local`, `path`, `image_path`,
`zip_path`) must stay under the host root the operator set (`PORTSIDE_HOST_ROOT`); a path
outside it is refused.

## Inventory

- `portside_list_devices`: read. List the devices the adb server sees with serial, model, product and transport.
- `portside_get_props`: read. Read the device property table; keys narrows the getprop dump to those names.
- `portside_list_packages`: read. List installed packages; package_filter is -3 for third-party, -s for system or empty for all.
- `portside_get_package_info`: read. Read one package record: version, code, sizes, permissions and components.
- `portside_screencap`: destructive. Capture the framebuffer as PNG through the device and adb pull, refusing a stream that is not a PNG; dest writes the image to that host path instead of returning base64.
- `portside_logcat_tail`: read. Read the tail of the logcat buffer; lines caps the count and filter_specs is a whitespace-separated logcat filter expression; a token that reads as an adb option is refused.
- `portside_disk_usage`: read. Read the df filesystem table of the device.
- `portside_battery_state`: read. Read the dumpsys battery record: level, health, temperature and power source.
- `portside_pull_file`: destructive. Pull one device file to a host path; remote is required and dest defaults to the file name.

## Control

- `portside_shell`: destructive. Run one adb shell command on the device as a fixed argv list, never a shell string.
- `portside_input_tap`: destructive. Tap one screen point on the device.
- `portside_input_swipe`: destructive. Drag or swipe between two screen points over a duration in milliseconds.
- `portside_input_text`: destructive. Type text into the focused field of the device.
- `portside_keyevent`: destructive. Send one key event by name or keycode, such as BACK or KEYCODE_HOME.
- `portside_install_apk`: destructive. Install one host APK on the device; reinstall and grant_permissions map to adb install flags.
- `portside_push_file`: destructive. Push one host file to a device path.
- `portside_pm_disable`: destructive. Disable one package for user 0; reversible with pm_enable.
- `portside_pm_enable`: destructive. Re-enable one disabled package for user 0.
- `portside_uninstall_package`: destructive. Uninstall one package from the device; keep_data preserves its data for a later reinstall.
- `portside_clear_app_data`: destructive. Erase all data of one app package with pm clear.
- `portside_reboot_device`: destructive. Reboot the device; mode defaults to the system and may be bootloader or sideload.

## Pairing

- `portside_pair_device`: destructive. Pair the adb server with one wireless endpoint; addr names the pairing port, which differs from the connect port, and code is the six-to-eight-digit code the device shows.
- `portside_connect_device`: destructive. Register one wireless endpoint with the adb server and connect to it; the endpoint is the host:port the mDNS discovery reveals.
- `portside_disconnect_device`: destructive. Drop one wireless endpoint the adb server has registered.
- `portside_mdns_services`: read. List the mDNS services the adb server has discovered, each with its service name, transport and connect address.

## Fastboot and sideloading

A fastboot device never appears in `adb devices`; these tools validate their serial against `fastboot devices`, and `sideload` validates against the sideload state of `adb devices`.

- `portside_fastboot_devices`: read. List the devices the fastboot host sees, each with its serial and state.
- `portside_fastboot_flash`: destructive. Write one host image to one device partition; the write is irreversible and the image must exist under the host root.
- `portside_fastboot_erase`: destructive. Erase one device partition; the erase is irreversible.
- `portside_fastboot_boot`: destructive. Boot one host image once without flashing it; the device runs the image until its next reboot.
- `portside_fastboot_reboot`: destructive. Reboot a fastboot device; mode may be bootloader to answer in the bootloader.
- `portside_sideload`: destructive. Sideload one host zip to a device in sideload mode, such as a recovery ROM from TWRP.
