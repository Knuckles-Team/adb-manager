"""Tests of the declared data sources."""

import pytest
from scion_sdk.ingest.source_metadata import META_KEY

from portside.connector_sources import SOURCES


def _entries() -> list[dict]:
    entries: list[dict] = []
    for declared in SOURCES:
        entries.extend(declared[META_KEY])
    return entries


@pytest.mark.spec("CONN-PORTSIDE-R003")
def test_sources_declare_their_records():
    ids = {entry["source_id"] for entry in _entries()}
    assert ids == {
        "portside-devices",
        "portside-packages",
        "portside-props",
        "portside-battery",
    }
    for entry in _entries():
        assert entry["mapping"]["ontology_class"] == entry["record_type"]


@pytest.mark.spec("CONN-PORTSIDE-R003")
def test_every_fan_out_follows_the_devices_source():
    for entry in _entries():
        for_each = entry.get("for_each")
        if for_each is not None:
            assert for_each["source"] == "portside-devices"
            assert for_each["argument"] == "serial"
            assert for_each["field"] == "serial"


def test_packages_link_to_their_device():
    packages = next(
        entry for entry in _entries() if entry["source_id"] == "portside-packages"
    )
    edge = packages["edges"][0]
    assert edge["relationship"] == "installedOn"
    assert edge["target_field"] == "serial"
    assert edge["target_type"] == "AndroidDevice"
    assert edge["target_stream"] == "portside-devices"
