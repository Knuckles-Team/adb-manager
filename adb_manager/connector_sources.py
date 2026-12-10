"""Declared data sources: typed data the SDK reads with `load_declaration`."""

from scion_sdk.ingest.live_declaration import source_meta

SCHEMA_VERSION = 1

SOURCES = (
    source_meta(
        tool="adb_manager_get_package_info",
        source_id="adb_manager_packages",
        record_type="AdbManagerItem",
        id_field="id",
        ontology_class="AdbManagerItem",
        fields={"id": "id"},
    ),
)
