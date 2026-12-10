"""Tests of the adb CLI wrapper: fixed argv, detached stdin, bounded and validated."""

import subprocess
from unittest.mock import patch

import pytest

from adb_manager.adb_cli import (
    AdbCli,
    AdbError,
    host_root_from,
    parse_battery,
    parse_device_details,
    parse_device_states,
    parse_getprop,
    parse_packages,
    validate_filter_specs,
    validate_package_filter,
)


def _completed(
    stdout: bytes = b"", stderr: bytes = b"", returncode: int = 0
) -> subprocess.CompletedProcess[bytes]:
    return subprocess.CompletedProcess(
        args=[], returncode=returncode, stdout=stdout, stderr=stderr
    )


@pytest.mark.spec("CONN-ADB-MANAGER-R002")
def test_run_uses_fixed_argv_with_stdin_detached():
    cli = AdbCli(adb="adb", timeout=5.0)
    with patch("adb_manager.adb_cli.subprocess.run") as run:
        run.return_value = _completed(stdout=b"ok")
        assert cli.run("devices", "-l") == "ok"
    argv = run.call_args.args[0]
    kwargs = run.call_args.kwargs
    assert argv == ("adb", "devices", "-l")
    assert kwargs["stdin"] == subprocess.DEVNULL
    assert kwargs["timeout"] == 5.0
    assert not kwargs.get("shell", False)


def test_a_nonzero_exit_raises_with_the_device_stderr():
    cli = AdbCli()
    with patch("adb_manager.adb_cli.subprocess.run") as run:
        run.return_value = _completed(stderr=b"device not found", returncode=1)
        with pytest.raises(AdbError) as excinfo:
            cli.run("-s", "x", "shell", "true")
    assert excinfo.value.code == "COMMAND_FAILED"
    assert "device not found" in excinfo.value.stderr


def test_a_timeout_raises_adb_error():
    cli = AdbCli(timeout=0.1)
    with patch("adb_manager.adb_cli.subprocess.run") as run:
        run.side_effect = subprocess.TimeoutExpired(cmd="adb", timeout=0.1)
        with pytest.raises(AdbError) as excinfo:
            cli.run("devices")
    assert excinfo.value.code == "ADB_TIMEOUT"


def test_a_missing_adb_binary_raises_adb_error():
    cli = AdbCli(adb="definitely-not-adb")
    with pytest.raises(AdbError) as excinfo:
        cli.run("devices")
    assert excinfo.value.code == "ADB_NOT_FOUND"


@pytest.mark.spec("CONN-ADB-MANAGER-R002")
def test_require_serial_refuses_an_unknown_serial():
    cli = AdbCli()
    listing = "List of devices attached\nemulator-5554\tdevice\n"
    with patch("adb_manager.adb_cli.subprocess.run") as run:
        run.return_value = _completed(stdout=listing.encode())
        with pytest.raises(AdbError) as excinfo:
            cli.require_serial("no-such-device")
    assert excinfo.value.code == "DEVICE_NOT_FOUND"


def test_require_serial_refuses_a_device_that_is_not_ready():
    cli = AdbCli()
    listing = "List of devices attached\nemulator-5554\toffline\n"
    with patch("adb_manager.adb_cli.subprocess.run") as run:
        run.return_value = _completed(stdout=listing.encode())
        with pytest.raises(AdbError) as excinfo:
            cli.require_serial("emulator-5554")
    assert excinfo.value.code == "DEVICE_NOT_READY"
    assert "offline" in excinfo.value.message


def test_from_env_selects_the_executable():
    cli = AdbCli.from_env({"ADB_MANAGER_ADB": "/opt/android/platform-tools/adb"})
    with patch("adb_manager.adb_cli.subprocess.run") as run:
        run.return_value = _completed()
        cli.run("version")
    assert run.call_args.args[0][0] == "/opt/android/platform-tools/adb"


def test_the_details_parser_reads_serials_that_contain_spaces():
    details = (
        "List of devices attached\n"
        "emulator-5554               device product:emu model:Pixel\n"
        "adb-ABC (2)._adb-tls-connect._tcp device product:r0q model:SM\n"
    )
    records = parse_device_details(details)
    assert records[0]["serial"] == "emulator-5554"
    assert records[0]["model"] == "Pixel"
    assert records[1]["serial"] == "adb-ABC (2)._adb-tls-connect._tcp"
    assert records[1]["state"] == "device"


def test_the_states_parser_is_tab_separated():
    states = parse_device_states(
        "List of devices attached\nabc\tdevice\nxyz\toffline\n"
    )
    assert states == {"abc": "device", "xyz": "offline"}


def test_the_package_filter_refuses_an_unknown_flag():
    with pytest.raises(AdbError) as excinfo:
        validate_package_filter("--exec")
    assert excinfo.value.code == "BAD_PACKAGE_FILTER"
    assert validate_package_filter("-3") == "-3"
    assert validate_package_filter("com.example.app") == "com.example.app"


def test_the_filter_specs_refuse_an_adb_option_token():
    with pytest.raises(AdbError) as excinfo:
        validate_filter_specs("ActivityManager:I -f /tmp/x")
    assert excinfo.value.code == "BAD_FILTER_SPEC"
    assert validate_filter_specs("ActivityManager:I *:S") == [
        "ActivityManager:I",
        "*:S",
    ]


def test_the_read_parsers_shape_the_device_text():
    props = parse_getprop("  [ro.build.version.release]: [6.0.1]\n  [empty]: []\n")
    assert props == {"ro.build.version.release": "6.0.1", "empty": ""}
    assert parse_packages("package:com.a\npackage:com.b\n") == ["com.a", "com.b"]
    battery = parse_battery(
        "Current Battery Service state:\n"
        "  AC powered: false\n"
        "  USB powered: true\n"
        "  level: 34\n"
        "  temperature: 305\n"
    )
    assert battery["level"] == 34
    assert battery["temperature_c"] == 30.5
    assert battery["powered"] is True


@pytest.mark.spec("CONN-ADB-MANAGER-R005")
def test_the_host_root_comes_from_its_setting(tmp_path):
    assert host_root_from({"ADB_MANAGER_HOST_ROOT": str(tmp_path)}) == tmp_path
