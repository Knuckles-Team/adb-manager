"""The Adb Manager operations, generated from adb-surface.json. The SDK serves one MCP tool per public method.

The verb in each docstring sets the tool's risk class: GET is read-only,
and every write-verb method (PUT, POST, DELETE) carries the destructive
declaration, so the SDK asks the caller to confirm before it runs and the
served effect follows the verb. Every method runs one fixed adb argv list
through :mod:`adb_manager.adb_cli`.
"""

import base64
import os
import tempfile
from pathlib import Path
from typing import Any

from scion_sdk.mcp.destructive import destructive_operation

from .adb_cli import (
    SIDELOAD_STATES,
    AdbCli,
    AdbError,
    confine_host_path,
    parse_battery,
    parse_getprop,
    parse_mdns_services,
    parse_package_info,
    parse_packages,
    quote_device_arg,
    validate_endpoint,
    validate_fastboot_reboot_mode,
    validate_filter_specs,
    validate_keyevent,
    validate_package,
    validate_package_filter,
    validate_pairing_code,
    validate_partition,
    validate_reboot_mode,
)

#: The logcat tail the connector reads when the caller does not cap it.
LOGCAT_LINES = 200

#: The seconds an APK install may run; installs outlast a read.
INSTALL_TIMEOUT = 300.0

#: The seconds a partition write or a recovery sideload may run; both
#: stream whole images and outlast a read, like an APK install.
IMAGE_TIMEOUT = 600.0

#: The device path the framebuffer capture is written to before the pull;
#: a fixed path keeps the argv deterministic and the next capture
#: overwrites it, so a failed cleanup never piles up device files.
SCREENCAP_DEVICE_PATH = "/sdcard/adb-manager-screencap.png"

#: The signature every PNG carries and the closing chunk a valid capture
#: must end with; a stream missing either is a corrupt capture.
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
PNG_IEND = b"\x00\x00\x00\x00IEND\xae\x42\x60\x82"


class Api:
    """One method per Adb Manager operation."""

    def __init__(
        self, adb: AdbCli | None = None, host_root: Path | None = None
    ) -> None:
        self._adb = adb if adb is not None else AdbCli()
        self._host_root = host_root if host_root is not None else Path.cwd()

    def _host_path(self, value: str) -> Path:
        """The host path a caller names, kept under the host root."""
        return confine_host_path(self._host_root, value)

    def list_devices(self) -> dict[str, Any]:
        """GET /inventory/devices: List the devices the adb server sees with serial, model, product and transport."""
        return {"devices": self._adb.devices()}

    def get_props(self, serial: str, keys: str | None = None) -> dict[str, Any]:
        """GET /inventory/devices/{serial}/props: Read the device property table; keys narrows the getprop dump to those names."""
        self._adb.require_serial(serial)
        props = parse_getprop(self._adb.run("-s", serial, "shell", "getprop"))
        if keys:
            wanted = {key.strip() for key in keys.split(",") if key.strip()}
            props = {key: value for key, value in props.items() if key in wanted}
        return {"probes": [{"serial": serial, "props": props}]}

    def list_packages(
        self, serial: str, package_filter: str | None = None
    ) -> dict[str, Any]:
        """GET /inventory/devices/{serial}/packages: List installed packages; package_filter is -3 for third-party, -s for system or empty for all."""
        self._adb.require_serial(serial)
        argv = ["-s", serial, "shell", "pm", "list", "packages"]
        if package_filter:
            validate_package_filter(package_filter)
            argv.append(package_filter)
        packages = parse_packages(self._adb.run(*argv))
        return {"packages": [{"serial": serial, "package": name} for name in packages]}

    def get_package_info(self, serial: str, package: str) -> dict[str, Any]:
        """GET /inventory/devices/{serial}/packages/{package}: Read one package record: version, code, sizes, permissions and components."""
        self._adb.require_serial(serial)
        validate_package(package)
        text = self._adb.run("-s", serial, "shell", "dumpsys", "package", package)
        return {"package": package, **parse_package_info(text)}

    @destructive_operation
    def screencap(self, serial: str, dest: str | None = None) -> dict[str, Any]:
        """POST /inventory/devices/{serial}/screencap: Capture the framebuffer as PNG through the device and adb pull, refusing a stream that is not a PNG; dest writes the image to that host path instead of returning base64."""
        path = self._host_path(dest) if dest else None
        self._adb.require_serial(serial)
        if path is not None:
            try:
                path.parent.mkdir(parents=True, exist_ok=True)
            except OSError as exc:
                raise AdbError(
                    "DEST_UNWRITABLE", f"cannot write {dest}: {exc}"
                ) from exc
            target = path
        else:
            try:
                handle, staged = tempfile.mkstemp(
                    prefix=".screencap-", suffix=".png", dir=self._host_root
                )
            except OSError as exc:
                raise AdbError(
                    "DEST_UNWRITABLE", f"cannot stage the capture: {exc}"
                ) from exc
            os.close(handle)
            target = Path(staged)
        self._adb.run("-s", serial, "shell", "screencap", "-p", SCREENCAP_DEVICE_PATH)
        self._adb.run("-s", serial, "pull", SCREENCAP_DEVICE_PATH, str(target))
        try:
            self._adb.run("-s", serial, "shell", "rm", SCREENCAP_DEVICE_PATH)
        except AdbError:
            # The device temp is cleaned on every path after the pull,
            # including a refused capture; a failed cleanup never fails
            # the call itself.
            pass
        try:
            png = target.read_bytes()
        except OSError as exc:
            raise AdbError(
                "CORRUPT_CAPTURE", f"the capture of {serial} did not land: {exc}"
            ) from exc
        if not png.startswith(PNG_MAGIC) or not png.endswith(PNG_IEND):
            target.unlink(missing_ok=True)
            raise AdbError(
                "CORRUPT_CAPTURE",
                f"the capture of {serial} is not a PNG: its stream lacks the "
                "PNG magic or the IEND tail",
            )
        if path is None:
            target.unlink(missing_ok=True)
        if path is not None:
            return {
                "path": str(path),
                "bytes": len(png),
                "mime": "image/png",
                "magic_valid": True,
            }
        return {
            "image_base64": base64.b64encode(png).decode("ascii"),
            "bytes": len(png),
            "mime": "image/png",
            "magic_valid": True,
        }

    def logcat_tail(
        self, serial: str, lines: int | None = None, filter_specs: str | None = None
    ) -> dict[str, Any]:
        """GET /inventory/devices/{serial}/logcat: Read the tail of the logcat buffer; lines caps the count and filter_specs is a whitespace-separated logcat filter expression."""
        self._adb.require_serial(serial)
        argv = ["-s", serial, "logcat", "-d", "-t", str(lines or LOGCAT_LINES)]
        if filter_specs:
            argv.extend(validate_filter_specs(filter_specs))
        return {"text": self._adb.run(*argv)}

    def disk_usage(self, serial: str) -> dict[str, Any]:
        """GET /inventory/devices/{serial}/df: Read the df filesystem table of the device."""
        self._adb.require_serial(serial)
        return {"text": self._adb.run("-s", serial, "shell", "df")}

    def battery_state(self, serial: str) -> dict[str, Any]:
        """GET /inventory/devices/{serial}/battery: Read the dumpsys battery record: level, health, temperature and power source."""
        self._adb.require_serial(serial)
        text = self._adb.run("-s", serial, "shell", "dumpsys", "battery")
        return {"observations": [{"serial": serial, **parse_battery(text)}]}

    @destructive_operation
    def pull_file(
        self, serial: str, remote: str | None = None, dest: str | None = None
    ) -> dict[str, Any]:
        """POST /inventory/devices/{serial}/file: Pull one device file to a host path; remote is required and dest defaults to the file name."""
        self._adb.require_serial(serial)
        if not remote:
            raise AdbError("REMOTE_REQUIRED", "pull_file needs the remote device path")
        name = dest or os.path.basename(remote)
        if not name:
            raise AdbError("BAD_DEST", f"cannot derive a host path from {remote!r}")
        target = str(self._host_path(name))
        self._adb.run("-s", serial, "pull", remote, target)
        return {"path": target}

    @destructive_operation
    def shell(self, serial: str, command: list[str]) -> dict[str, Any]:
        """POST /control/devices/{serial}/shell: Run one adb shell command on the device as a fixed argv list, never a shell string."""
        self._adb.require_serial(serial)
        if not command:
            raise AdbError("EMPTY_COMMAND", "shell needs at least one command token")
        argv = [
            "-s",
            serial,
            "shell",
            *(quote_device_arg(str(token)) for token in command),
        ]
        return {"output": self._adb.run(*argv)}

    @destructive_operation
    def input_tap(self, serial: str, x: int, y: int) -> dict[str, Any]:
        """POST /control/devices/{serial}/input/tap: Tap one screen point on the device."""
        self._adb.require_serial(serial)
        return {
            "output": self._adb.run(
                "-s", serial, "shell", "input", "tap", str(x), str(y)
            )
        }

    @destructive_operation
    def input_swipe(
        self,
        serial: str,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        duration_ms: int | None = None,
    ) -> dict[str, Any]:
        """POST /control/devices/{serial}/input/swipe: Drag or swipe between two screen points over a duration in milliseconds."""
        self._adb.require_serial(serial)
        argv = [
            "-s",
            serial,
            "shell",
            "input",
            "swipe",
            str(x1),
            str(y1),
            str(x2),
            str(y2),
        ]
        if duration_ms is not None:
            argv.append(str(duration_ms))
        return {"output": self._adb.run(*argv)}

    @destructive_operation
    def input_text(self, serial: str, text: str) -> dict[str, Any]:
        """POST /control/devices/{serial}/input/text: Type text into the focused field of the device."""
        self._adb.require_serial(serial)
        return {
            "output": self._adb.run(
                "-s", serial, "shell", "input", "text", quote_device_arg(text)
            )
        }

    @destructive_operation
    def keyevent(self, serial: str, key: str) -> dict[str, Any]:
        """POST /control/devices/{serial}/input/keyevent: Send one key event by name or keycode, such as BACK or KEYCODE_HOME."""
        self._adb.require_serial(serial)
        validate_keyevent(key)
        return {
            "output": self._adb.run("-s", serial, "shell", "input", "keyevent", key)
        }

    @destructive_operation
    def install_apk(
        self,
        serial: str,
        path: str,
        reinstall: bool | None = None,
        grant_permissions: bool | None = None,
    ) -> dict[str, Any]:
        """POST /control/devices/{serial}/install: Install one host APK on the device; reinstall and grant_permissions map to adb install flags."""
        self._adb.require_serial(serial)
        apk = self._host_path(path)
        if not apk.is_file():
            raise AdbError("FILE_NOT_FOUND", f"no host file at {path!r}")
        argv = ["-s", serial, "install"]
        if reinstall:
            argv.append("-r")
        if grant_permissions:
            argv.append("-g")
        argv.append(str(apk))
        return {"output": self._adb.run(*argv, timeout=INSTALL_TIMEOUT)}

    @destructive_operation
    def push_file(self, serial: str, local: str, remote: str) -> dict[str, Any]:
        """POST /control/devices/{serial}/push: Push one host file to a device path."""
        self._adb.require_serial(serial)
        source = self._host_path(local)
        if not source.is_file():
            raise AdbError("FILE_NOT_FOUND", f"no host file at {local!r}")
        return {"output": self._adb.run("-s", serial, "push", str(source), remote)}

    @destructive_operation
    def pm_disable(self, serial: str, package: str) -> dict[str, Any]:
        """POST /control/devices/{serial}/pm/disable: Disable one package for user 0; reversible with pm_enable."""
        self._adb.require_serial(serial)
        validate_package(package)
        return {
            "output": self._adb.run(
                "-s", serial, "shell", "pm", "disable-user", "--user", "0", package
            )
        }

    @destructive_operation
    def pm_enable(self, serial: str, package: str) -> dict[str, Any]:
        """POST /control/devices/{serial}/pm/enable: Re-enable one disabled package for user 0."""
        self._adb.require_serial(serial)
        validate_package(package)
        return {"output": self._adb.run("-s", serial, "shell", "pm", "enable", package)}

    @destructive_operation
    def uninstall_package(
        self, serial: str, package: str, keep_data: bool | None = None
    ) -> dict[str, Any]:
        """DELETE /control/devices/{serial}/packages/{package}: Uninstall one package from the device; keep_data preserves its data for a later reinstall."""
        self._adb.require_serial(serial)
        validate_package(package)
        argv = ["-s", serial, "uninstall"]
        if keep_data:
            argv.append("-k")
        argv.append(package)
        return {"output": self._adb.run(*argv)}

    @destructive_operation
    def clear_app_data(self, serial: str, package: str) -> dict[str, Any]:
        """POST /control/devices/{serial}/pm/clear: Erase all data of one app package with pm clear."""
        self._adb.require_serial(serial)
        validate_package(package)
        return {"output": self._adb.run("-s", serial, "shell", "pm", "clear", package)}

    @destructive_operation
    def reboot_device(self, serial: str, mode: str | None = None) -> dict[str, Any]:
        """POST /control/devices/{serial}/reboot: Reboot the device; mode defaults to the system and may be bootloader or sideload."""
        self._adb.require_serial(serial)
        mode = validate_reboot_mode(mode)
        argv = ["-s", serial, "reboot"]
        if mode:
            argv.append(mode)
        return {"output": self._adb.run(*argv)}

    @destructive_operation
    def pair_device(self, addr: str, code: str) -> dict[str, Any]:
        """POST /control/pairing: Pair the adb server with one wireless endpoint; addr names the pairing port, which differs from the connect port, and code is the six-to-eight-digit code the device shows."""
        validate_endpoint(addr)
        validate_pairing_code(code)
        return {"output": self._adb.run("pair", addr, code)}

    @destructive_operation
    def connect_device(self, addr: str) -> dict[str, Any]:
        """POST /control/connections: Register one wireless endpoint with the adb server and connect to it; the endpoint is the host:port the mDNS discovery reveals."""
        validate_endpoint(addr)
        return {"output": self._adb.run("connect", addr)}

    @destructive_operation
    def disconnect_device(self, addr: str) -> dict[str, Any]:
        """POST /control/connections: Drop one wireless endpoint the adb server has registered."""
        validate_endpoint(addr)
        return {"output": self._adb.run("disconnect", addr)}

    def mdns_services(self) -> dict[str, Any]:
        """GET /inventory/mdns: List the mDNS services the adb server has discovered, each with its service name, transport and connect address."""
        return {"services": parse_mdns_services(self._adb.run("mdns", "services"))}

    def fastboot_devices(self) -> dict[str, Any]:
        """GET /inventory/fastboot: List the devices the fastboot host sees, each with its serial and state."""
        return {"devices": self._adb.fastboot_devices()}

    @destructive_operation
    def fastboot_flash(
        self, serial: str, partition: str, image_path: str
    ) -> dict[str, Any]:
        """POST /control/fastboot/flash: Write one host image to one device partition; the write is irreversible and the image must exist under the host root."""
        validate_partition(partition)
        image = self._host_path(image_path)
        if not image.is_file():
            raise AdbError("FILE_NOT_FOUND", f"no host file at {image_path!r}")
        self._adb.require_fastboot_serial(serial)
        return {
            "output": self._adb.run_fastboot(
                "-s",
                serial,
                "flash",
                partition,
                str(image),
                timeout=IMAGE_TIMEOUT,
            )
        }

    @destructive_operation
    def fastboot_erase(self, serial: str, partition: str) -> dict[str, Any]:
        """POST /control/fastboot/erase: Erase one device partition; the erase is irreversible."""
        validate_partition(partition)
        self._adb.require_fastboot_serial(serial)
        return {"output": self._adb.run_fastboot("-s", serial, "erase", partition)}

    @destructive_operation
    def fastboot_boot(self, serial: str, image_path: str) -> dict[str, Any]:
        """POST /control/fastboot/boot: Boot one host image once without flashing it; the device runs the image until its next reboot."""
        image = self._host_path(image_path)
        if not image.is_file():
            raise AdbError("FILE_NOT_FOUND", f"no host file at {image_path!r}")
        self._adb.require_fastboot_serial(serial)
        return {"output": self._adb.run_fastboot("-s", serial, "boot", str(image))}

    @destructive_operation
    def fastboot_reboot(self, serial: str, mode: str | None = None) -> dict[str, Any]:
        """POST /control/fastboot/reboot: Reboot a fastboot device; mode may be bootloader to answer in the bootloader."""
        mode = validate_fastboot_reboot_mode(mode)
        self._adb.require_fastboot_serial(serial)
        argv = ["-s", serial, "reboot"]
        if mode:
            argv.append(mode)
        return {"output": self._adb.run_fastboot(*argv)}

    @destructive_operation
    def sideload(self, serial: str, zip_path: str) -> dict[str, Any]:
        """POST /control/devices/{serial}/sideload: Sideload one host zip to a device in sideload mode, such as a recovery ROM from TWRP."""
        zip_file = self._host_path(zip_path)
        if not zip_file.is_file():
            raise AdbError("FILE_NOT_FOUND", f"no host file at {zip_path!r}")
        self._adb.require_serial(serial, SIDELOAD_STATES)
        return {
            "output": self._adb.run(
                "-s", serial, "sideload", str(zip_file), timeout=IMAGE_TIMEOUT
            )
        }
