# CONN-ADB-MANAGER — Quickstart

Run the unit proofs (the adb server need not be up for these):

```sh
uv run --frozen --no-sync python -m pytest tests -q
```

Run one operation against a live device — the adb server on the serving host must see the device first (`adb devices`):

```sh
uv run --frozen --no-sync python -c "from adb_manager.auth import get_client; print(get_client().list_devices())"
```

Scenario — capture, read, restore: `screencap` the device, `list_packages` with the `-3` filter to read the third-party set, then `pm_disable` one third-party package and `pm_enable` it back. The destructive end (`shell`, `uninstall_package`, `clear_app_data`, `reboot_device`) is confirmed through the SDK guard (`CONN-ADB-MANAGER-R004`) and is not part of the routine scenario.
