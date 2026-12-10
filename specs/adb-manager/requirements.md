# CONN-ADB-MANAGER — Requirements

| ID | Requirement | Acceptance |
|---|---|---|
| `CONN-ADB-MANAGER-R001` | **One tool per operation.** The connector must register each Adb Manager API operation as its own tool. | `tests/test_api_client.py::test_each_operation_calls_its_endpoint` |
