# CONN-ADB-MANAGER — Research

Governing spec: [spec.md](spec.md). Plan: [plan.md](plan.md).

## Grounding

- Entry point: `adb_manager/__init__.py:8` declares the SDK `Connector` over `Api` and `get_client`.
- Caller: each served tool calls `adb_manager/api_client.py:16` (`Api`).
- Guard: `adb_manager/api_client.py:10` refuses an empty id before any request.
- Client: `adb_manager/auth.py:10` builds the SDK-governed HTTP client.
- Data store: none. The connector holds no store; the provider is read through `adb_manager/auth.py:18`.
- Contract: `adb_manager/connector_contracts.py:16` declares the tool-use contracts and the typed refusal `NOT_FOUND`.
- Source declaration: `adb_manager/connector_sources.py:7` holds the declared sources.
- Ontology: `adb_manager/ontology/adb-manager.ttl:13` declares the connector classes.
- Tests: `tests/test_api_client.py:13` binds row `CONN-ADB-MANAGER-R001`.
- Existing rows: `CONN-ADB-MANAGER-R001` in [requirements.md](requirements.md).
- Cross-repo row: `SCION-CONNECTOR-CONTROL-R019.1` (the SDK components the connector builds on).
- Cross-repo row: `SCION-CONNECTOR-CONTROL-R025.9` (the typed `RefusalError`, not yet in a scion-sdk release; the guard raises `ValueError` until it is).

## Assumptions

- A-1: The provider API takes a bearer token over the base URL. Status: decided D-1. Decision: `adb_manager/auth.py:12` uses `Bearer`; swap it for the provider's scheme.
- A-2: The sample operations stand in for the provider's real ones. Status: decided D-2. Decision: replace `Api` and its rows with the real operations before the first release.
- A-3: An empty id is the one input the connector guards. Status: resolved-by-fact `adb_manager/api_client.py:10`. Decision: guard that one input and let the provider refuse the rest.

## Gap sweep

- crud: `CONN-ADB-MANAGER-R001`
- consumers: `CONN-ADB-MANAGER-R001`
- config: n/a: the connector adds one base-URL variable and one token variable owned by the SDK client factory
- docs: n/a: README and packaged skills describe the tools; no row owns prose
- observability: n/a: the SDK serve path owns trace events and metrics for every tool
- security-privacy: `CONN-ADB-MANAGER-R001` (every tool goes through the SDK client and its credential setting)
- performance: n/a: one provider request per call, bounded by the SDK client
- deploy: n/a: the SDK and pipelines own images and rendering
- non-goals: `CONN-ADB-MANAGER-R001`

## Contradictions

- same-repo: none found against the rows of this repository
- cross-repo-index: none found with `pipelines-hook spec-id-index`; re-run it once the index is available
- constitution: none found
- ecosystem-boundaries: none found; the connector owns calls and mappings only
- C-1: The contract names the refusal `NOT_FOUND` but the client raises `ValueError`, and the SDK serves it as -32602 Invalid params. Resolution: decided D-3.

## Decisions

- D-1: Bearer authentication is the starting point; the provider's scheme replaces it in `auth.py`.
- D-2: The generated operations are samples; the connector author replaces them and extends the rows in the same change.
- D-3: The contract code documents the refusal and the message starts with it. The SDK `RefusalError` (`SCION-CONNECTOR-CONTROL-R025.9`) replaces the `ValueError` once a scion-sdk release carries it.

## Alternatives

- One generic tool with an action argument. Rejected: each operation is its own tool so risk classes and approvals attach to one operation.
- A hand-written HTTP client. Rejected: the SDK client factory owns authentication, TLS, retries and rotation.
- A bespoke error type per connector. Rejected: refusals are one SDK type, and a second type would diverge from the fleet.

## Review

- Author: the scaffold, from the sample operations; the authoring agent replaces this line with its own name
- Reviewer: pending. A different agent must run `spec-red-team`, replace this line with its own name and close every finding it records; the scaffold never claims a review happened
