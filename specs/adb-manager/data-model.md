# CONN-ADB-MANAGER — Data model

The ontology pack (`adb_manager/ontology/adb-manager.ttl`) declares four classes and one object property. Every class extends a core class of the parent ontology through `rdfs:subClassOf`; the pack imports nothing (`owl:imports` never appears), so every declared class reaches the core namespace.

- `AndroidDevice` (under `core:Machine`, `kg:Machine`): a device the adb server reaches, keyed by its serial.
- `AppPackage` (under `core:Resource`, `kg:Resource`): one package installed on a device; `:installedOn` points from the package to its `AndroidDevice`.
- `DeviceProbe` (under `core:ProbeSnapshot`, `kg:ProbeSnapshot`): the property table of one device at one read.
- `DeviceObservation` (under `core:MachineObservation`, `kg:MachineObservation`): the battery state of one device at one read.

The four declared sources (`adb_manager/connector_sources.py`) name the record shapes: devices (`serial`, `model`, `product`, `transport_id`), packages (`serial`, `package`), probes (`serial`, `props`) and observations (`serial`, `level`, `health`, `temperature_c`, `powered`). The packages, props and battery sources fan out over the devices source serial (`for_each` on `serial`); the packages source links every record to its device through the `:installedOn` edge (`target_stream` on the devices source).
