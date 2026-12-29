"""Tests of the Adb Manager client logic. SDK behavior is tested by the SDK plugin."""

from pathlib import Path
from unittest.mock import MagicMock

import pytest
from scion_sdk.mcp.destructive import is_declared_destructive

from adb_manager.adb_cli import SIDELOAD_STATES, AdbError
from adb_manager.api_client import (
    IMAGE_TIMEOUT,
    INSTALL_TIMEOUT,
    SCREENCAP_DEVICE_PATH,
    Api,
)

SERIAL = "emulator-5554"
PKG = "com.example.app"
REMOTE = "/sdcard/example.png"

# (method, arguments, the adb call it must make: (adb method, argv, kwargs))
OPERATIONS = (
    ("list_devices", {}, ("devices", (), {})),
    ("get_props", {"serial": SERIAL}, ("run", ("-s", SERIAL, "shell", "getprop"), {})),
    (
        "list_packages",
        {"serial": SERIAL},
        ("run", ("-s", SERIAL, "shell", "pm", "list", "packages"), {}),
    ),
    (
        "get_package_info",
        {"serial": SERIAL, "package": PKG},
        ("run", ("-s", SERIAL, "shell", "dumpsys", "package", PKG), {}),
    ),
    (
        "screencap",
        {"serial": SERIAL, "dest": "capture.png"},
        (
            "run",
            ("-s", SERIAL, "pull", SCREENCAP_DEVICE_PATH, "{root}/capture.png"),
            {},
        ),
    ),
    (
        "logcat_tail",
        {"serial": SERIAL},
        ("run", ("-s", SERIAL, "logcat", "-d", "-t", "200"), {}),
    ),
    ("disk_usage", {"serial": SERIAL}, ("run", ("-s", SERIAL, "shell", "df"), {})),
    (
        "battery_state",
        {"serial": SERIAL},
        ("run", ("-s", SERIAL, "shell", "dumpsys", "battery"), {}),
    ),
    (
        "pull_file",
        {"serial": SERIAL, "remote": REMOTE},
        ("run", ("-s", SERIAL, "pull", REMOTE, "{root}/example.png"), {}),
    ),
    (
        "shell",
        {"serial": SERIAL, "command": ["pm", "list", "packages"]},
        ("run", ("-s", SERIAL, "shell", "pm", "list", "packages"), {}),
    ),
    (
        "input_tap",
        {"serial": SERIAL, "x": 1, "y": 2},
        ("run", ("-s", SERIAL, "shell", "input", "tap", "1", "2"), {}),
    ),
    (
        "input_swipe",
        {"serial": SERIAL, "x1": 1, "y1": 2, "x2": 3, "y2": 4},
        ("run", ("-s", SERIAL, "shell", "input", "swipe", "1", "2", "3", "4"), {}),
    ),
    (
        "input_text",
        {"serial": SERIAL, "text": "hello"},
        ("run", ("-s", SERIAL, "shell", "input", "text", "hello"), {}),
    ),
    (
        "keyevent",
        {"serial": SERIAL, "key": "BACK"},
        ("run", ("-s", SERIAL, "shell", "input", "keyevent", "BACK"), {}),
    ),
    (
        "install_apk",
        {"serial": SERIAL, "path": "{apk}"},
        ("run", ("-s", SERIAL, "install", "{apk}"), {"timeout": INSTALL_TIMEOUT}),
    ),
    (
        "push_file",
        {"serial": SERIAL, "local": "{apk}", "remote": "/sdcard/app.apk"},
        ("run", ("-s", SERIAL, "push", "{apk}", "/sdcard/app.apk"), {}),
    ),
    (
        "pm_disable",
        {"serial": SERIAL, "package": PKG},
        ("run", ("-s", SERIAL, "shell", "pm", "disable-user", "--user", "0", PKG), {}),
    ),
    (
        "pm_enable",
        {"serial": SERIAL, "package": PKG},
        ("run", ("-s", SERIAL, "shell", "pm", "enable", PKG), {}),
    ),
    (
        "uninstall_package",
        {"serial": SERIAL, "package": PKG},
        ("run", ("-s", SERIAL, "uninstall", PKG), {}),
    ),
    (
        "clear_app_data",
        {"serial": SERIAL, "package": PKG},
        ("run", ("-s", SERIAL, "shell", "pm", "clear", PKG), {}),
    ),
    ("reboot_device", {"serial": SERIAL}, ("run", ("-s", SERIAL, "reboot"), {})),
    (
        "pair_device",
        {"addr": "192.0.2.10:37003", "code": "12345678"},
        ("run", ("pair", "192.0.2.10:37003", "12345678"), {}),
    ),
    (
        "connect_device",
        {"addr": "192.0.2.10:41123"},
        ("run", ("connect", "192.0.2.10:41123"), {}),
    ),
    (
        "disconnect_device",
        {"addr": "192.0.2.10:41123"},
        ("run", ("disconnect", "192.0.2.10:41123"), {}),
    ),
    ("mdns_services", {}, ("run", ("mdns", "services"), {})),
    ("fastboot_devices", {}, ("fastboot_devices", (), {})),
    (
        "fastboot_flash",
        {"serial": SERIAL, "partition": "boot", "image_path": "{apk}"},
        (
            "run_fastboot",
            ("-s", SERIAL, "flash", "boot", "{apk}"),
            {"timeout": IMAGE_TIMEOUT},
        ),
    ),
    (
        "fastboot_erase",
        {"serial": SERIAL, "partition": "boot"},
        ("run_fastboot", ("-s", SERIAL, "erase", "boot"), {}),
    ),
    (
        "fastboot_boot",
        {"serial": SERIAL, "image_path": "{apk}"},
        ("run_fastboot", ("-s", SERIAL, "boot", "{apk}"), {}),
    ),
    (
        "fastboot_reboot",
        {"serial": SERIAL},
        ("run_fastboot", ("-s", SERIAL, "reboot"), {}),
    ),
    (
        "sideload",
        {"serial": SERIAL, "zip_path": "{apk}"},
        ("run", ("-s", SERIAL, "sideload", "{apk}"), {"timeout": IMAGE_TIMEOUT}),
    ),
)

DESTRUCTIVE = (
    "screencap",
    "pull_file",
    "shell",
    "input_tap",
    "input_swipe",
    "input_text",
    "keyevent",
    "install_apk",
    "push_file",
    "pm_disable",
    "pm_enable",
    "uninstall_package",
    "clear_app_data",
    "reboot_device",
    "pair_device",
    "connect_device",
    "disconnect_device",
    "fastboot_flash",
    "fastboot_erase",
    "fastboot_boot",
    "fastboot_reboot",
    "sideload",
)

#: The operations that run before any device is visible: registration and
#: discovery name no serial, so no device check gates them.
NO_SERIAL = frozenset(
    {
        "list_devices",
        "mdns_services",
        "pair_device",
        "connect_device",
        "disconnect_device",
        "fastboot_devices",
    }
)

#: The operations whose serial is validated against the fastboot listing:
#: a fastboot device never appears in ``adb devices``.
FASTBOOT_SERIAL = frozenset(
    {
        "fastboot_flash",
        "fastboot_erase",
        "fastboot_boot",
        "fastboot_reboot",
    }
)


#: A valid capture: the PNG magic, a payload and the closing IEND chunk.
PNG_BYTES = b"\x89PNG\r\n\x1a\npayload" + b"\x00\x00\x00\x00IEND\xae\x42\x60\x82"


def _fake_run(*argv: str, timeout: float | None = None) -> str:
    """The stub run for the capture: a pull stages a valid PNG at the target."""
    if "pull" in argv:
        Path(argv[-1]).write_bytes(PNG_BYTES)
    return ""


def _fake_adb() -> MagicMock:
    adb = MagicMock()
    adb.run.return_value = ""
    adb.run_fastboot.return_value = ""
    adb.devices.return_value = []
    adb.fastboot_devices.return_value = []
    return adb


@pytest.mark.parametrize(("name", "arguments", "expected"), OPERATIONS)
@pytest.mark.spec("CONN-ADB-MANAGER-R001")
def test_each_operation_calls_its_endpoint(name, arguments, expected, tmp_path):
    root = tmp_path.resolve()
    apk = root / "app.apk"
    apk.write_bytes(b"PK")
    arguments = {
        key: (str(apk) if value == "{apk}" else value)
        for key, value in arguments.items()
    }
    expected_argv = tuple(
        str(apk) if token == "{apk}" else token.replace("{root}", str(root))
        for token in expected[1]
    )
    adb = _fake_adb()
    if name == "screencap":
        adb.run.side_effect = _fake_run
    getattr(Api(adb, host_root=root), name)(**arguments)
    if name not in NO_SERIAL:
        if name in FASTBOOT_SERIAL:
            adb.require_fastboot_serial.assert_called_once_with(arguments["serial"])
        elif name == "sideload":
            adb.require_serial.assert_called_once_with(
                arguments["serial"], SIDELOAD_STATES
            )
        else:
            adb.require_serial.assert_called_once_with(arguments["serial"])
    if name == "screencap":
        assert [call.args for call in adb.run.call_args_list] == [
            ("-s", SERIAL, "shell", "screencap", "-p", SCREENCAP_DEVICE_PATH),
            expected_argv,
            ("-s", SERIAL, "shell", "rm", SCREENCAP_DEVICE_PATH),
        ]
    else:
        called = getattr(adb, expected[0])
        called.assert_called_once()
        assert called.call_args.args == expected_argv
        assert called.call_args.kwargs == expected[2]


@pytest.mark.spec("CONN-ADB-MANAGER-R001")
def test_the_class_holds_one_public_method_per_operation():
    public = sorted(name for name in vars(Api) if not name.startswith("_"))
    assert public == sorted(name for name, *_ in OPERATIONS)


@pytest.mark.spec("CONN-ADB-MANAGER-R004")
def test_destructive_operations_are_declared():
    for name in DESTRUCTIVE:
        assert is_declared_destructive(getattr(Api, name)), name
    for name, *_ in OPERATIONS:
        if name not in DESTRUCTIVE:
            assert not is_declared_destructive(getattr(Api, name)), name


@pytest.mark.spec("CONN-ADB-MANAGER-R002")
def test_shell_and_input_text_quote_for_the_device_shell():
    adb = _fake_adb()
    api = Api(adb)
    api.shell(serial=SERIAL, command=["sh", "-c", "ls -la /sdcard"])
    assert adb.run.call_args.args[-1] == "'ls -la /sdcard'"
    api.input_text(serial=SERIAL, text="a b")
    assert adb.run.call_args.args[-1] == "'a b'"


@pytest.mark.spec("CONN-ADB-MANAGER-R002")
def test_a_missing_host_file_is_refused_before_adb_runs(tmp_path):
    adb = _fake_adb()
    with pytest.raises(AdbError) as excinfo:
        Api(adb, host_root=tmp_path).install_apk(
            serial=SERIAL, path=str(tmp_path / "missing.apk")
        )
    assert excinfo.value.code == "FILE_NOT_FOUND"
    adb.run.assert_not_called()


def test_a_bad_keyevent_is_refused_before_adb_runs():
    adb = _fake_adb()
    with pytest.raises(AdbError) as excinfo:
        Api(adb).keyevent(serial=SERIAL, key="BACK; reboot")
    assert excinfo.value.code == "BAD_KEYEVENT"
    adb.run.assert_not_called()


def test_a_filter_spec_that_reads_as_an_option_is_refused():
    adb = _fake_adb()
    with pytest.raises(AdbError) as excinfo:
        Api(adb).logcat_tail(serial=SERIAL, filter_specs="ActivityManager:I -f /tmp/x")
    assert excinfo.value.code == "BAD_FILTER_SPEC"
    adb.run.assert_not_called()


def test_a_filter_spec_passes_as_plain_tokens():
    adb = _fake_adb()
    Api(adb).logcat_tail(serial=SERIAL, filter_specs="ActivityManager:I *:S")
    assert adb.run.call_args.args == (
        "-s",
        SERIAL,
        "logcat",
        "-d",
        "-t",
        "200",
        "ActivityManager:I",
        "*:S",
    )


def test_pull_file_needs_a_remote_path():
    adb = _fake_adb()
    with pytest.raises(AdbError) as excinfo:
        Api(adb).pull_file(serial=SERIAL)
    assert excinfo.value.code == "REMOTE_REQUIRED"


@pytest.mark.spec("CONN-ADB-MANAGER-R005")
@pytest.mark.parametrize(
    ("name", "arguments"),
    (
        ("push_file", {"local": "../outside.txt", "remote": "/sdcard/x"}),
        ("install_apk", {"path": "/etc/hostname"}),
        ("pull_file", {"remote": REMOTE, "dest": "../stolen.png"}),
        ("screencap", {"dest": "/var/outside.png"}),
    ),
)
def test_a_host_path_outside_the_root_is_refused_before_adb_runs(
    name, arguments, tmp_path
):
    root = tmp_path / "root"
    root.mkdir()
    (tmp_path / "outside.txt").write_text("secret")
    adb = _fake_adb()
    with pytest.raises(AdbError) as excinfo:
        getattr(Api(adb, host_root=root), name)(serial=SERIAL, **arguments)
    assert excinfo.value.code == "HOST_PATH_OUTSIDE_ROOT"
    adb.run.assert_not_called()


@pytest.mark.spec("CONN-ADB-MANAGER-R005")
def test_a_link_inside_the_root_that_leaves_it_is_refused(tmp_path):
    root = tmp_path / "root"
    root.mkdir()
    (tmp_path / "outside.txt").write_text("secret")
    (root / "link.txt").symlink_to(tmp_path / "outside.txt")
    adb = _fake_adb()
    with pytest.raises(AdbError) as excinfo:
        Api(adb, host_root=root).push_file(
            serial=SERIAL, local="link.txt", remote="/sdcard/x"
        )
    assert excinfo.value.code == "HOST_PATH_OUTSIDE_ROOT"
    adb.run.assert_not_called()


@pytest.mark.spec("CONN-ADB-MANAGER-R005")
def test_a_relative_host_path_resolves_under_the_root(tmp_path):
    root = tmp_path.resolve()
    (root / "notes.txt").write_text("x")
    adb = _fake_adb()
    Api(adb, host_root=root).push_file(
        serial=SERIAL, local="notes.txt", remote="/sdcard/notes.txt"
    )
    assert adb.run.call_args.args == (
        "-s",
        SERIAL,
        "push",
        str(root / "notes.txt"),
        "/sdcard/notes.txt",
    )
