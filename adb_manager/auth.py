"""The one place the Adb Manager client is declared.

There is no HTTP: the client wraps the adb CLI on the machine that serves
the connector, so the factory holds no credential, no base URL and no TLS
profile. The SDK owns tool serving, risk classification and the
destructive guard around the client.
"""

import os

from .adb_cli import AdbCli, host_root_from
from .api_client import Api


def get_client() -> Api:
    """Return the Adb Manager client over the adb CLI and the host root the environment names."""
    return Api(AdbCli.from_env(os.environ), host_root=host_root_from(os.environ))
