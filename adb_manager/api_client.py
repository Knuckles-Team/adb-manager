"""The Adb Manager API operations, generated from adb-surface.json. The SDK serves one MCP tool per public method.

The HTTP verb in each docstring sets the tool's risk class: GET is read-only,
PUT and POST write, DELETE is destructive and asks the caller to confirm.
"""

from typing import Any

from scion_sdk.mcp.destructive import destructive_operation


def _compact(values: dict[str, Any]) -> dict[str, Any]:
    """The arguments the caller set; an unset optional argument is not sent."""
    return {key: value for key, value in values.items() if value is not None}


def _result(response: Any) -> dict[str, Any]:
    """The decoded body, or an empty object for a reply with no body."""
    return response.json() if getattr(response, "content", b"") else {}


class Api:
    """One method per Adb Manager API operation."""

    def __init__(self, http: Any) -> None:
        self._http = http

    def list_devices(self) -> dict[str, Any]:
        """GET /inventory/devices: List the devices the adb server sees with serial, model, product and transport."""
        return _result(
            self._http.get(
                "/inventory/devices",
            )
        )

    def get_props(self, serial: str, keys: str | None = None) -> dict[str, Any]:
        """GET /inventory/devices/{serial}/props: Read the device property table; keys narrows the getprop dump to those names."""
        return _result(
            self._http.get(
                f"/inventory/devices/{serial}/props",
                params=_compact({"keys": keys}),
            )
        )

    def list_packages(self, serial: str, package_filter: str | None = None) -> dict[str, Any]:
        """GET /inventory/devices/{serial}/packages: List installed packages; package_filter is -3 for third-party, -s for system or empty for all."""
        return _result(
            self._http.get(
                f"/inventory/devices/{serial}/packages",
                params=_compact({"package_filter": package_filter}),
            )
        )

    def get_package_info(self, serial: str, package: str) -> dict[str, Any]:
        """GET /inventory/devices/{serial}/packages/{package}: Read one package record: version, code, sizes, permissions and components."""
        return _result(
            self._http.get(
                f"/inventory/devices/{serial}/packages/{package}",
            )
        )

    def screencap(self, serial: str, dest: str | None = None) -> dict[str, Any]:
        """GET /inventory/devices/{serial}/screencap: Capture the framebuffer as PNG; dest writes the image to that host path instead of returning base64."""
        return _result(
            self._http.get(
                f"/inventory/devices/{serial}/screencap",
                params=_compact({"dest": dest}),
            )
        )

    def logcat_tail(self, serial: str, lines: int | None = None, package_filter: str | None = None) -> dict[str, Any]:
        """GET /inventory/devices/{serial}/logcat: Read the tail of the logcat buffer; lines caps the count and filter is a tag expression."""
        return _result(
            self._http.get(
                f"/inventory/devices/{serial}/logcat",
                params=_compact({"lines": lines, "package_filter": package_filter}),
            )
        )

    def disk_usage(self, serial: str) -> dict[str, Any]:
        """GET /inventory/devices/{serial}/df: Read the df filesystem table of the device."""
        return _result(
            self._http.get(
                f"/inventory/devices/{serial}/df",
            )
        )

    def battery_state(self, serial: str) -> dict[str, Any]:
        """GET /inventory/devices/{serial}/battery: Read the dumpsys battery record: level, health, temperature and power source."""
        return _result(
            self._http.get(
                f"/inventory/devices/{serial}/battery",
            )
        )

    def pull_file(self, serial: str, remote: str | None = None, dest: str | None = None) -> dict[str, Any]:
        """GET /inventory/devices/{serial}/file: Pull one device file to a host path; remote is required and dest defaults to the file name."""
        return _result(
            self._http.get(
                f"/inventory/devices/{serial}/file",
                params=_compact({"remote": remote, "dest": dest}),
            )
        )

    def shell(self, serial: str, command: list[Any]) -> dict[str, Any]:
        """POST /control/devices/{serial}/shell: Run one adb shell command on the device as a fixed argv list, never a shell string."""
        return _result(
            self._http.post(
                f"/control/devices/{serial}/shell",
                json=_compact({"command": command}),
            )
        )

    def input_tap(self, serial: str, x: int, y: int) -> dict[str, Any]:
        """POST /control/devices/{serial}/input/tap: Tap one screen point on the device."""
        return _result(
            self._http.post(
                f"/control/devices/{serial}/input/tap",
                json=_compact({"x": x, "y": y}),
            )
        )

    def input_swipe(self, serial: str, x1: int, y1: int, x2: int, y2: int, duration_ms: int | None = None) -> dict[str, Any]:
        """POST /control/devices/{serial}/input/swipe: Drag or swipe between two screen points over a duration in milliseconds."""
        return _result(
            self._http.post(
                f"/control/devices/{serial}/input/swipe",
                json=_compact({"x1": x1, "y1": y1, "x2": x2, "y2": y2, "duration_ms": duration_ms}),
            )
        )

    def input_text(self, serial: str, text: str) -> dict[str, Any]:
        """POST /control/devices/{serial}/input/text: Type text into the focused field of the device."""
        return _result(
            self._http.post(
                f"/control/devices/{serial}/input/text",
                json=_compact({"text": text}),
            )
        )

    def keyevent(self, serial: str, key: str) -> dict[str, Any]:
        """POST /control/devices/{serial}/input/keyevent: Send one key event by name or keycode, such as BACK or KEYCODE_HOME."""
        return _result(
            self._http.post(
                f"/control/devices/{serial}/input/keyevent",
                json=_compact({"key": key}),
            )
        )

    def install_apk(self, serial: str, path: str, reinstall: bool | None = None, grant_permissions: bool | None = None) -> dict[str, Any]:
        """POST /control/devices/{serial}/install: Install one host APK on the device; reinstall and grant_permissions map to adb install flags."""
        return _result(
            self._http.post(
                f"/control/devices/{serial}/install",
                json=_compact({"path": path, "reinstall": reinstall, "grant_permissions": grant_permissions}),
            )
        )

    def push_file(self, serial: str, local: str, remote: str) -> dict[str, Any]:
        """POST /control/devices/{serial}/push: Push one host file to a device path."""
        return _result(
            self._http.post(
                f"/control/devices/{serial}/push",
                json=_compact({"local": local, "remote": remote}),
            )
        )

    def pm_disable(self, serial: str, package: str) -> dict[str, Any]:
        """POST /control/devices/{serial}/pm/disable: Disable one package for user 0; reversible with pm_enable."""
        return _result(
            self._http.post(
                f"/control/devices/{serial}/pm/disable",
                json=_compact({"package": package}),
            )
        )

    def pm_enable(self, serial: str, package: str) -> dict[str, Any]:
        """POST /control/devices/{serial}/pm/enable: Re-enable one disabled package for user 0."""
        return _result(
            self._http.post(
                f"/control/devices/{serial}/pm/enable",
                json=_compact({"package": package}),
            )
        )

    @destructive_operation
    def uninstall_package(self, serial: str, package: str, keep_data: bool | None = None) -> dict[str, Any]:
        """DELETE /control/devices/{serial}/packages/{package}: Uninstall one package from the device; keep_data preserves its data for a later reinstall."""
        return _result(
            self._http.delete(
                f"/control/devices/{serial}/packages/{package}",
                params=_compact({"keep_data": keep_data}),
            )
        )

    @destructive_operation
    def clear_app_data(self, serial: str, package: str) -> dict[str, Any]:
        """POST /control/devices/{serial}/pm/clear: Erase all data of one app package with pm clear."""
        return _result(
            self._http.post(
                f"/control/devices/{serial}/pm/clear",
                json=_compact({"package": package}),
            )
        )

    @destructive_operation
    def reboot_device(self, serial: str, mode: str | None = None) -> dict[str, Any]:
        """POST /control/devices/{serial}/reboot: Reboot the device; mode defaults to the system and may be bootloader or sideload."""
        return _result(
            self._http.post(
                f"/control/devices/{serial}/reboot",
                json=_compact({"mode": mode}),
            )
        )
