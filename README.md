# Portside

![GitHub last commit](https://img.shields.io/github/last-commit/Knuckles-Team/portside)

> MCP connector for Android devices over the adb CLI.

## Overview

The SDK serves everything over MCP: tools, prompts, skills, ontology resources and the data-source declaration (`connector://resources`).

The connector wraps the `adb` command-line tool as fixed argv subprocesses: no shell string, stdin detached, every call bounded by a timeout and every device serial checked against `adb devices` before the call. It needs an `adb` executable (the Android platform-tools) and an adb server that already sees the devices over USB or TLS; it never starts or stops that server. `pair_device`, `connect_device` and `disconnect_device` register endpoints with the running server — registration precedes any visible device, so they carry no serial check — and `mdns_services` reads what the server's discovery found; the pairing port differs from the connect port, and the discovery listing reveals the connect endpoint. The `fastboot_*` tools drive the fastboot binary that ships beside adb — `PORTSIDE_FASTBOOT` overrides its location — and a fastboot device never appears in `adb devices`, so those tools validate their serial against `fastboot devices`; `sideload` streams a host zip to a device the adb server holds in sideload mode. It runs with the privileges of the serving user, and every host file it reads or writes stays under one host directory. See `specs/portside/`.

## Tools

The SDK serves one tool per `Api` method of `portside/api_client.py`, named `<prefix>_<method>`. The verb in each docstring sets the risk class: every write-verb operation is destructive, so the SDK asks the caller to confirm before it runs; the reads never ask.

| Tool | Risk | What it does |
|---|---|---|
| `portside_list_devices` | read | List the devices the adb server sees with serial, model, product and transport. |
| `portside_get_props` | read | Read the device property table; keys narrows the getprop dump to those names. |
| `portside_list_packages` | read | List installed packages; package_filter is -3 for third-party, -s for system or empty for all. |
| `portside_get_package_info` | read | Read one package record: version, code, sizes, permissions and components. |
| `portside_screencap` | destructive | Capture the framebuffer as PNG through the device and adb pull, refusing a stream that is not a PNG; dest writes the image to that host path instead of returning base64. |
| `portside_logcat_tail` | read | Read the tail of the logcat buffer; lines caps the count and filter_specs is a whitespace-separated logcat filter expression. |
| `portside_disk_usage` | read | Read the df filesystem table of the device. |
| `portside_battery_state` | read | Read the dumpsys battery record: level, health, temperature and power source. |
| `portside_pull_file` | destructive | Pull one device file to a host path; remote is required and dest defaults to the file name. |
| `portside_shell` | destructive | Run one adb shell command on the device as a fixed argv list, never a shell string. |
| `portside_input_tap` | destructive | Tap one screen point on the device. |
| `portside_input_swipe` | destructive | Drag or swipe between two screen points over a duration in milliseconds. |
| `portside_input_text` | destructive | Type text into the focused field of the device. |
| `portside_keyevent` | destructive | Send one key event by name or keycode, such as BACK or KEYCODE_HOME. |
| `portside_install_apk` | destructive | Install one host APK on the device; reinstall and grant_permissions map to adb install flags. |
| `portside_push_file` | destructive | Push one host file to a device path. |
| `portside_pm_disable` | destructive | Disable one package for user 0; reversible with pm_enable. |
| `portside_pm_enable` | destructive | Re-enable one disabled package for user 0. |
| `portside_uninstall_package` | destructive | Uninstall one package from the device; keep_data preserves its data for a later reinstall. |
| `portside_clear_app_data` | destructive | Erase all data of one app package with pm clear. |
| `portside_reboot_device` | destructive | Reboot the device; mode defaults to the system and may be bootloader or sideload. |
| `portside_pair_device` | destructive | Pair the adb server with one wireless endpoint; addr names the pairing port, which differs from the connect port, and code is the six-to-eight-digit code the device shows. |
| `portside_connect_device` | destructive | Register one wireless endpoint with the adb server and connect to it; the endpoint is the host:port the mDNS discovery reveals. |
| `portside_disconnect_device` | destructive | Drop one wireless endpoint the adb server has registered. |
| `portside_mdns_services` | read | List the mDNS services the adb server has discovered, each with its service name, transport and connect address. |
| `portside_fastboot_devices` | read | List the devices the fastboot host sees, each with its serial and state. |
| `portside_fastboot_flash` | destructive | Write one host image to one device partition; the write is irreversible and the image must exist under the host root. |
| `portside_fastboot_erase` | destructive | Erase one device partition; the erase is irreversible. |
| `portside_fastboot_boot` | destructive | Boot one host image once without flashing it; the device runs the image until its next reboot. |
| `portside_fastboot_reboot` | destructive | Reboot a fastboot device; mode may be bootloader to answer in the bootloader. |
| `portside_sideload` | destructive | Sideload one host zip to a device in sideload mode, such as a recovery ROM from TWRP. |

## Data sources

Declared in `portside/connector_sources.py` and served as `connector://resources`. The per-device sources fan out over the serial of each device the devices source returns.

| Source | Tool | Record type |
|---|---|---|
| `portside-devices` | `portside_list_devices` | `AndroidDevice` |
| `portside-packages` | `portside_list_packages` | `AppPackage` (linked to its device by `installedOn`) |
| `portside-props` | `portside_get_props` | `DeviceProbe` |
| `portside-battery` | `portside_battery_state` | `DeviceObservation` |

## Installation

The package, the command, the served connector and the repository are all named `portside`. Every setting starts with `PORTSIDE_`.

```bash
pip install portside
portside --transport stdio
```

For HTTP, `portside --transport streamable-http --host 0.0.0.0 --port 8000`. From a checkout instead of PyPI: `pip install "portside @ git+https://github.com/Knuckles-Team/portside"`. The connector is also published as a container image by the shared release pipeline; the image must reach an adb server that sees the devices.

## Configuration

| Variable | Kind | Meaning |
|---|---|---|
| `PORTSIDE_ADB` | Executable | The adb executable; default `adb` on `PATH`. |
| `PORTSIDE_FASTBOOT` | Executable | The fastboot executable; default the `fastboot` beside the adb executable, else `fastboot` on `PATH`. |
| `PORTSIDE_TIMEOUT` | Limit | The seconds one adb call may run; default 120. An APK install has its own 300 s bound; a partition write and a sideload stream whole images under a 600 s bound. |
| `PORTSIDE_HOST_ROOT` | Directory | The host directory every host path (`dest`, `local`, `path`, `image_path`, `zip_path`) stays under; default the server's working directory. A path outside it is refused. |

No credential is needed: device trust lives in the adb server. Transport, TLS profile and retries for the MCP side are SDK components; see the scion-sdk documentation for the inherited `SCION_*` and `MCP_*` variables.

## Specifications

Every behavior is a row in `specs/portside/` with a bound test (`specs/README.md` indexes the specs). Status is computed, never written.

## Development

```bash
uv sync --all-extras
uv run pytest
uvx pre-commit run --all-files
```

`AGENTS.md` holds the contributor guidance, the spec-driven flow and the release steps (bump first, tag last).

## License

MIT. See `LICENSE`.
