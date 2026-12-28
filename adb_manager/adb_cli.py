"""The adb CLI transport: one fixed-argv subprocess per operation.

The connector wraps the adb command-line tool, never a third-party adb
library: every call is a fixed argv list (never a shell string, never
``shell=True``), runs with stdin detached (``adb shell`` inside read loops
drains the caller's stdin), and is bounded by a timeout. Device-targeted
calls validate their serial against ``adb devices`` first, and arguments
that reach a device shell are quoted so the device re-parses the caller's
argv instead of a shell string.
"""

from __future__ import annotations

import ipaddress
import os
import re
import shlex
import subprocess
from collections.abc import Mapping
from pathlib import Path
from typing import Any

#: The seconds one adb call may run before the connector refuses it.
DEFAULT_TIMEOUT = 120.0

#: The ``adb devices`` state that marks a device usable for commands.
_READY_STATE = "device"

#: Every state token ``adb devices`` can report for a device line.
_KNOWN_STATES = frozenset(
    {
        "device",
        "offline",
        "unauthorized",
        "authorizing",
        "recovery",
        "bootloader",
        "sideload",
        "fastboot",
    }
)

_PACKAGE = re.compile(r"^[A-Za-z0-9._]+$")
_KEYEVENT = re.compile(r"^[A-Za-z0-9_]+$")
_REBOOT_MODES = frozenset({"bootloader", "sideload"})
_ENDPOINT_HOSTNAME = re.compile(
    r"^[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?"
    r"(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?)*$"
)
_ENDPOINT_IPV4 = re.compile(
    r"^(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)"
    r"(?:\.(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)){3}$"
)
_PAIRING_CODE = re.compile(r"\d{6,8}", re.ASCII)


class AdbError(Exception):
    """One adb operation refused: a stable code, a message and the adb stderr."""

    def __init__(self, code: str, message: str, stderr: str = "") -> None:
        super().__init__(f"{code}: {message}")
        self.code = code
        self.message = message
        self.stderr = stderr


def quote_device_arg(value: str) -> str:
    """Quote one argument so a device shell re-parses it as a single token."""
    return shlex.quote(value)


def confine_host_path(root: Path, value: str) -> Path:
    """The host path ``value`` resolved under ``root``, refused when it leaves the root.

    A relative path resolves against the root. Symbolic links resolve before the
    check, so a link inside the root that points outside it is refused too.
    """
    base = root.resolve()
    path = (base / value).resolve()
    if path != base and base not in path.parents:
        raise AdbError(
            "HOST_PATH_OUTSIDE_ROOT",
            f"{value!r} resolves outside the host root {str(base)!r}",
        )
    return path


def host_root_from(environ: Mapping[str, str]) -> Path:
    """The host directory every host path stays under: ``ADB_MANAGER_HOST_ROOT``, else the working directory."""
    return Path(environ.get("ADB_MANAGER_HOST_ROOT") or Path.cwd())


def validate_package(package: str) -> str:
    """The package name, refused when it is not a plain Android package id."""
    if not _PACKAGE.match(package):
        raise AdbError("BAD_PACKAGE", f"{package!r} is not a package name")
    return package


_PM_FLAGS = frozenset({"-f", "-d", "-e", "-s", "-3", "-i", "-u", "-a"})


def validate_package_filter(value: str) -> str:
    """The ``pm list packages`` filter: a known flag or a plain package-name token."""
    if value in _PM_FLAGS or _PACKAGE.match(value):
        return value
    raise AdbError("BAD_PACKAGE_FILTER", f"{value!r} is not a package filter")


def validate_filter_specs(value: str) -> list[str]:
    """The logcat filter tokens, refused when one reads as an adb option.

    A ``-``-leading token would reach ``adb logcat``'s own option parser
    (``-f`` writes the log to a host file), so the filter expression is
    split into tokens and every token must read as a filter, not an option.
    """
    tokens = value.split()
    for token in tokens:
        if token.startswith("-"):
            raise AdbError(
                "BAD_FILTER_SPEC",
                f"{token!r} reads as an adb option, not a filter spec",
            )
    return tokens


def validate_keyevent(key: str) -> str:
    """The key event name or keycode, refused when it is not a plain token."""
    if not _KEYEVENT.match(key):
        raise AdbError("BAD_KEYEVENT", f"{key!r} is not a key event")
    return key


def validate_reboot_mode(mode: str | None) -> str | None:
    """The reboot mode, refused when adb does not know it."""
    if mode is not None and mode not in _REBOOT_MODES:
        raise AdbError("BAD_REBOOT_MODE", f"{mode!r} is not a reboot mode")
    return mode


def _endpoint_reason(value: str) -> str:
    """Why ``value`` is not a ``host:port`` endpoint; empty when it is one."""
    if value.startswith("-"):
        return f"{value!r} reads as an adb option, not an endpoint"
    host, sep, port = value.rpartition(":")
    if not sep or not host or not port:
        return f"{value!r} is not a host:port endpoint"
    if host.startswith("[") or host.endswith("]"):
        bracketed = host.startswith("[") and host.endswith("]") and len(host) > 2
        if not bracketed:
            return f"{host!r} is not a bracketed IPv6 host"
        try:
            ipaddress.IPv6Address(host[1:-1])
        except ValueError:
            return f"{host!r} is not a bracketed IPv6 host"
    elif host.replace(".", "").isdigit():
        if not _ENDPOINT_IPV4.match(host):
            return f"{host!r} is not an IPv4 address"
    elif not _ENDPOINT_HOSTNAME.match(host):
        return f"{host!r} is not a hostname"
    if not port.isdigit() or not 1 <= int(port) <= 65535:
        return f"{port!r} is not a port from 1 to 65535"
    return ""


def validate_endpoint(value: str) -> str:
    """The ``host:port`` endpoint, refused when it is not an address adb can dial.

    The host is an IPv4 address, a hostname or a bracketed IPv6 address and
    the port is a number from 1 to 65535; a ``-``-leading value would reach
    ``adb``'s own option parser, so it is refused with the shape itself.
    """
    reason = _endpoint_reason(value)
    if reason:
        raise AdbError("BAD_ENDPOINT", reason)
    return value


def validate_pairing_code(code: str) -> str:
    """The pairing code, refused when it is not six to eight digits."""
    if not _PAIRING_CODE.fullmatch(code):
        raise AdbError(
            "BAD_PAIRING_CODE", f"{code!r} is not a six-to-eight-digit pairing code"
        )
    return code


def parse_device_states(text: str) -> dict[str, str]:
    """Serial -> state from ``adb devices`` output, which is tab separated."""
    states: dict[str, str] = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith(("List of", "*", "#")):
            continue
        serial, _, state = line.partition("\t")
        if serial and state:
            states[serial] = state.strip()
    return states


def parse_device_details(text: str) -> list[dict[str, str]]:
    """One record per line of ``adb devices -l`` output.

    The details table is space aligned and a serial may itself contain
    spaces, so the first token that is a known device state is the state
    column and everything before it is the serial.
    """
    records: list[dict[str, str]] = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith(("List of", "*", "#")):
            continue
        tokens = line.split()
        state_at = next(
            (index for index, token in enumerate(tokens) if token in _KNOWN_STATES),
            None,
        )
        if state_at is None or state_at == 0:
            continue
        record = {"serial": " ".join(tokens[:state_at]), "state": tokens[state_at]}
        for token in tokens[state_at + 1 :]:
            key, sep, value = token.partition(":")
            if sep and key:
                record[key] = value
        records.append(record)
    return records


def parse_getprop(text: str) -> dict[str, str]:
    """The ``[key]: [value]`` table of ``adb shell getprop``."""
    props: dict[str, str] = {}
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("[") or not line.endswith("]"):
            continue
        key, _, value = line[1:-1].partition("]: [")
        if key:
            props[key] = value
    return props


def parse_packages(text: str) -> list[str]:
    """The package names of ``adb shell pm list packages`` output."""
    return [
        line.strip().removeprefix("package:")
        for line in text.splitlines()
        if line.strip().startswith("package:")
    ]


def parse_mdns_services(text: str) -> list[dict[str, str]]:
    """One record per line of ``adb mdns services`` output.

    The listing is tab separated — service, transport and address — under a
    header line; a listing without records holds none.
    """
    services: list[dict[str, str]] = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith(("List of", "*", "#")):
            continue
        parts = [part.strip() for part in line.split("\t")]
        if len(parts) != 3 or not all(parts):
            continue
        services.append(
            {"service": parts[0], "transport": parts[1], "address": parts[2]}
        )
    return services


def parse_package_info(text: str) -> dict[str, Any]:
    """The version fields of ``dumpsys package`` output, plus the raw dump."""
    version_name = re.search(r"versionName=(\S+)", text)
    version_code = re.search(r"versionCode=(\d+)", text)
    return {
        "version_name": version_name.group(1) if version_name else None,
        "version_code": int(version_code.group(1)) if version_code else None,
        "raw": text,
    }


def _as_int(value: str | None) -> int | None:
    try:
        return int(value) if value is not None else None
    except ValueError:
        return None


def parse_battery(text: str) -> dict[str, Any]:
    """The fields of ``adb shell dumpsys battery``, values kept as read.

    ``temperature`` is reported in tenths of a degree Celsius; ``raw``
    carries the whole dump for the fields this reader does not name.
    """
    fields: dict[str, str] = {}
    for line in text.splitlines():
        stripped = line.strip()
        if ":" not in stripped:
            continue
        key, _, value = stripped.partition(":")
        fields[key.strip().lower()] = value.strip()
    temperature = _as_int(fields.get("temperature"))
    powered = any(
        fields.get(f"{source.lower()} powered") == "true"
        for source in ("AC", "USB", "Wireless", "Dock")
    )
    return {
        "level": _as_int(fields.get("level")),
        "health": fields.get("health"),
        "temperature_c": temperature / 10 if temperature is not None else None,
        "powered": powered,
        "raw": text,
    }


def _env_timeout(value: str | None) -> float:
    try:
        return float(value) if value else DEFAULT_TIMEOUT
    except ValueError:
        return DEFAULT_TIMEOUT


class AdbCli:
    """The adb CLI, wrapped: fixed argv, detached stdin, bounded, validated."""

    def __init__(self, adb: str = "adb", timeout: float = DEFAULT_TIMEOUT) -> None:
        self._adb = adb
        self._timeout = timeout

    @classmethod
    def from_env(cls, environ: Mapping[str, str] = os.environ) -> AdbCli:
        """The client the settings declare: ``ADB_MANAGER_ADB``, ``ADB_MANAGER_TIMEOUT``."""
        return cls(
            adb=environ.get("ADB_MANAGER_ADB") or "adb",
            timeout=_env_timeout(environ.get("ADB_MANAGER_TIMEOUT")),
        )

    def run(self, *argv: str, timeout: float | None = None) -> str:
        """Run one fixed adb argv list; the text it wrote to stdout."""
        return self._run(argv, timeout, binary=False)

    def run_bytes(self, *argv: str, timeout: float | None = None) -> bytes:
        """Run one fixed adb argv list; the bytes it wrote to stdout."""
        return self._run(argv, timeout, binary=True)

    def _run(self, argv: tuple[str, ...], timeout: float | None, binary: bool) -> Any:
        command = (self._adb, *argv)
        try:
            proc = subprocess.run(
                command,
                stdin=subprocess.DEVNULL,
                capture_output=True,
                timeout=timeout if timeout is not None else self._timeout,
                check=False,
            )
        except FileNotFoundError:
            raise AdbError(
                "ADB_NOT_FOUND",
                f"the adb executable {self._adb!r} does not exist or is not on PATH",
            ) from None
        except subprocess.TimeoutExpired:
            raise AdbError(
                "ADB_TIMEOUT", f"adb {' '.join(argv[:2])} ran past its bound"
            ) from None
        if proc.returncode != 0:
            stderr = proc.stderr.decode("utf-8", "replace").strip()
            raise AdbError(
                "COMMAND_FAILED",
                stderr or f"adb exited with code {proc.returncode}",
                stderr,
            )
        return proc.stdout if binary else proc.stdout.decode("utf-8", "replace")

    def devices(self) -> list[dict[str, str]]:
        """The devices the adb server sees, with their state and details."""
        return parse_device_details(self.run("devices", "-l"))

    def require_serial(self, serial: str) -> None:
        """Refuse every serial the adb server does not hold in the ready state."""
        states = parse_device_states(self.run("devices"))
        state = states.get(serial)
        if state is None:
            raise AdbError(
                "DEVICE_NOT_FOUND", f"the adb server holds no device {serial!r}"
            )
        if state != _READY_STATE:
            raise AdbError("DEVICE_NOT_READY", f"device {serial!r} is {state}")
