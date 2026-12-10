"""The one place the Adb Manager client is declared, from SDK components."""

from scion_sdk.auth.declare import Bearer, client_factory

from .api_client import Api

# Auth scheme, TLS profile, delegation, retries and credential rotation are SDK
# components. Swap `Bearer` for `ApiKey`, `Basic`, `ClientCredentials`,
# `RefreshToken`, `SessionLogin` or `NoAuth` to match the Adb Manager API.
_http = client_factory(
    url_env="ADB_MANAGER_BASE_URL",
    auth=Bearer(env="ADB_MANAGER_TOKEN"),
    tls="adb-manager",
    delegation=True,
)


def get_client() -> Api:
    """Return the Adb Manager client over the SDK-governed HTTP client."""
    return Api(_http())
