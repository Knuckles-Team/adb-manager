# CONN-ADB-MANAGER — Requirements

Governing spec: [spec.md](spec.md).

| ID | Requirement | Acceptance |
|---|---|---|
| `CONN-ADB-MANAGER-R001` | **One tool per operation.** The connector must register each Adb Manager API operation as its own tool: one public method of `Api`, one served tool named `<prefix>_<method>`. Caller chain: the SDK `Connector` in `adb_manager/__init__.py` serves each public method of `adb_manager/api_client.py` as a tool. Shape: one `Api` method per operation in `adb_manager/api_client.py`; the SDK `client_factory` in `adb_manager/auth.py` owns transport, authentication and TLS. Trigger: When a caller invokes a served Adb Manager tool. Outcome: The tool sends its one HTTP request through the SDK client and returns the decoded body. Refuses: none. Depends: none. | `tests/test_api_client.py::test_each_operation_calls_its_endpoint` passes. |
