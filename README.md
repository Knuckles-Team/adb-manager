# adb-manager

![PyPI - Version](https://img.shields.io/pypi/v/adb-manager)
![PyPI - License](https://img.shields.io/pypi/l/adb-manager)
![GitHub last commit](https://img.shields.io/github/last-commit/Knuckles-Team/adb-manager)

> MCP connector for Adb Manager.

## Overview

The connector serves the Adb Manager API over MCP, one tool per operation. The SDK serves everything over MCP: tools, prompts, skills, ontology resources and the data-source declaration (`connector://resources`).

## Tools

The SDK serves one tool per `Api` method of `adb_manager/api_client.py`, named `<prefix>_<method>`. The risk class of each tool comes from the operation's declared effect; destructive operations ask for confirmation.

| Tool | What it does |
|---|---|
| `adb_manager_list_devices` | GET /inventory/devices: List the devices the adb server sees with serial, model, product and transport. |
| `adb_manager_get_props` | GET /inventory/devices/{serial}/props: Read the device property table; keys narrows the getprop dump to those names. |
| `adb_manager_list_packages` | GET /inventory/devices/{serial}/packages: List installed packages; package_filter is -3 for third-party, -s for system or empty for all. |
| `adb_manager_get_package_info` | GET /inventory/devices/{serial}/packages/{package}: Read one package record: version, code, sizes, permissions and components. |
| `adb_manager_screencap` | GET /inventory/devices/{serial}/screencap: Capture the framebuffer as PNG; dest writes the image to that host path instead of returning base64. |
| `adb_manager_logcat_tail` | GET /inventory/devices/{serial}/logcat: Read the tail of the logcat buffer; lines caps the count and filter is a tag expression. |
| `adb_manager_disk_usage` | GET /inventory/devices/{serial}/df: Read the df filesystem table of the device. |
| `adb_manager_battery_state` | GET /inventory/devices/{serial}/battery: Read the dumpsys battery record: level, health, temperature and power source. |
| `adb_manager_pull_file` | GET /inventory/devices/{serial}/file: Pull one device file to a host path; remote is required and dest defaults to the file name. |
| `adb_manager_shell` | POST /control/devices/{serial}/shell: Run one adb shell command on the device as a fixed argv list, never a shell string. |
| `adb_manager_input_tap` | POST /control/devices/{serial}/input/tap: Tap one screen point on the device. |
| `adb_manager_input_swipe` | POST /control/devices/{serial}/input/swipe: Drag or swipe between two screen points over a duration in milliseconds. |
| `adb_manager_input_text` | POST /control/devices/{serial}/input/text: Type text into the focused field of the device. |
| `adb_manager_keyevent` | POST /control/devices/{serial}/input/keyevent: Send one key event by name or keycode, such as BACK or KEYCODE_HOME. |
| `adb_manager_install_apk` | POST /control/devices/{serial}/install: Install one host APK on the device; reinstall and grant_permissions map to adb install flags. |
| `adb_manager_push_file` | POST /control/devices/{serial}/push: Push one host file to a device path. |
| `adb_manager_pm_disable` | POST /control/devices/{serial}/pm/disable: Disable one package for user 0; reversible with pm_enable. |
| `adb_manager_pm_enable` | POST /control/devices/{serial}/pm/enable: Re-enable one disabled package for user 0. |
| `adb_manager_uninstall_package` | DELETE /control/devices/{serial}/packages/{package}: Uninstall one package from the device; keep_data preserves its data for a later reinstall. |
| `adb_manager_clear_app_data` | POST /control/devices/{serial}/pm/clear: Erase all data of one app package with pm clear. |
| `adb_manager_reboot_device` | POST /control/devices/{serial}/reboot: Reboot the device; mode defaults to the system and may be bootloader or sideload. |

## Data sources

Declared in `adb_manager/connector_sources.py` and served as `connector://resources`.

| Source | Tool | Record type |
|---|---|---|
| `adb_manager_packages` | `adb_manager_get_package_info` | `AdbManagerItem` |

## Installation

```bash
pip install adb-manager
adb-manager --transport stdio
```

For HTTP, `adb-manager --transport streamable-http --host 0.0.0.0 --port 8000`. The connector is also published as a container image by the shared release pipeline.

## Configuration

| Variable | Kind | Meaning |
|---|---|---|
| `ADB_MANAGER_BASE_URL` | Endpoint | The Adb Manager API base URL. |
| `ADB_MANAGER_TOKEN` | Credential (server-side only) | The bearer token the SDK sends; replace the scheme in `adb_manager/auth.py` to match the provider. |

Transport, auth, TLS profile, retries and credential rotation are SDK components; see the scion-sdk documentation for the inherited `SCION_*` and `MCP_*` variables.

## Specifications

Every behavior is a row in `specs/adb-manager/` with a bound test (`specs/README.md` indexes the specs). Status is computed, never written. `specs/adb-manager/research.md` ends with a `Reviewer:` line that reads `pending` until a different agent has run the `spec-red-team` skill.

## Development

```bash
uv sync --all-extras
uv run pytest
uvx pre-commit run --all-files
```

`AGENTS.md` holds the contributor guidance, the spec-driven flow and the release steps (bump first, tag last).

## License

MIT. See `LICENSE`.
