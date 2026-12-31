"""What the Portside surface declares: tool use, links, data locations and roles.

The SDK serves these as the `ontology://` contracts resource and answers "how
do I do task X" from them. Every tool is called by a step and named by a link.
The refusal codes of each step are the codes the client really raises; they are
written inline because the surface audit reads this module as syntax, not import.
"""

from scion_sdk.surface_contracts import (
    BusinessRole,
    DataLocation,
    Refusal,
    SurfaceLink,
    ToolStep,
    ToolUseContract,
)

#: Row: CONN-PORTSIDE-R004 (as amended 2026-12-28): the effect follows
#: the verb. The connector-effects gate reads this table itself: every read
#: of the served surface is declared here, and every write-verb operation
#: carries the SDK's destructive declaration on its method instead.
EFFECTS = {
    "portside_list_devices": "read",
    "portside_get_props": "read",
    "portside_list_packages": "read",
    "portside_get_package_info": "read",
    "portside_logcat_tail": "read",
    "portside_disk_usage": "read",
    "portside_battery_state": "read",
    "portside_mdns_services": "read",
    "portside_fastboot_devices": "read",
}

CONTRACTS = (
    ToolUseContract(
        "portside-inventory",
        (
            ToolStep("portside_list_devices", params=(), result=("devices",)),
            ToolStep(
                "portside_get_props",
                params=("serial",),
                result=("probes",),
                refusals=(
                    Refusal(
                        "DEVICE_NOT_FOUND",
                        "the serial names no device the adb server holds",
                    ),
                    Refusal(
                        "DEVICE_NOT_READY",
                        "the device is attached but not in the ready state",
                    ),
                ),
            ),
            ToolStep(
                "portside_list_packages",
                params=("serial",),
                result=("packages",),
                refusals=(
                    Refusal(
                        "DEVICE_NOT_FOUND",
                        "the serial names no device the adb server holds",
                    ),
                    Refusal(
                        "DEVICE_NOT_READY",
                        "the device is attached but not in the ready state",
                    ),
                    Refusal(
                        "BAD_PACKAGE_FILTER",
                        "the package filter is not a known flag or name",
                    ),
                ),
            ),
            ToolStep(
                "portside_get_package_info",
                params=("serial", "package"),
                result=("package",),
                refusals=(
                    Refusal(
                        "DEVICE_NOT_FOUND",
                        "the serial names no device the adb server holds",
                    ),
                    Refusal(
                        "DEVICE_NOT_READY",
                        "the device is attached but not in the ready state",
                    ),
                    Refusal(
                        "BAD_PACKAGE",
                        "the package name is not a plain Android package id",
                    ),
                ),
            ),
            ToolStep(
                "portside_screencap",
                params=("serial",),
                result=("bytes", "mime", "magic_valid"),
                refusals=(
                    Refusal(
                        "DEVICE_NOT_FOUND",
                        "the serial names no device the adb server holds",
                    ),
                    Refusal(
                        "DEVICE_NOT_READY",
                        "the device is attached but not in the ready state",
                    ),
                    Refusal(
                        "CORRUPT_CAPTURE",
                        "the capture stream is not a PNG: its magic or IEND tail is missing",
                    ),
                    Refusal(
                        "DEST_UNWRITABLE", "the destination host path cannot be written"
                    ),
                    Refusal(
                        "HOST_PATH_OUTSIDE_ROOT",
                        "the host path resolves outside the host root",
                    ),
                ),
            ),
            ToolStep(
                "portside_logcat_tail",
                params=("serial",),
                result=("text",),
                refusals=(
                    Refusal(
                        "DEVICE_NOT_FOUND",
                        "the serial names no device the adb server holds",
                    ),
                    Refusal(
                        "DEVICE_NOT_READY",
                        "the device is attached but not in the ready state",
                    ),
                    Refusal(
                        "BAD_FILTER_SPEC",
                        "a logcat filter token reads as an adb option",
                    ),
                ),
            ),
            ToolStep(
                "portside_disk_usage",
                params=("serial",),
                result=("text",),
                refusals=(
                    Refusal(
                        "DEVICE_NOT_FOUND",
                        "the serial names no device the adb server holds",
                    ),
                    Refusal(
                        "DEVICE_NOT_READY",
                        "the device is attached but not in the ready state",
                    ),
                ),
            ),
            ToolStep(
                "portside_battery_state",
                params=("serial",),
                result=("observations",),
                refusals=(
                    Refusal(
                        "DEVICE_NOT_FOUND",
                        "the serial names no device the adb server holds",
                    ),
                    Refusal(
                        "DEVICE_NOT_READY",
                        "the device is attached but not in the ready state",
                    ),
                ),
            ),
            ToolStep(
                "portside_pull_file",
                params=("serial", "remote"),
                result=("path",),
                refusals=(
                    Refusal(
                        "DEVICE_NOT_FOUND",
                        "the serial names no device the adb server holds",
                    ),
                    Refusal(
                        "DEVICE_NOT_READY",
                        "the device is attached but not in the ready state",
                    ),
                    Refusal("REMOTE_REQUIRED", "the remote device path is missing"),
                    Refusal("BAD_DEST", "the host destination cannot be derived"),
                    Refusal(
                        "HOST_PATH_OUTSIDE_ROOT",
                        "the host path resolves outside the host root",
                    ),
                ),
            ),
        ),
        "Read the device inventory: props, packages, package info, screen, log, disk, battery and one file.",
    ),
    ToolUseContract(
        "portside-control",
        (
            ToolStep(
                "portside_shell",
                params=("serial", "command"),
                result=("output",),
                refusals=(
                    Refusal(
                        "DEVICE_NOT_FOUND",
                        "the serial names no device the adb server holds",
                    ),
                    Refusal(
                        "DEVICE_NOT_READY",
                        "the device is attached but not in the ready state",
                    ),
                    Refusal("EMPTY_COMMAND", "the command holds no token"),
                ),
            ),
            ToolStep(
                "portside_input_tap",
                params=("serial", "x", "y"),
                result=("output",),
                refusals=(
                    Refusal(
                        "DEVICE_NOT_FOUND",
                        "the serial names no device the adb server holds",
                    ),
                    Refusal(
                        "DEVICE_NOT_READY",
                        "the device is attached but not in the ready state",
                    ),
                ),
            ),
            ToolStep(
                "portside_input_swipe",
                params=("serial", "x1", "y1", "x2", "y2"),
                result=("output",),
                refusals=(
                    Refusal(
                        "DEVICE_NOT_FOUND",
                        "the serial names no device the adb server holds",
                    ),
                    Refusal(
                        "DEVICE_NOT_READY",
                        "the device is attached but not in the ready state",
                    ),
                ),
            ),
            ToolStep(
                "portside_input_text",
                params=("serial", "text"),
                result=("output",),
                refusals=(
                    Refusal(
                        "DEVICE_NOT_FOUND",
                        "the serial names no device the adb server holds",
                    ),
                    Refusal(
                        "DEVICE_NOT_READY",
                        "the device is attached but not in the ready state",
                    ),
                ),
            ),
            ToolStep(
                "portside_keyevent",
                params=("serial", "key"),
                result=("output",),
                refusals=(
                    Refusal(
                        "DEVICE_NOT_FOUND",
                        "the serial names no device the adb server holds",
                    ),
                    Refusal(
                        "DEVICE_NOT_READY",
                        "the device is attached but not in the ready state",
                    ),
                    Refusal("BAD_KEYEVENT", "the key event is not a plain token"),
                ),
            ),
            ToolStep(
                "portside_install_apk",
                params=("serial", "path"),
                result=("output",),
                refusals=(
                    Refusal(
                        "DEVICE_NOT_FOUND",
                        "the serial names no device the adb server holds",
                    ),
                    Refusal(
                        "DEVICE_NOT_READY",
                        "the device is attached but not in the ready state",
                    ),
                    Refusal("FILE_NOT_FOUND", "the host file does not exist"),
                    Refusal(
                        "HOST_PATH_OUTSIDE_ROOT",
                        "the host path resolves outside the host root",
                    ),
                ),
            ),
            ToolStep(
                "portside_push_file",
                params=("serial", "local", "remote"),
                result=("output",),
                refusals=(
                    Refusal(
                        "DEVICE_NOT_FOUND",
                        "the serial names no device the adb server holds",
                    ),
                    Refusal(
                        "DEVICE_NOT_READY",
                        "the device is attached but not in the ready state",
                    ),
                    Refusal("FILE_NOT_FOUND", "the host file does not exist"),
                    Refusal(
                        "HOST_PATH_OUTSIDE_ROOT",
                        "the host path resolves outside the host root",
                    ),
                ),
            ),
            ToolStep(
                "portside_pm_disable",
                params=("serial", "package"),
                result=("output",),
                refusals=(
                    Refusal(
                        "DEVICE_NOT_FOUND",
                        "the serial names no device the adb server holds",
                    ),
                    Refusal(
                        "DEVICE_NOT_READY",
                        "the device is attached but not in the ready state",
                    ),
                    Refusal(
                        "BAD_PACKAGE",
                        "the package name is not a plain Android package id",
                    ),
                ),
            ),
            ToolStep(
                "portside_pm_enable",
                params=("serial", "package"),
                result=("output",),
                refusals=(
                    Refusal(
                        "DEVICE_NOT_FOUND",
                        "the serial names no device the adb server holds",
                    ),
                    Refusal(
                        "DEVICE_NOT_READY",
                        "the device is attached but not in the ready state",
                    ),
                    Refusal(
                        "BAD_PACKAGE",
                        "the package name is not a plain Android package id",
                    ),
                ),
            ),
            ToolStep(
                "portside_uninstall_package",
                params=("serial", "package"),
                result=("output",),
                refusals=(
                    Refusal(
                        "DEVICE_NOT_FOUND",
                        "the serial names no device the adb server holds",
                    ),
                    Refusal(
                        "DEVICE_NOT_READY",
                        "the device is attached but not in the ready state",
                    ),
                    Refusal(
                        "BAD_PACKAGE",
                        "the package name is not a plain Android package id",
                    ),
                ),
            ),
            ToolStep(
                "portside_clear_app_data",
                params=("serial", "package"),
                result=("output",),
                refusals=(
                    Refusal(
                        "DEVICE_NOT_FOUND",
                        "the serial names no device the adb server holds",
                    ),
                    Refusal(
                        "DEVICE_NOT_READY",
                        "the device is attached but not in the ready state",
                    ),
                    Refusal(
                        "BAD_PACKAGE",
                        "the package name is not a plain Android package id",
                    ),
                ),
            ),
            ToolStep(
                "portside_reboot_device",
                params=("serial",),
                result=("output",),
                refusals=(
                    Refusal(
                        "DEVICE_NOT_FOUND",
                        "the serial names no device the adb server holds",
                    ),
                    Refusal(
                        "DEVICE_NOT_READY",
                        "the device is attached but not in the ready state",
                    ),
                    Refusal("BAD_REBOOT_MODE", "the reboot mode is unknown to adb"),
                ),
            ),
        ),
        "Drive the device: shell, input, install, push, pm disable and enable, and the confirmed operations; every write-verb operation confirms through the SDK guard.",
    ),
    ToolUseContract(
        "portside-pairing",
        (
            ToolStep(
                "portside_pair_device",
                params=("addr", "code"),
                result=("output",),
                refusals=(
                    Refusal(
                        "BAD_ENDPOINT",
                        "the endpoint is not a host:port address adb can dial",
                    ),
                    Refusal(
                        "BAD_PAIRING_CODE",
                        "the pairing code is not six to eight digits",
                    ),
                ),
            ),
            ToolStep(
                "portside_connect_device",
                params=("addr",),
                result=("output",),
                refusals=(
                    Refusal(
                        "BAD_ENDPOINT",
                        "the endpoint is not a host:port address adb can dial",
                    ),
                ),
            ),
            ToolStep(
                "portside_disconnect_device",
                params=("addr",),
                result=("output",),
                refusals=(
                    Refusal(
                        "BAD_ENDPOINT",
                        "the endpoint is not a host:port address adb can dial",
                    ),
                ),
            ),
            ToolStep("portside_mdns_services", params=(), result=("services",)),
        ),
        "Pair, connect and disconnect wireless endpoints and read the mDNS discovery the adb server holds.",
    ),
    ToolUseContract(
        "portside-fastboot",
        (
            ToolStep("portside_fastboot_devices", params=(), result=("devices",)),
            ToolStep(
                "portside_fastboot_flash",
                params=("serial", "partition", "image_path"),
                result=("output",),
                refusals=(
                    Refusal(
                        "DEVICE_NOT_FOUND",
                        "the serial names no device the fastboot host holds",
                    ),
                    Refusal(
                        "DEVICE_NOT_READY",
                        "the device is attached but not in fastboot mode",
                    ),
                    Refusal("BAD_PARTITION", "the partition name is not a plain token"),
                    Refusal("FILE_NOT_FOUND", "the host image does not exist"),
                    Refusal(
                        "HOST_PATH_OUTSIDE_ROOT",
                        "the host path resolves outside the host root",
                    ),
                ),
            ),
            ToolStep(
                "portside_fastboot_erase",
                params=("serial", "partition"),
                result=("output",),
                refusals=(
                    Refusal(
                        "DEVICE_NOT_FOUND",
                        "the serial names no device the fastboot host holds",
                    ),
                    Refusal(
                        "DEVICE_NOT_READY",
                        "the device is attached but not in fastboot mode",
                    ),
                    Refusal("BAD_PARTITION", "the partition name is not a plain token"),
                ),
            ),
            ToolStep(
                "portside_fastboot_boot",
                params=("serial", "image_path"),
                result=("output",),
                refusals=(
                    Refusal(
                        "DEVICE_NOT_FOUND",
                        "the serial names no device the fastboot host holds",
                    ),
                    Refusal(
                        "DEVICE_NOT_READY",
                        "the device is attached but not in fastboot mode",
                    ),
                    Refusal("FILE_NOT_FOUND", "the host image does not exist"),
                    Refusal(
                        "HOST_PATH_OUTSIDE_ROOT",
                        "the host path resolves outside the host root",
                    ),
                ),
            ),
            ToolStep(
                "portside_fastboot_reboot",
                params=("serial",),
                result=("output",),
                refusals=(
                    Refusal(
                        "DEVICE_NOT_FOUND",
                        "the serial names no device the fastboot host holds",
                    ),
                    Refusal(
                        "DEVICE_NOT_READY",
                        "the device is attached but not in fastboot mode",
                    ),
                    Refusal(
                        "BAD_REBOOT_MODE", "the reboot mode is unknown to fastboot"
                    ),
                ),
            ),
            ToolStep(
                "portside_sideload",
                params=("serial", "zip_path"),
                result=("output",),
                refusals=(
                    Refusal(
                        "DEVICE_NOT_FOUND",
                        "the serial names no device the adb server holds",
                    ),
                    Refusal(
                        "DEVICE_NOT_READY",
                        "the device is attached but not in sideload mode",
                    ),
                    Refusal("FILE_NOT_FOUND", "the host zip does not exist"),
                    Refusal(
                        "HOST_PATH_OUTSIDE_ROOT",
                        "the host path resolves outside the host root",
                    ),
                ),
            ),
        ),
        "List, flash, erase, boot and reboot the fastboot device and sideload a recovery zip; every write-verb operation confirms through the SDK guard.",
    ),
)
LINKS = (
    SurfaceLink(
        "portside-inventory",
        tools=(
            "portside_list_devices",
            "portside_get_props",
            "portside_list_packages",
            "portside_get_package_info",
            "portside_screencap",
            "portside_logcat_tail",
            "portside_disk_usage",
            "portside_battery_state",
            "portside_pull_file",
        ),
        prompts=("portside-operator", "portside-steward"),
        skills=("portside-operations",),
    ),
    SurfaceLink(
        "portside-control",
        tools=(
            "portside_shell",
            "portside_input_tap",
            "portside_input_swipe",
            "portside_input_text",
            "portside_keyevent",
            "portside_install_apk",
            "portside_push_file",
            "portside_pm_disable",
            "portside_pm_enable",
            "portside_uninstall_package",
            "portside_clear_app_data",
            "portside_reboot_device",
        ),
        prompts=("portside-operator", "portside-steward"),
        skills=("portside-operations",),
    ),
    SurfaceLink(
        "portside-pairing",
        tools=(
            "portside_pair_device",
            "portside_connect_device",
            "portside_disconnect_device",
            "portside_mdns_services",
        ),
        prompts=("portside-operator", "portside-steward"),
        skills=("portside-operations",),
    ),
    SurfaceLink(
        "portside-fastboot",
        tools=(
            "portside_fastboot_devices",
            "portside_fastboot_flash",
            "portside_fastboot_erase",
            "portside_fastboot_boot",
            "portside_fastboot_reboot",
            "portside_sideload",
        ),
        prompts=("portside-operator", "portside-steward"),
        skills=("portside-operations",),
    ),
)
LOCATIONS = (
    DataLocation(
        "portside-devices",
        ("AndroidDevice",),
        "adb-server",
        "portside_list_devices",
        federation_key="serial",
    ),
    DataLocation(
        "portside-packages",
        ("AppPackage",),
        "adb-server",
        "portside_list_packages",
        federation_key="package",
    ),
    DataLocation(
        "portside-probes",
        ("DeviceProbe",),
        "adb-server",
        "portside_get_props",
        federation_key="serial",
    ),
    DataLocation(
        "portside-observations",
        ("DeviceObservation",),
        "adb-server",
        "portside_battery_state",
        federation_key="serial",
    ),
)
ROLES = (
    BusinessRole(
        "steward",
        tasks=(
            "portside-inventory",
            "portside-control",
            "portside-pairing",
            "portside-fastboot",
        ),
    ),
)
