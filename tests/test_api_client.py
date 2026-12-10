"""Tests of the Adb Manager client logic. SDK behavior is tested by the SDK plugin."""

from unittest.mock import MagicMock

import pytest

from adb_manager.api_client import Api

# (method, HTTP verb, path as sent, arguments)
OPERATIONS = (
    ("list_devices", "get", "/inventory/devices", {}),
    ("get_props", "get", "/inventory/devices/1/props", {"serial": "1"}),
    ("list_packages", "get", "/inventory/devices/1/packages", {"serial": "1"}),
    ("get_package_info", "get", "/inventory/devices/1/packages/1", {"serial": "1", "package": "1"}),
    ("screencap", "get", "/inventory/devices/1/screencap", {"serial": "1"}),
    ("logcat_tail", "get", "/inventory/devices/1/logcat", {"serial": "1"}),
    ("disk_usage", "get", "/inventory/devices/1/df", {"serial": "1"}),
    ("battery_state", "get", "/inventory/devices/1/battery", {"serial": "1"}),
    ("pull_file", "get", "/inventory/devices/1/file", {"serial": "1"}),
    ("shell", "post", "/control/devices/1/shell", {"serial": "1", "command": []}),
    ("input_tap", "post", "/control/devices/1/input/tap", {"serial": "1", "x": 1, "y": 1}),
    ("input_swipe", "post", "/control/devices/1/input/swipe", {"serial": "1", "x1": 1, "y1": 1, "x2": 1, "y2": 1}),
    ("input_text", "post", "/control/devices/1/input/text", {"serial": "1", "text": "x"}),
    ("keyevent", "post", "/control/devices/1/input/keyevent", {"serial": "1", "key": "x"}),
    ("install_apk", "post", "/control/devices/1/install", {"serial": "1", "path": "x"}),
    ("push_file", "post", "/control/devices/1/push", {"serial": "1", "local": "x", "remote": "x"}),
    ("pm_disable", "post", "/control/devices/1/pm/disable", {"serial": "1", "package": "x"}),
    ("pm_enable", "post", "/control/devices/1/pm/enable", {"serial": "1", "package": "x"}),
    ("uninstall_package", "delete", "/control/devices/1/packages/1", {"serial": "1", "package": "1"}),
    ("clear_app_data", "post", "/control/devices/1/pm/clear", {"serial": "1", "package": "x"}),
    ("reboot_device", "post", "/control/devices/1/reboot", {"serial": "1"}),
)


# spec: CONN-ADB-MANAGER-R001
@pytest.mark.spec("CONN-ADB-MANAGER-R001")
@pytest.mark.parametrize(("name", "verb", "path", "arguments"), OPERATIONS)
def test_each_operation_calls_its_endpoint(name, verb, path, arguments):
    http = MagicMock()
    getattr(Api(http), name)(**arguments)
    call = getattr(http, verb)
    call.assert_called_once()
    assert call.call_args.args[0] == path


def test_the_class_holds_one_public_method_per_operation():
    public = sorted(name for name in vars(Api) if not name.startswith("_"))
    assert public == sorted(name for name, *_ in OPERATIONS)
