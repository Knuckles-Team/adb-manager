"""Tests of the fastboot and recovery sideloading tools (CONN-ADB-MANAGER-R010).

A fastboot device never appears in ``adb devices``, so the fastboot tools
validate their serial against ``fastboot devices``; a sideload target is a
device the adb server holds in sideload mode. Every test runs offline: the
stub binaries below only print canned listings and log their own argv, so
no device is reached and no live binary runs.
"""

import subprocess
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from adb_manager.adb_cli import SIDELOAD_STATES, AdbCli, AdbError, fastboot_path_from
from adb_manager.api_client import IMAGE_TIMEOUT, Api

SERIAL = "04998c3c"
PARTITION = "boot"
IMAGE = "twrp.img"

#: A stub fastboot binary: it appends its argv to the log the test names and
#: prints the real shape of ``fastboot devices`` — serial, tab, state.
FASTBOOT_STUB = """printf '%s\\n' "$*" >> "$FAKE_ARGV_LOG"
printf '04998c3c\\tfastboot\\n'"""

#: A stub adb binary for a device in sideload mode: ``adb devices`` reports
#: the sideload state and the sideload call answers like recovery does.
SIDELOAD_STUB = """printf '%s\\n' "$*" >> "$FAKE_ARGV_LOG"
case "$1" in
  devices) printf 'List of devices attached\\n04998c3c\\tsideload\\n' ;;
  *) printf 'remote: sending zip...\\n' ;;
esac"""

#: A stub adb binary whose device holds the ready state, not sideload mode.
READY_STUB = """case "$1" in
  devices) printf 'List of devices attached\\n04998c3c\\tdevice\\n' ;;
esac"""

#: The fixed-argv shapes the five fastboot and sideload operations run.
FLASH_CASES = (
    (
        "fastboot_flash",
        {"partition": PARTITION, "image_path": IMAGE},
        (
            "run_fastboot",
            ("-s", SERIAL, "flash", PARTITION, "{image}"),
            {"timeout": IMAGE_TIMEOUT},
        ),
    ),
    (
        "fastboot_erase",
        {"partition": PARTITION},
        ("run_fastboot", ("-s", SERIAL, "erase", PARTITION), {}),
    ),
    (
        "fastboot_boot",
        {"image_path": IMAGE},
        ("run_fastboot", ("-s", SERIAL, "boot", "{image}"), {}),
    ),
    ("fastboot_reboot", {}, ("run_fastboot", ("-s", SERIAL, "reboot"), {})),
    (
        "fastboot_reboot",
        {"mode": "bootloader"},
        ("run_fastboot", ("-s", SERIAL, "reboot", "bootloader"), {}),
    ),
)


def _stub(tmp_path: Path, name: str, body: str) -> str:
    """One stub binary that runs ``body`` under /bin/sh and is executable."""
    script = tmp_path / name
    script.write_text(f"#!/bin/sh\n{body}\n")
    script.chmod(0o755)
    return str(script)


def _fake_adb() -> MagicMock:
    adb = MagicMock()
    adb.run.return_value = ""
    adb.run_fastboot.return_value = ""
    adb.fastboot_devices.return_value = []
    return adb


@pytest.mark.spec("CONN-ADB-MANAGER-R010")
def test_fastboot_devices_lists_the_fastboot_host(tmp_path, monkeypatch):
    log = tmp_path / "argv.log"
    monkeypatch.setenv("FAKE_ARGV_LOG", str(log))
    fastboot = _stub(tmp_path, "fastboot", FASTBOOT_STUB)
    result = Api(AdbCli(fastboot=fastboot)).fastboot_devices()
    assert result == {"devices": [{"serial": SERIAL, "state": "fastboot"}]}
    assert log.read_text() == "devices\n"

    empty = _stub(tmp_path, "fastboot-empty", "true")
    assert Api(AdbCli(fastboot=empty)).fastboot_devices() == {"devices": []}


@pytest.mark.spec("CONN-ADB-MANAGER-R010")
@pytest.mark.parametrize(("name", "extra", "expected"), FLASH_CASES)
def test_flash_erase_boot_and_reboot_run_one_fixed_argv(
    name, extra, expected, tmp_path
):
    root = tmp_path.resolve()
    image = root / IMAGE
    image.write_bytes(b"IMG")
    arguments = {"serial": SERIAL, **extra}
    arguments = {
        key: (str(image) if value == IMAGE else value)
        for key, value in arguments.items()
    }
    argv = tuple(str(image) if token == "{image}" else token for token in expected[1])
    adb = _fake_adb()
    result = getattr(Api(adb, host_root=root), name)(**arguments)
    adb.require_fastboot_serial.assert_called_once_with(SERIAL)
    called = getattr(adb, expected[0])
    called.assert_called_once()
    assert called.call_args.args == argv
    assert called.call_args.kwargs == expected[2]
    assert result == {"output": ""}


@pytest.mark.spec("CONN-ADB-MANAGER-R010")
def test_the_fastboot_binary_comes_from_its_setting():
    assert (
        fastboot_path_from(
            {
                "ADB_MANAGER_FASTBOOT": "/opt/fb/fastboot",
                "ADB_MANAGER_ADB": "/opt/pt/adb",
            }
        )
        == "/opt/fb/fastboot"
    )
    assert (
        fastboot_path_from({"ADB_MANAGER_ADB": "/opt/android/platform-tools/adb"})
        == "/opt/android/platform-tools/fastboot"
    )
    assert fastboot_path_from({"ADB_MANAGER_ADB": "adb"}) == "fastboot"
    assert fastboot_path_from({}) == "fastboot"
    cli = AdbCli.from_env({"ADB_MANAGER_ADB": "/opt/android/platform-tools/adb"})
    with patch("adb_manager.adb_cli.subprocess.run") as run:
        run.return_value = subprocess.CompletedProcess(
            args=[], returncode=0, stdout=b""
        )
        cli.run_fastboot("devices")
    assert run.call_args.args[0][0] == "/opt/android/platform-tools/fastboot"


@pytest.mark.spec("CONN-ADB-MANAGER-R010")
def test_a_bad_partition_or_reboot_mode_is_refused_before_fastboot_runs():
    adb = _fake_adb()
    api = Api(adb)
    for partition in ("", "-boot", "boot system", "../boot", "boot;erase", "x" * 65):
        with pytest.raises(AdbError) as excinfo:
            api.fastboot_flash(serial=SERIAL, partition=partition, image_path=IMAGE)
        assert excinfo.value.code == "BAD_PARTITION", partition
    with pytest.raises(AdbError) as excinfo:
        api.fastboot_reboot(serial=SERIAL, mode="sideload")
    assert excinfo.value.code == "BAD_REBOOT_MODE"
    adb.run_fastboot.assert_not_called()
    adb.require_fastboot_serial.assert_not_called()


@pytest.mark.spec("CONN-ADB-MANAGER-R010")
def test_a_host_image_is_confined_and_must_exist(tmp_path):
    root = tmp_path / "root"
    root.mkdir()
    (tmp_path / "outside.img").write_bytes(b"IMG")
    adb = _fake_adb()
    api = Api(adb, host_root=root)
    with pytest.raises(AdbError) as excinfo:
        api.fastboot_flash(
            serial=SERIAL, partition=PARTITION, image_path="../outside.img"
        )
    assert excinfo.value.code == "HOST_PATH_OUTSIDE_ROOT"
    with pytest.raises(AdbError) as excinfo:
        api.fastboot_flash(serial=SERIAL, partition=PARTITION, image_path="missing.img")
    assert excinfo.value.code == "FILE_NOT_FOUND"
    with pytest.raises(AdbError) as excinfo:
        api.fastboot_boot(serial=SERIAL, image_path="../outside.img")
    assert excinfo.value.code == "HOST_PATH_OUTSIDE_ROOT"
    with pytest.raises(AdbError) as excinfo:
        api.sideload(serial=SERIAL, zip_path="../outside.img")
    assert excinfo.value.code == "HOST_PATH_OUTSIDE_ROOT"
    with pytest.raises(AdbError) as excinfo:
        api.sideload(serial=SERIAL, zip_path="missing.zip")
    assert excinfo.value.code == "FILE_NOT_FOUND"
    adb.run.assert_not_called()
    adb.run_fastboot.assert_not_called()
    adb.require_serial.assert_not_called()
    adb.require_fastboot_serial.assert_not_called()


@pytest.mark.spec("CONN-ADB-MANAGER-R010")
def test_a_fastboot_serial_is_validated_against_its_own_listing(tmp_path, monkeypatch):
    log = tmp_path / "argv.log"
    monkeypatch.setenv("FAKE_ARGV_LOG", str(log))
    fastboot = _stub(tmp_path, "fastboot", FASTBOOT_STUB)
    unauthorized = _stub(
        tmp_path, "fastboot-unauthorized", r"printf 'abc123\tunauthorized\n'"
    )
    # The adb binary does not exist: any code path that ran adb would raise
    # ADB_NOT_FOUND, so a passing run proves the fastboot listing alone
    # validated the serial.
    cli = AdbCli(adb="definitely-not-adb", fastboot=fastboot)
    cli.require_fastboot_serial(SERIAL)
    with pytest.raises(AdbError) as excinfo:
        cli.require_fastboot_serial("no-such-device")
    assert excinfo.value.code == "DEVICE_NOT_FOUND"
    assert log.read_text().count("devices\n") == 2
    wrong = AdbCli(adb="definitely-not-adb", fastboot=unauthorized)
    with pytest.raises(AdbError) as excinfo:
        wrong.require_fastboot_serial("abc123")
    assert excinfo.value.code == "DEVICE_NOT_READY"
    assert "unauthorized" in excinfo.value.message


@pytest.mark.spec("CONN-ADB-MANAGER-R010")
def test_sideload_streams_a_host_zip_under_the_image_bound(tmp_path):
    root = tmp_path.resolve()
    archive = root / "twrp.zip"
    archive.write_bytes(b"PK")
    adb = _fake_adb()
    result = Api(adb, host_root=root).sideload(serial=SERIAL, zip_path="twrp.zip")
    adb.require_serial.assert_called_once_with(SERIAL, SIDELOAD_STATES)
    adb.run.assert_called_once_with(
        "-s", SERIAL, "sideload", str(archive), timeout=IMAGE_TIMEOUT
    )
    assert result == {"output": ""}


@pytest.mark.spec("CONN-ADB-MANAGER-R010")
def test_the_sideload_serial_gate_accepts_only_sideload_mode(tmp_path, monkeypatch):
    log = tmp_path / "argv.log"
    monkeypatch.setenv("FAKE_ARGV_LOG", str(log))
    root = tmp_path / "root"
    root.mkdir()
    (root / "twrp.zip").write_bytes(b"PK")
    adb_sideload = _stub(tmp_path, "adb-sideload", SIDELOAD_STUB)
    result = Api(AdbCli(adb=adb_sideload), host_root=root).sideload(
        serial=SERIAL, zip_path="twrp.zip"
    )
    assert result["output"].startswith("remote:")
    lines = log.read_text().splitlines()
    assert lines[0] == "devices"
    assert lines[1] == f"-s {SERIAL} sideload {root / 'twrp.zip'}"

    adb_ready = _stub(tmp_path, "adb-ready", READY_STUB)
    with pytest.raises(AdbError) as excinfo:
        Api(AdbCli(adb=adb_ready), host_root=root).sideload(
            serial=SERIAL, zip_path="twrp.zip"
        )
    assert excinfo.value.code == "DEVICE_NOT_READY"
    with pytest.raises(AdbError) as excinfo:
        Api(AdbCli(adb=adb_ready), host_root=root).sideload(
            serial="no-such-device", zip_path="twrp.zip"
        )
    assert excinfo.value.code == "DEVICE_NOT_FOUND"
