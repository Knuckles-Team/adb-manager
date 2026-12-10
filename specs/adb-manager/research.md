# CONN-ADB-MANAGER — Research

## Grounding

- The adb CLI is the only transport: `adb_manager/adb_cli.py:272` runs every call as one fixed argv subprocess with stdin detached, and `adb_manager/adb_cli.py:276` bounds it (`CONN-ADB-MANAGER-R002`).
- `adb devices` is tab-separated and `adb devices -l` is space-aligned, verified on the fleet host: the states parser splits on tabs (`adb_manager/adb_cli.py:131`) and the details parser scans for the state token (`CONN-ADB-MANAGER-R002`).
- The serial is validated against `adb devices` before every device-targeted call (`adb_manager/adb_cli.py:301`), and device-shell arguments are quoted with `shlex.quote` (`adb_manager/adb_cli.py:57`).
- The SDK owns tool serving and risk classification: the docstring verb line and the `@destructive_operation` decorator at `adb_manager/api_client.py:138`, `adb_manager/api_client.py:248`, `adb_manager/api_client.py:261` and `adb_manager/api_client.py:268` are the whole declaration surface (`CONN-ADB-MANAGER-R001`, `CONN-ADB-MANAGER-R004`).
- The source declaration fans out over the device serial (`adb_manager/connector_sources.py:37`) and the ontology pack rolls every class up to the core namespace (`adb_manager/ontology/adb-manager.ttl:14`) (`CONN-ADB-MANAGER-R003`).
- A logcat filter token that reads as an adb option is refused before the call (`adb_manager/adb_cli.py:100`) (`CONN-ADB-MANAGER-R002`).
- Every host path resolves under the host root before adb runs: `adb_manager/adb_cli.py:62` (`confine_host_path`) through `adb_manager/api_client.py:47` (`CONN-ADB-MANAGER-R005`).

## Assumptions

- A-1: The adb server on the serving host already sees the devices over USB or TLS. Status: decided D-1. Decision: the connector never starts or stops the server; an unknown serial refuses with DEVICE_NOT_FOUND and a not-ready serial with DEVICE_NOT_READY.
- A-2: One tool per recorded operation beats grouping operations into fewer tools. Status: decided D-2. Decision: the parity gate and the risk classification measure the method table, and grouping would hide operations from the catalog.
- A-3: The ontology rollup needs a dual-root `rdfs:subClassOf` (core: and kg:). Status: decided D-3. Decision: follow the scaffold template; the ONTOLOGY_ORPHAN rule requires only the core: path, and the kg: root keeps the shared-namespace engine from refusing the pack.
- A-4: `adb devices` output is tab-separated, so serial validation uses it, while `adb devices -l` details parse by state-token scan. Status: resolved-by-fact `adb_manager/adb_cli.py:131`. Decision: validate on the tab-separated listing and parse the details table by scanning for the state token.
- A-5: A logcat filter token that reads as an adb option (`-f`, `-s`) would reach the host CLI's option parser. Status: resolved-by-fact `adb_manager/adb_cli.py:100`. Decision: refuse `-`-leading tokens with BAD_FILTER_SPEC and pass the rest as plain argv tokens.
- A-6: A caller-chosen host path could read any file the serving user can read (push, install) or overwrite any file it can write (screencap, pull). Status: decided D-6. Decision: every host path resolves under `ADB_MANAGER_HOST_ROOT` (default the working directory) and refuses otherwise (`CONN-ADB-MANAGER-R005`).
- A-7: A free-form device shell can run the same commands the guarded operations run. Status: decided D-7. Decision: `shell` carries the destructive declaration, so the guard cannot be bypassed through it (`CONN-ADB-MANAGER-R004`).
- A-8: Refusals should be one SDK error type. Status: decided D-8. Decision: the pinned SDK (0.15.1) carries no `RefusalError`; `AdbError` keeps a stable code until a scion-sdk release carries it (`SCION-CONNECTOR-CONTROL-R025.9`), then the transport raises the SDK type.

## Gap sweep

- crud: the write surface is install, push, pull, pm disable and enable, uninstall and clear; `CONN-ADB-MANAGER-R004` guards the destructive end of it.
- consumers: the scion-sdk runner reads the four declared sources (`CONN-ADB-MANAGER-R003`); MCP callers consume the served tools (`CONN-ADB-MANAGER-R001`).
- config: three settings: `ADB_MANAGER_ADB` and `ADB_MANAGER_TIMEOUT`, read by the transport (`CONN-ADB-MANAGER-R002`), and `ADB_MANAGER_HOST_ROOT`, read by `get_client` (`CONN-ADB-MANAGER-R005`).
- docs: README.md plus the served prompts and skills describe the surface (`CONN-ADB-MANAGER-R001`).
- observability: the connector adds no logging of its own; the adb stderr rides the refusal codes (`CONN-ADB-MANAGER-R002`).
- security-privacy: no credential and no host secret in the package; the device trust lives in the adb server (`CONN-ADB-MANAGER-R002`); host files are reachable only under the host root (`CONN-ADB-MANAGER-R005`); the free-form shell is guarded (`CONN-ADB-MANAGER-R004`).
- performance: every call is one bounded subprocess; an install carries its own 300 s bound (`CONN-ADB-MANAGER-R002`).
- deploy: the package installs with pip or uv and serves over stdio; the deploy bundle stays out of this repository (`CONN-ADB-MANAGER-R001`).
- non-goals: n/a: the connector never starts or stops the adb server and owns no graph admission; those stay with the scion-sdk, medulla and pipelines.

## Contradictions

- same-repo: none found; the repository holds one spec directory and one package.
- cross-repo-index: none found; the scion-sdk, medulla and pipelines contracts the rows cite are published and unchanged by this repository.
- constitution: none found; `.specify/memory/constitution.md` holds and no article is violated.
- ecosystem-boundaries: none found; the connector wraps the adb CLI as a fixed-argv subprocess and adds no second transport.

## Alternatives

- A third-party adb Python library instead of the CLI wrapper. Rejected: the fleet wraps CLIs as fixed argv, the SDK surface stays one tool per operation, and a library adds a dependency without adding control.
- One grouped tool per category instead of one per operation. Rejected: the parity gate and the risk classification measure the method table, and grouping would hide operations from the catalog.
- Shipping the deploy bundle (images, services, onboarding) in this repository. Rejected: deployment is a later change and this repository stays a pure package.

## Review

- Author: connector author agent
- Reviewer: independent reviewer agent

The review read every source file, ran the test suite including the scion-sdk conformance plugin, ran the SDK surface check and the ontology orphan check, and verified all 21 argv mappings against real adb syntax. It found one must-fix: `screencap` validated its serial but never passed `-s <serial>`, which breaks multi-device fleets — fixed in `adb_manager/api_client.py`, with the parity test row corrected. It also found an option-injection path in the logcat filter (fixed: BAD_FILTER_SPEC), a stub `.gitignore` that let build artifacts reach `git add` (fixed: the fleet template), an untracked `uv.lock` (committed by this change), an over-loose package-filter validator (fixed: known flags only), under-declared refusal sets (fixed: the codes each step really raises) and one bundled data location (fixed: probes and observations split). Two judgment calls were deferred by decision: host-write confinement for `dest` paths, and the connector keeping no store of its own. A later standards review closed the first: host paths now stay under the host root (`CONN-ADB-MANAGER-R005`), and the free-form shell joined the guarded operations (`CONN-ADB-MANAGER-R004`).
