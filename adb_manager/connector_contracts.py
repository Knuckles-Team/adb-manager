"""What the Adb Manager surface declares: tool use, links, data locations and roles.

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

#: Row: CONN-ADB-MANAGER-R004 (as amended 2026-12-28): the effect follows
#: the verb. The connector-effects gate reads this table itself: every read
#: of the served surface is declared here, and every write-verb operation
#: carries the SDK's destructive declaration on its method instead.
EFFECTS = {
    "adb_manager_list_devices": "read",
    "adb_manager_get_props": "read",
    "adb_manager_list_packages": "read",
    "adb_manager_get_package_info": "read",
    "adb_manager_logcat_tail": "read",
    "adb_manager_disk_usage": "read",
    "adb_manager_battery_state": "read",
    "adb_manager_mdns_services": "read",
    "adb_manager_fastboot_devices": "read",
}

CONTRACTS = (
    ToolUseContract(
        "adb-manager-inventory",
        (
            ToolStep("adb_manager_list_devices", params=(), result=("devices",)),
            ToolStep(
                "adb_manager_get_props",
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
                "adb_manager_list_packages",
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
                "adb_manager_get_package_info",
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
                "adb_manager_screencap",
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
                "adb_manager_logcat_tail",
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
                "adb_manager_disk_usage",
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
                "adb_manager_battery_state",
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
                "adb_manager_pull_file",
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
        "adb-manager-control",
        (
            ToolStep(
                "adb_manager_shell",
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
                "adb_manager_input_tap",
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
                "adb_manager_input_swipe",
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
                "adb_manager_input_text",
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
                "adb_manager_keyevent",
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
                "adb_manager_install_apk",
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
                "adb_manager_push_file",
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
                "adb_manager_pm_disable",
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
                "adb_manager_pm_enable",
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
                "adb_manager_uninstall_package",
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
                "adb_manager_clear_app_data",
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
                "adb_manager_reboot_device",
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
        "adb-manager-pairing",
        (
            ToolStep(
                "adb_manager_pair_device",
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
                "adb_manager_connect_device",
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
                "adb_manager_disconnect_device",
                params=("addr",),
                result=("output",),
                refusals=(
                    Refusal(
                        "BAD_ENDPOINT",
                        "the endpoint is not a host:port address adb can dial",
                    ),
                ),
            ),
            ToolStep("adb_manager_mdns_services", params=(), result=("services",)),
        ),
        "Pair, connect and disconnect wireless endpoints and read the mDNS discovery the adb server holds.",
    ),
    ToolUseContract(
        "adb-manager-fastboot",
        (
            ToolStep("adb_manager_fastboot_devices", params=(), result=("devices",)),
            ToolStep(
                "adb_manager_fastboot_flash",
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
                "adb_manager_fastboot_erase",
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
                "adb_manager_fastboot_boot",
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
                "adb_manager_fastboot_reboot",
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
                "adb_manager_sideload",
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
        "adb-manager-inventory",
        tools=(
            "adb_manager_list_devices",
            "adb_manager_get_props",
            "adb_manager_list_packages",
            "adb_manager_get_package_info",
            "adb_manager_screencap",
            "adb_manager_logcat_tail",
            "adb_manager_disk_usage",
            "adb_manager_battery_state",
            "adb_manager_pull_file",
        ),
        prompts=("adb-manager-operator", "adb-manager-steward"),
        skills=("adb-manager-operations",),
    ),
    SurfaceLink(
        "adb-manager-control",
        tools=(
            "adb_manager_shell",
            "adb_manager_input_tap",
            "adb_manager_input_swipe",
            "adb_manager_input_text",
            "adb_manager_keyevent",
            "adb_manager_install_apk",
            "adb_manager_push_file",
            "adb_manager_pm_disable",
            "adb_manager_pm_enable",
            "adb_manager_uninstall_package",
            "adb_manager_clear_app_data",
            "adb_manager_reboot_device",
        ),
        prompts=("adb-manager-operator", "adb-manager-steward"),
        skills=("adb-manager-operations",),
    ),
    SurfaceLink(
        "adb-manager-pairing",
        tools=(
            "adb_manager_pair_device",
            "adb_manager_connect_device",
            "adb_manager_disconnect_device",
            "adb_manager_mdns_services",
        ),
        prompts=("adb-manager-operator", "adb-manager-steward"),
        skills=("adb-manager-operations",),
    ),
    SurfaceLink(
        "adb-manager-fastboot",
        tools=(
            "adb_manager_fastboot_devices",
            "adb_manager_fastboot_flash",
            "adb_manager_fastboot_erase",
            "adb_manager_fastboot_boot",
            "adb_manager_fastboot_reboot",
            "adb_manager_sideload",
        ),
        prompts=("adb-manager-operator", "adb-manager-steward"),
        skills=("adb-manager-operations",),
    ),
)
LOCATIONS = (
    DataLocation(
        "adb-manager-devices",
        ("AndroidDevice",),
        "adb-server",
        "adb_manager_list_devices",
        federation_key="serial",
    ),
    DataLocation(
        "adb-manager-packages",
        ("AppPackage",),
        "adb-server",
        "adb_manager_list_packages",
        federation_key="package",
    ),
    DataLocation(
        "adb-manager-probes",
        ("DeviceProbe",),
        "adb-server",
        "adb_manager_get_props",
        federation_key="serial",
    ),
    DataLocation(
        "adb-manager-observations",
        ("DeviceObservation",),
        "adb-server",
        "adb_manager_battery_state",
        federation_key="serial",
    ),
)
ROLES = (
    BusinessRole(
        "steward",
        tasks=(
            "adb-manager-inventory",
            "adb-manager-control",
            "adb-manager-pairing",
            "adb-manager-fastboot",
        ),
    ),
)
