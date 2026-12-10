# CONN-ADB-MANAGER — Implementation plan

## Summary

This plan delivers the five rows of `CONN-ADB-MANAGER`: one MCP tool per recorded adb operation over a safely wrapped adb CLI, declared sources that roll up to the core ontology, the SDK destructive guard on the four destructive operations, and host paths kept under one host root. The live caller is the `adb-manager` console script served through the `scion_sdk.connector` entry point. The owner is the `adb_manager` package.

## Technical Context

- Language/Version: Python 3.12 to 3.14 (`requires-python >=3.12,<3.15`).
- Primary Dependencies: `scion-sdk[mcp]>=0.15.1,<0.16`; the adb CLI (Android platform-tools) on the serving host.
- Storage: none — the connector holds no store; the adb server holds device state.
- Testing: pytest under `tests/`; the pre-commit gates (connector-standard, secrets, spec, tests-fast).
- Target Platform: Linux hosts that reach devices over USB or TLS adb.
- Project Type: MCP connector package served through the `scion_sdk.connector` entry point.
- Performance Goals: one adb call bounded by `ADB_MANAGER_TIMEOUT` (default 120 s); an APK install bounded at 300 s.
- Constraints: no third-party adb library; no shell strings; no `owl:imports` in the ontology pack.
- Scale/Scope: 21 operations, 4 declared sources, a fleet of a handful of devices.

## Constitution Check

The constitution at `.specify/memory/constitution.md` holds. No article is violated: the connector adds no committed central file, the spec text names no third-party product, and every operation has one owner in this package.

## Project Structure

```text
adb_manager/
  __init__.py               # the one Connector declaration
  adb_cli.py                # the adb CLI transport: fixed argv, bound, validated
  api_client.py             # one method per operation
  auth.py                   # get_client over AdbCli.from_env
  connector_sources.py      # the four declared sources
  connector_contracts.py    # tool use, links, data locations, roles
  ontology/adb-manager.ttl  # the rollup to the core namespace
  prompts/                  # operator and steward prompts
  skills/                   # the operations skill
tests/
  test_adb_cli.py test_api_client.py test_sources.py test_ontology.py
specs/adb-manager/          # this spec
```

## Phase 0: Research

Three unknowns were resolved during research and are cited in `research.md`: the `adb devices` output is tab-separated (robust for serials with spaces), `pm disable-user` exists on the oldest fleet device (API 23), and the SDK source-declaration contract accepts plain-dict `for_each` and `edges`.

## Phase 1: Design

- **Owner:** the `adb_manager` package owns the adb CLI mapping; the SDK owns tool serving, risk classification and the destructive guard.
- **Cohesion:** one module per concern — transport (`adb_cli.py`), operations (`api_client.py`), declaration (`connector_sources.py`, `connector_contracts.py`, the ontology pack).
- **Dependency direction:** operations depend on the transport; the transport depends on nothing but the standard library; nothing in the package depends on the SDK except the decorator and the declaration helpers.
- **Interface depth:** none beyond the SDK's `Api` surface — the package adds one internal wrapper class (`adb_manager/adb_cli.py`, `AdbCli`) that only `adb_manager/api_client.py` calls.
- **Special cases:** serials with spaces (TLS mDNS), the 300 s install bound, host-file checks before install and push, host paths confined to the host root, and the device-shell quoting of `shell` and `input text`.
- **State:** the connector holds no state; every call is one subprocess and every result is shaped once.
- **Environment:** `ADB_MANAGER_ADB` names the adb executable (default `adb` on PATH), `ADB_MANAGER_TIMEOUT` bounds one call, `ADB_MANAGER_HOST_ROOT` names the host directory every host path stays under (default the working directory).

## Phase 2: Task approach

`tasks.md` holds one task per row, producer first. Rows that depend on none run in parallel. A task is checked when its `Spec:` trailer is on the default branch.

## Complexity Tracking

None. The constitution check passed.

## Build contract

Pure Python over the standard library and the SDK; no third-party adb library. The package declares `scion-sdk[mcp]>=0.15.1,<0.16`; the tests need only pytest. `uv.lock` is committed at the fleet revision standard and CI syncs it frozen.

## Production caller chain

An MCP caller invokes `adb_manager_<operation>`; the SDK serves the tool from `Api`; each method validates the serial and arguments and runs one adb argv list through `AdbCli`; the parsed result is shaped once. The declared sources are read by the SDK runner through `load_declaration`.

## Cross-repo seams

None. The rows depend only on the published `scion-sdk` package and the `adb` CLI on the serving host; the ontology pack and the source declaration are consumed through contracts scion-sdk and medulla already publish.
