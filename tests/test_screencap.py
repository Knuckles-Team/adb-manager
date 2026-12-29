"""Tests of the binary-safe framebuffer capture (CONN-ADB-MANAGER-R011).

Over the TLS adb transports ``adb exec-out screencap -p`` prepends an adb
warning line to the stream and corrupts the PNG magic, so the capture
writes the framebuffer to a device temp file and pulls it with the
binary-safe ``adb pull``. Every test runs offline: the stub adb binary
below only prints canned listings, logs its own argv and stages fixture
bytes, so no device is reached and no live binary runs.
"""

import base64

import pytest

from adb_manager.adb_cli import AdbCli, AdbError
from adb_manager.api_client import PNG_IEND, PNG_MAGIC, SCREENCAP_DEVICE_PATH, Api

SERIAL = "04998c3c"

#: The adb server listing of one device in the ready state.
READY_LISTING = "List of devices attached\n04998c3c\tdevice\n"

#: A valid capture: the PNG magic, a payload and the closing IEND chunk.
#: Written as literals on purpose — the validation reads its own constants.
PNG_BYTES = (
    b"\x89PNG\r\n\x1a\nfake framebuffer payload"
    + b"\x00\x00\x00\x00IEND\xae\x42\x60\x82"
)

#: A stream corrupted like the TLS exec-out captures were: it carries the
#: magic but the IEND tail is missing, so the capture never completes.
CORRUPT_BYTES = b"\x89PNG\r\n\x1a\ntruncated framebuffer payload"

#: The stub adb binary: it logs its argv, answers ``devices`` from a
#: fixture listing, stages fixture bytes for a pull and fails the temp
#: removal only when the test asks it to.
ADB_STUB = """printf '%s\\n' "$*" >> "$FAKE_ARGV_LOG"
if [ "$1" = "devices" ]; then
  cat "$DEVICES_LISTING"
  exit 0
fi
case "$3:$4" in
  pull:*) cat "$CAPTURE_BYTES" > "$5" ;;
  shell:screencap) exit 0 ;;
  shell:rm)
    if [ "$RM_FAILS" = "1" ]; then exit 1; fi
    exit 0 ;;
esac
exit 0"""


def _stub_adb(tmp_path, monkeypatch, listing: str, capture: bytes, rm_fails=False):
    """The stub adb binary plus the log path it writes; returns (cli, log)."""
    log = tmp_path / "argv.log"
    listing_file = tmp_path / "devices.txt"
    listing_file.write_text(listing)
    bytes_file = tmp_path / "capture.bin"
    bytes_file.write_bytes(capture)
    monkeypatch.setenv("FAKE_ARGV_LOG", str(log))
    monkeypatch.setenv("DEVICES_LISTING", str(listing_file))
    monkeypatch.setenv("CAPTURE_BYTES", str(bytes_file))
    monkeypatch.setenv("RM_FAILS", "1" if rm_fails else "0")
    script = tmp_path / "adb"
    script.write_text(f"#!/bin/sh\n{ADB_STUB}\n")
    script.chmod(0o755)
    return AdbCli(adb=str(script)), log


@pytest.mark.spec("CONN-ADB-MANAGER-R011")
def test_screencap_captures_through_the_device_and_pulls_it(tmp_path, monkeypatch):
    cli, log = _stub_adb(tmp_path, monkeypatch, READY_LISTING, PNG_BYTES)
    result = Api(cli, host_root=tmp_path).screencap(SERIAL, dest="shots/screen.png")
    dest = tmp_path / "shots" / "screen.png"
    assert result == {
        "path": str(dest),
        "bytes": len(PNG_BYTES),
        "mime": "image/png",
        "magic_valid": True,
    }
    assert dest.read_bytes() == PNG_BYTES
    assert log.read_text().splitlines() == [
        "devices",
        f"-s {SERIAL} shell screencap -p {SCREENCAP_DEVICE_PATH}",
        f"-s {SERIAL} pull {SCREENCAP_DEVICE_PATH} {dest}",
        f"-s {SERIAL} shell rm {SCREENCAP_DEVICE_PATH}",
    ]


@pytest.mark.spec("CONN-ADB-MANAGER-R011")
def test_a_corrupt_capture_is_refused_and_no_artifact_is_left(tmp_path, monkeypatch):
    cli, log = _stub_adb(tmp_path, monkeypatch, READY_LISTING, CORRUPT_BYTES)
    with pytest.raises(AdbError) as excinfo:
        Api(cli, host_root=tmp_path).screencap(SERIAL, dest="screen.png")
    assert excinfo.value.code == "CORRUPT_CAPTURE"
    assert not (tmp_path / "screen.png").exists()
    assert log.read_text().splitlines()[-1] == (
        f"-s {SERIAL} shell rm {SCREENCAP_DEVICE_PATH}"
    )


@pytest.mark.spec("CONN-ADB-MANAGER-R011")
def test_screencap_without_a_destination_returns_validated_base64(
    tmp_path, monkeypatch
):
    cli, _ = _stub_adb(tmp_path, monkeypatch, READY_LISTING, PNG_BYTES)
    result = Api(cli, host_root=tmp_path).screencap(SERIAL)
    png = base64.b64decode(result["image_base64"])
    assert png == PNG_BYTES
    assert png.startswith(PNG_MAGIC)
    assert png.endswith(PNG_IEND)
    assert result["bytes"] == len(PNG_BYTES)
    assert result["mime"] == "image/png"
    assert result["magic_valid"] is True
    staged = [p for p in tmp_path.iterdir() if p.name.startswith(".screencap-")]
    assert staged == []


@pytest.mark.spec("CONN-ADB-MANAGER-R011")
def test_the_serial_is_gated_before_the_capture(tmp_path, monkeypatch):
    cli, log = _stub_adb(tmp_path, monkeypatch, "List of devices attached\n", PNG_BYTES)
    with pytest.raises(AdbError) as excinfo:
        Api(cli, host_root=tmp_path).screencap(SERIAL, dest="screen.png")
    assert excinfo.value.code == "DEVICE_NOT_FOUND"
    assert log.read_text().splitlines() == ["devices"]


@pytest.mark.spec("CONN-ADB-MANAGER-R011")
def test_the_destination_is_confined_under_the_host_root(tmp_path, monkeypatch):
    cli, log = _stub_adb(tmp_path, monkeypatch, READY_LISTING, PNG_BYTES)
    with pytest.raises(AdbError) as excinfo:
        Api(cli, host_root=tmp_path).screencap(SERIAL, dest="../outside.png")
    assert excinfo.value.code == "HOST_PATH_OUTSIDE_ROOT"
    assert not log.exists()


@pytest.mark.spec("CONN-ADB-MANAGER-R011")
def test_the_device_temp_is_removed_best_effort(tmp_path, monkeypatch):
    cli, log = _stub_adb(tmp_path, monkeypatch, READY_LISTING, PNG_BYTES, rm_fails=True)
    result = Api(cli, host_root=tmp_path).screencap(SERIAL, dest="screen.png")
    assert result["magic_valid"] is True
    assert (tmp_path / "screen.png").read_bytes() == PNG_BYTES
    assert log.read_text().splitlines()[-1] == (
        f"-s {SERIAL} shell rm {SCREENCAP_DEVICE_PATH}"
    )
