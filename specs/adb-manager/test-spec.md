# CONN-ADB-MANAGER — Test specification

| Test ID | Requirement | Proving test |
|---|---|---|
| T-001 | `CONN-ADB-MANAGER-R001` | `tests/test_api_client.py::test_each_operation_calls_its_endpoint` |

SDK-generated behavior tests (fleet name, content, ontology, source, startup,
version) run from the SDK pytest plugin in any environment that installs it;
this repository copies none of them.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-ADB-MANAGER-R001` | n/a: the operations take no id guard | n/a: the SDK client owns the HTTP dependency | n/a: the tool holds no state | n/a: one request returns one reply | n/a: the SDK client owns retries and each tool call is independent | n/a: the SDK client owns the timeout and the retries | n/a: the SDK client sends the declared credential and the provider enforces access | n/a: the tool holds no stored data |
