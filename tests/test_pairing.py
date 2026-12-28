"""Tests of the wireless pairing and connection tools (CONN-ADB-MANAGER-R009).

Registration precedes any visible device, so these operations carry no serial
check and no host path; the endpoint and the pairing code are validated
before adb runs, and the mDNS listing is parsed from the tab-separated
discovery output.
"""

import inspect
from unittest.mock import MagicMock

import pytest

from adb_manager.adb_cli import (
    AdbError,
    validate_endpoint,
    validate_pairing_code,
)
from adb_manager.api_client import Api

ADDR = "192.0.2.10:41123"
PAIR_ADDR = "192.0.2.10:37003"
CODE = "12345678"

#: The real shape of ``adb mdns services``: a header line, tab-separated
#: records and a trailing blank line.
LISTING = (
    "List of discovered mdns services\n"
    "adb-RFGL635FZ6E-p6ukBD\t_adb-tls-connect._tcp\t192.0.2.10:41123\n"
    "adb-R5CTC1NFX6D-h1sb7j\t_adb-tls-connect._tcp\t192.0.2.11:45455\n"
    "\n"
)

REGISTRATION = (
    ("pair_device", {"addr": PAIR_ADDR, "code": CODE}, ("pair", PAIR_ADDR, CODE)),
    ("connect_device", {"addr": ADDR}, ("connect", ADDR)),
    ("disconnect_device", {"addr": ADDR}, ("disconnect", ADDR)),
)

BAD_ENDPOINTS = (
    "",
    "-192.0.2.10:41123",
    "192.0.2.10",
    "192.0.2.10:",
    ":41123",
    "192.0.2.10:0",
    "192.0.2.10:65536",
    "192.0.2.10:4112x",
    "999.999.999.999:41123",
    "[broken]:41123",
    "fe80::1:41123",
    "not an endpoint:41123",
)

BAD_PAIRING_CODES = (
    "",
    "12345",
    "123456789",
    "123456a",
    "abcdef",
    " 123456",
    "123456\n",
)


def _fake_adb() -> MagicMock:
    adb = MagicMock()
    adb.run.return_value = ""
    adb.devices.return_value = []
    return adb


@pytest.mark.spec("CONN-ADB-MANAGER-R009")
@pytest.mark.parametrize(("name", "arguments", "argv"), REGISTRATION)
def test_pair_connect_and_disconnect_run_one_fixed_argv(name, arguments, argv):
    adb = _fake_adb()
    result = getattr(Api(adb), name)(**arguments)
    adb.run.assert_called_once_with(*argv)
    assert not adb.run.call_args.kwargs
    assert result == {"output": ""}


@pytest.mark.spec("CONN-ADB-MANAGER-R009")
@pytest.mark.parametrize(("name", "arguments", "argv"), REGISTRATION)
def test_registration_needs_no_serial_and_no_host_path(name, arguments, argv):
    # The adb server sees zero devices: registration still runs, and it never
    # asks for a serial, because registration precedes any visible device.
    adb = _fake_adb()
    getattr(Api(adb), name)(**arguments)
    adb.require_serial.assert_not_called()
    # The operation names no host path either: its parameters are exactly the
    # endpoint arguments the caller supplies.
    parameters = set(inspect.signature(getattr(Api, name)).parameters) - {"self"}
    assert parameters == set(arguments)


@pytest.mark.spec("CONN-ADB-MANAGER-R009")
def test_mdns_services_parses_the_discovery_listing():
    adb = _fake_adb()
    adb.run.return_value = LISTING
    result = Api(adb).mdns_services()
    adb.run.assert_called_once_with("mdns", "services")
    assert result == {
        "services": [
            {
                "service": "adb-RFGL635FZ6E-p6ukBD",
                "transport": "_adb-tls-connect._tcp",
                "address": "192.0.2.10:41123",
            },
            {
                "service": "adb-R5CTC1NFX6D-h1sb7j",
                "transport": "_adb-tls-connect._tcp",
                "address": "192.0.2.11:45455",
            },
        ]
    }


@pytest.mark.spec("CONN-ADB-MANAGER-R009")
@pytest.mark.parametrize("listing", ("", "List of discovered mdns services\n", "\n"))
def test_mdns_services_answers_an_empty_listing(listing):
    adb = _fake_adb()
    adb.run.return_value = listing
    assert Api(adb).mdns_services() == {"services": []}


@pytest.mark.spec("CONN-ADB-MANAGER-R009")
@pytest.mark.parametrize("addr", BAD_ENDPOINTS)
def test_a_bad_endpoint_is_refused_before_adb_runs(addr):
    adb = _fake_adb()
    with pytest.raises(AdbError) as excinfo:
        Api(adb).connect_device(addr)
    assert excinfo.value.code == "BAD_ENDPOINT"
    adb.run.assert_not_called()


@pytest.mark.spec("CONN-ADB-MANAGER-R009")
@pytest.mark.parametrize("code", BAD_PAIRING_CODES)
def test_a_bad_pairing_code_is_refused_before_adb_runs(code):
    adb = _fake_adb()
    with pytest.raises(AdbError) as excinfo:
        Api(adb).pair_device(addr=PAIR_ADDR, code=code)
    assert excinfo.value.code == "BAD_PAIRING_CODE"
    adb.run.assert_not_called()


@pytest.mark.spec("CONN-ADB-MANAGER-R009")
@pytest.mark.parametrize(
    "addr",
    (
        "192.0.2.10:41123",
        "localhost:5555",
        "my-phone.local:5555",
        "pixel-9.example.org:5555",
        "[fe80::1]:5555",
    ),
)
def test_the_endpoint_validator_passes_the_shapes_adb_serves(addr):
    assert validate_endpoint(addr) == addr


@pytest.mark.spec("CONN-ADB-MANAGER-R009")
def test_the_pairing_code_passes_when_it_is_six_to_eight_digits():
    assert validate_pairing_code("123456") == "123456"
    assert validate_pairing_code("12345678") == "12345678"
