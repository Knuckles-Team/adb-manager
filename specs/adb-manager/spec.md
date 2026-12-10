# CONN-ADB-MANAGER — Adb Manager connector

Owner: adb-manager.

## Outcome

The Adb Manager connector serves one MCP tool per Adb Manager API operation.

## Scope

In scope: the operations, source mappings, prompts, skills and ontology of Adb Manager.
Out of scope: server start, tests of SDK behavior, version files, container files and gates (the SDK and pipelines own them).

## Why a new spec

No spec in this repository owns the Adb Manager operations.

## User Scenarios & Testing

### User Story 1 - Call a tool (Priority: P1)

An operator calls a served Adb Manager tool.

**Acceptance Scenarios**:

1. **Given** a valid call, **When** the tool runs, **Then** the tool sends its one http request through the sdk client and returns the decoded body.

### User Story 2 - An empty id refuses with a typed code (Priority: P1)

A caller makes the call the row refuses: when a caller invokes a tool with an empty id.

**Acceptance Scenarios**:

1. **Given** that call, **When** the tool runs, **Then** The call refuses with `NOT_FOUND` before any request is sent.

### Edge Cases

- An empty id refuses before any request is sent.
- A provider error reaches the caller as the SDK error, never as a swallowed result.

## Assumptions

- The Adb Manager provider API stays reachable at the configured base URL.
- The SDK keeps owning transport, authentication, TLS and retries.
- The sample operations are replaced by the provider's real operations before the first release.
