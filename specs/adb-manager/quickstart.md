# CONN-ADB-MANAGER quickstart

Run the served proof from a fresh checkout after `uv sync --all-extras`:

- `uv run pytest tests/test_api_client.py::test_each_operation_calls_its_endpoint -q`
- `uv run pytest -q`

The served scenario calls one tool of Adb Manager through the SDK `Connector` with a mocked client.
