# CONN-ADB-MANAGER — Plan

## Architecture

`adb_manager/api_client.py` holds one method per operation. `adb_manager/auth.py` builds the client. The SDK `Connector` and `run` entry serve one tool per method.

## Interfaces

Entry point `scion_sdk.connector`: `adb-manager = "adb_manager:connector"`.

## Operations source

The operations come from `adb-surface.json`, extracted with the connector-builder `api_surface.py`: one `Api` method and one served tool per operation. The generated methods are reviewed source, not a build artifact.
