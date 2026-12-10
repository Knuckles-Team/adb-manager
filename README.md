# adb-manager

MCP connector for Android devices over the adb CLI. The SDK serves everything over MCP: tools, prompts,
skills, ontology resources and the data-source declaration (`connector://resources`).

    pip install adb-manager
    adb-manager --transport stdio

The connector wraps the `adb` command-line tool — never a third-party adb library — as fixed argv
subprocesses: no shell, stdin detached, every call bounded by a timeout and every device serial
validated against `adb devices` before the call.

Requirements: an `adb` executable (the Android platform-tools) and an adb server that sees your
devices over USB or TLS. The connector never starts or stops the server itself.

Settings: `ADB_MANAGER_ADB` (the adb executable, default `adb` on PATH), `ADB_MANAGER_TIMEOUT`
(the seconds one adb call may run, default 120).

Read tools list devices, read props, packages, package info, screenshots, logcat, disk usage and
battery. Control tools drive the device: shell, input, install, push, pull and pm disable/enable.
Uninstall, clear app data and reboot are destructive: the SDK asks the caller to confirm before
they run.

The connector runs with the privileges of the serving user. `dest` paths (`screencap`, `pull_file`)
are host paths the caller picks; confine them to a deployment directory as your deployment requires.
