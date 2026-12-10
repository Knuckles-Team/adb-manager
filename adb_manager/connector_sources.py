"""Declared data sources: typed data the SDK reads with `load_declaration`.

Every source reads one of the connector's read tools; the per-device
sources fan out over the serial of each device the adb server sees.
"""

from scion_sdk.ingest.live_declaration import source_meta

SCHEMA_VERSION = 1

SOURCES = (
    source_meta(
        tool="adb_manager_list_devices",
        source_id="adb-manager-devices",
        record_type="AndroidDevice",
        id_field="serial",
        ontology_class="AndroidDevice",
        fields={
            "serial": "serial",
            "model": "model",
            "product": "product",
            "transport_id": "transport_id",
        },
        description="The devices the adb server sees, with their state and details.",
        records_path="devices",
        title_field="model",
        server="adb-manager",
    ),
    source_meta(
        tool="adb_manager_list_packages",
        source_id="adb-manager-packages",
        record_type="AppPackage",
        id_field="package",
        ontology_class="AppPackage",
        fields={"package": "package", "serial": "serial"},
        description="The packages installed on each connected device.",
        for_each={
            "source": "adb-manager-devices",
            "argument": "serial",
            "field": "serial",
        },
        records_path="packages",
        title_field="package",
        server="adb-manager",
        edges=[
            {
                "relationship": "installedOn",
                "target_field": "serial",
                "target_type": "AndroidDevice",
                "target_id_template": "{id}",
                "target_stream": "adb-manager-devices",
            },
        ],
    ),
    source_meta(
        tool="adb_manager_get_props",
        source_id="adb-manager-props",
        record_type="DeviceProbe",
        id_field="serial",
        ontology_class="DeviceProbe",
        fields={"serial": "serial"},
        description="The property table of each connected device, one probe per device.",
        for_each={
            "source": "adb-manager-devices",
            "argument": "serial",
            "field": "serial",
        },
        records_path="probes",
        title_field="serial",
        server="adb-manager",
    ),
    source_meta(
        tool="adb_manager_battery_state",
        source_id="adb-manager-battery",
        record_type="DeviceObservation",
        id_field="serial",
        ontology_class="DeviceObservation",
        fields={
            "serial": "serial",
            "level": "level",
            "health": "health",
            "temperature_c": "temperature_c",
            "powered": "powered",
        },
        description="The battery state of each connected device, one observation per device.",
        for_each={
            "source": "adb-manager-devices",
            "argument": "serial",
            "field": "serial",
        },
        records_path="observations",
        title_field="serial",
        server="adb-manager",
    ),
)
