# CONN-ADB-MANAGER — Implementation plan

Governing spec: [spec.md](spec.md). Rows: [requirements.md](requirements.md).
Component: Connector
Code: ../../adb_manager/api_client.py ../../adb_manager/connector_sources.py ../../tests/

## Summary

The connector serves one tool per Adb Manager API operation and declares its sources, contracts, prompts, skills and ontology as data. A fleet agent reaches it through arbora. The runtime owner is `scion-sdk`, whose `Connector` and `client_factory` this package reuses.

## Technical Context

- **Language/Version**: Python 3.12–3.14
- **Primary Dependencies**: `scion-sdk`
- **Storage**: N/A; the connector stores nothing
- **Testing**: pytest over a mocked client; the SDK plugin covers SDK behavior
- **Target Platform**: Linux containers built by the pipelines images
- **Project Type**: connector (MCP server)
- **Performance Goals**: N/A; one provider request per call
- **Constraints**: one tool per operation; no secret in source, logs or skills
- **Scale/Scope**: the operations of one external system

## Constitution Check

- One external system: pass. The connector wraps one provider and nothing else.
- One tool per API operation: pass. Each operation is one public `Api` method.
- The SDK is the only dependency: pass. `pyproject.toml` lists `scion-sdk` and the test extra.

## Project Structure

```text
adb_manager/__init__.py                     new       Connector declaration
adb_manager/api_client.py                   new       one method per operation and the id guard
adb_manager/auth.py                         new       client from SDK components
adb_manager/connector_contracts.py          new       tool use, links, locations, roles
adb_manager/connector_sources.py            new       declared sources
adb_manager/ontology/                       new       connector ontology
tests/test_api_client.py                    new       bound tests
```

## Phase 0: Research

No unknowns. [research.md](research.md) grounds each caller, contract and cross-repo row.

## Phase 1: Design

- **Owner:** adb-manager owns every row; `scion-sdk` owns the runtime.
- **Cohesion:** one method per operation; sources and contracts are data.
- **Dependency direction:** the package depends on `scion-sdk` only.
- **Interface depth:** None. The tools reuse the SDK `Connector` registration; no extra abstraction layer exists.
- **Special cases:** an empty id refuses before any request.
- **State:** none.
- **Environment:** Python 3.12–3.14; the tests mock the HTTP client and open no socket.

## Phase 2: Task approach

`tasks.md` holds one task line per requirement row, producer first.

## Complexity Tracking

None. No row adds a suppression, an exception or a second client.

## Build contract

The repository pre-commit hooks apply (`uvx pre-commit run --all-files`). The offline suite opens no socket, and each row has a bound test that runs.

## Production caller chain

1. A fleet agent reaches the server through arbora over MCP.
2. The `Connector` in `adb_manager/__init__.py` serves each public `Api` method as a tool.
3. The SDK source lifecycle reads the declared sources and calls the read tool for each sweep.

## Cross-repo seams

- none: the SDK components own the wire shape and the connector shares no contract with another repository.
