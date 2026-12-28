# CONN-ADB-MANAGER — Adb Manager connector

Part: conn.infra.adb-manager — adb-manager

Owner: adb-manager.

## Outcome

The Adb Manager connector serves one MCP tool per adb operation the recorded surface names, over the adb CLI on the machine that serves it.

## Scope

In scope: the operations, the adb CLI wrapper, source mappings, prompts, skills and ontology of Adb Manager.
Out of scope: server start, tests of SDK behavior, version files, container files and gates (the SDK and pipelines own them).

## Why a new spec

No spec in this repository owns the Adb Manager operations.

## User Scenarios & Testing

### User Story 1 - Drive a device fleet through one safe surface (Priority: P1)

The user is an MCP client on the serving host. The outcome is the full recorded operation set — inventory reads and device control — each reachable as one tool, each adb call wrapped as a fixed argv list.

**Acceptance scenarios**

1. **Given** the connector is installed and the adb server sees a device, **When** the SDK serves it, **Then** the catalog holds one tool per recorded operation and `adb_manager_list_devices` returns the device list.
2. **Given** a caller passes a malformed key event or an unknown serial, **When** the tool runs, **Then** the connector refuses with a stable code before adb runs.

Independent test: the bound tests of `CONN-ADB-MANAGER-R001` and `CONN-ADB-MANAGER-R002`.

### User Story 2 - Roll device data up and guard the destructive end (Priority: P1)

The user is the platform operator. The outcome is device, package, probe and observation records that reach the core ontology, every write-verb operation confirmed through the SDK guard, and host files read or written only under one configured host directory.

**Acceptance scenarios**

1. **Given** the source declaration is loaded, **When** the runner reads it, **Then** every declared class reaches the core namespace and every package record names the device it is installed on.
2. **Given** a caller invokes any write-verb operation, **When** the SDK serves the call, **Then** the guard asks the caller to confirm before the device or the host is touched.
3. **Given** a caller names a host path outside the host root, **When** a screencap, pull, push or install runs, **Then** the connector refuses with `HOST_PATH_OUTSIDE_ROOT` before adb runs.

Independent test: the bound tests of `CONN-ADB-MANAGER-R003`, `CONN-ADB-MANAGER-R004` and `CONN-ADB-MANAGER-R005`.

## Requirements

- **FR-001**: One tool per recorded operation, named by the SDK (`CONN-ADB-MANAGER-R001`).
- **FR-002**: The adb CLI is the only transport, wrapped as fixed argv with detached stdin, a bound and validated serials (`CONN-ADB-MANAGER-R002`).
- **FR-003**: Declared sources roll up to the core ontology (`CONN-ADB-MANAGER-R003`).
- **FR-004**: Every write-verb operation, including the free-form device shell, confirms through the SDK guard; the effect follows the verb (`CONN-ADB-MANAGER-R004`).
- **FR-005**: Every host path a tool reads or writes stays under one configured host directory (`CONN-ADB-MANAGER-R005`).

## Success Criteria

- **SC-001**: The served catalog holds exactly one tool per operation and the parity test passes (`CONN-ADB-MANAGER-R001`).
- **SC-002**: No adb call runs through a shell string or past its bound (`CONN-ADB-MANAGER-R002`).
- **SC-003**: Every declared class reaches the core namespace (`CONN-ADB-MANAGER-R003`).
- **SC-004**: Every write-verb operation is declared destructive and every read carries no declaration (`CONN-ADB-MANAGER-R004`).
- **SC-005**: No host path outside the host root reaches an adb call (`CONN-ADB-MANAGER-R005`).

## Edge Cases

- A serial with a space (a TLS mDNS serial) parses from `adb devices -l` by state-token scan, not by column position.
- A device that is offline or unauthorized refuses with DEVICE_NOT_READY before any command runs.
- A device shell argument with spaces reaches the device as one token through quoting.
- An APK install outlasts the read bound: the install carries its own 300 s bound.
- A host path given as `..` segments, an absolute path or a symbolic link that leads outside the host root refuses before adb runs.

## Assumptions

- The adb server on the serving host already sees the devices; the connector never starts it.
- The fleet lockfile standard (uv.lock revision 5) applies to this repository.
- The SDK pin `scion-sdk[mcp]>=0.15.1,<0.16` is the one the fleet connectors carry.
- The operator sets `ADB_MANAGER_HOST_ROOT` to the directory the connector may read and write on the serving host; unset, it is the server's working directory.
