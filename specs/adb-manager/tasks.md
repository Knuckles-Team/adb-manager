# CONN-ADB-MANAGER — Tasks

- [ ] T001 [US1] CONN-ADB-MANAGER-R001 One tool per operation: the Api class holds one public method per recorded operation and the parity tests hold the count.
- [ ] T002 [US1] CONN-ADB-MANAGER-R002 The adb CLI is the only transport: adb_cli.py wraps fixed argv with detached stdin, a bound, serial validation and device-shell quoting.
- [ ] T003 [US2] CONN-ADB-MANAGER-R003 Declared sources roll up to the core ontology: the four sources, the fan-out over the device serial and the ontology pack tests.
- [x] T004 [US2] CONN-ADB-MANAGER-R004 Destructive operations confirm through the SDK guard: every write-verb operation carries the decorator (amended 2026-12-28: the effect follows the verb) and the test holds the declaration set.
- [ ] T005 [US2] CONN-ADB-MANAGER-R005 Host paths stay under the host root: confine_host_path resolves every host path before adb runs and the tests hold the refusals.
- [x] T006 [US1] CONN-ADB-MANAGER-R006 Serve the scion-sdk 0.16 line: move the pin, relock, and bind the test.
- [ ] T007 [US1] CONN-ADB-MANAGER-R007 Add the device identity receipt: freeze the model, serve the read through the existing inventory call, and bind the tests.
- [ ] T008 [US1] CONN-ADB-MANAGER-R008 Serve the surface through the package aggregator: keep the declaration module as the re-export, keep the served surface byte-identical and bind the differential test.
- [x] T009 [US1] CONN-ADB-MANAGER-R009 Wireless pairing and connection management: pair, connect, disconnect and mdns services through fixed argv with endpoint and pairing-code validators, and bind the tests.
- [x] T010 [US1] CONN-ADB-MANAGER-R010 Fastboot and recovery sideloading: list, flash, erase, boot and reboot the fastboot device and sideload the recovery zip through fixed argv with fastboot serial validation and host-root image confinement, and bind the tests.
- [ ] T011 [US1] CONN-ADB-MANAGER-R011 Binary-safe capture: rebuild screencap to write the framebuffer to a device temp file and pull it under the host root with PNG magic and IEND validation, drop the exec-out binary primitive, and bind the tests.
