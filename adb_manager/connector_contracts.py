"""What the Adb Manager surface declares: tool use, links, data locations and roles.

The SDK serves these as the `ontology://` contracts resource and answers "how
do I do task X" from them. Every tool is called by a step and named by a link.
"""

from scion_sdk.surface_contracts import BusinessRole, DataLocation, Refusal, SurfaceLink, ToolStep, ToolUseContract

CONTRACTS = (
    ToolUseContract(
        "adb-manager-inventory",
        (
            ToolStep("adb_manager_list_devices", params=(), result=("id",)),
            ToolStep("adb_manager_get_props", params=("serial",), result=("id",), refusals=(Refusal("NOT_FOUND", "no record matches the path arguments"),)),
            ToolStep("adb_manager_list_packages", params=("serial",), result=("id",), refusals=(Refusal("NOT_FOUND", "no record matches the path arguments"),)),
            ToolStep("adb_manager_get_package_info", params=("serial", "package"), result=("id",), refusals=(Refusal("NOT_FOUND", "no record matches the path arguments"),)),
            ToolStep("adb_manager_screencap", params=("serial",), result=("id",), refusals=(Refusal("NOT_FOUND", "no record matches the path arguments"),)),
            ToolStep("adb_manager_logcat_tail", params=("serial",), result=("id",), refusals=(Refusal("NOT_FOUND", "no record matches the path arguments"),)),
            ToolStep("adb_manager_disk_usage", params=("serial",), result=("id",), refusals=(Refusal("NOT_FOUND", "no record matches the path arguments"),)),
            ToolStep("adb_manager_battery_state", params=("serial",), result=("id",), refusals=(Refusal("NOT_FOUND", "no record matches the path arguments"),)),
            ToolStep("adb_manager_pull_file", params=("serial",), result=("id",), refusals=(Refusal("NOT_FOUND", "no record matches the path arguments"),)),
        ),
    ),
    ToolUseContract(
        "adb-manager-control",
        (
            ToolStep("adb_manager_shell", params=("serial", "command"), result=("id",), refusals=(Refusal("NOT_FOUND", "no record matches the path arguments"),)),
            ToolStep("adb_manager_input_tap", params=("serial", "x", "y"), result=("id",), refusals=(Refusal("NOT_FOUND", "no record matches the path arguments"),)),
            ToolStep("adb_manager_input_swipe", params=("serial", "x1", "y1", "x2", "y2"), result=("id",), refusals=(Refusal("NOT_FOUND", "no record matches the path arguments"),)),
            ToolStep("adb_manager_input_text", params=("serial", "text"), result=("id",), refusals=(Refusal("NOT_FOUND", "no record matches the path arguments"),)),
            ToolStep("adb_manager_keyevent", params=("serial", "key"), result=("id",), refusals=(Refusal("NOT_FOUND", "no record matches the path arguments"),)),
            ToolStep("adb_manager_install_apk", params=("serial", "path"), result=("id",), refusals=(Refusal("NOT_FOUND", "no record matches the path arguments"),)),
            ToolStep("adb_manager_push_file", params=("serial", "local", "remote"), result=("id",), refusals=(Refusal("NOT_FOUND", "no record matches the path arguments"),)),
            ToolStep("adb_manager_pm_disable", params=("serial", "package"), result=("id",), refusals=(Refusal("NOT_FOUND", "no record matches the path arguments"),)),
            ToolStep("adb_manager_pm_enable", params=("serial", "package"), result=("id",), refusals=(Refusal("NOT_FOUND", "no record matches the path arguments"),)),
            ToolStep("adb_manager_uninstall_package", params=("serial", "package"), result=("id",), refusals=(Refusal("NOT_FOUND", "no record matches the path arguments"),)),
            ToolStep("adb_manager_clear_app_data", params=("serial", "package"), result=("id",), refusals=(Refusal("NOT_FOUND", "no record matches the path arguments"),)),
            ToolStep("adb_manager_reboot_device", params=("serial",), result=("id",), refusals=(Refusal("NOT_FOUND", "no record matches the path arguments"),)),
        ),
    ),
)
LINKS = (
    SurfaceLink(
        "adb-manager-inventory",
        tools=("adb_manager_list_devices", "adb_manager_get_props", "adb_manager_list_packages", "adb_manager_get_package_info", "adb_manager_screencap", "adb_manager_logcat_tail", "adb_manager_disk_usage", "adb_manager_battery_state", "adb_manager_pull_file"),
        prompts=("adb-manager-operator", "adb-manager-steward"),
        skills=("adb-manager-operations",),
    ),
    SurfaceLink(
        "adb-manager-control",
        tools=("adb_manager_shell", "adb_manager_input_tap", "adb_manager_input_swipe", "adb_manager_input_text", "adb_manager_keyevent", "adb_manager_install_apk", "adb_manager_push_file", "adb_manager_pm_disable", "adb_manager_pm_enable", "adb_manager_uninstall_package", "adb_manager_clear_app_data", "adb_manager_reboot_device"),
        prompts=("adb-manager-operator", "adb-manager-steward"),
        skills=("adb-manager-operations",),
    ),
)
LOCATIONS = (DataLocation("adb_manager_packages", ("AdbManagerItem",), "ADB_MANAGER_BASE_URL", "adb_manager_get_package_info", federation_key="id"),)
ROLES = (BusinessRole("steward", tasks=("adb-manager-inventory", "adb-manager-control")),)
