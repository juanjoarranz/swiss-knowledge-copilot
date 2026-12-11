import os
import re
from collections.abc import Generator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import UUID

from azure.data.tables import TableClient
from azure.identity import ManagedIdentityCredential

from backend.app.admission_budget import build_admit_request
from backend.app.admission_store import TableAdmissionStore

# Azure Storage account names: 3-24 lowercase letters and digits.
_STORAGE_ACCOUNT_RE = re.compile(r"[a-z0-9]{3,24}")

# Azure Table names: 3-63 alphanumeric characters starting with a letter.
_ADMISSION_TABLE_RE = re.compile(r"[A-Za-z][A-Za-z0-9]{2,62}")


@dataclass(frozen=True)
class _AzureAdmissionConfig:
    endpoint: str
    table_name: str
    managed_identity_client_id: str
    monthly_limit_micros: int


def _read_required_env(name: str) -> str:
    """Read and strip a required environment variable without echoing its value on error."""
    value = os.getenv(name, "").strip()

    if not value:
        raise ValueError(f"{name} must be set and non-empty")

    return value


def _load_azure_admission_config() -> _AzureAdmissionConfig:
    """Read and validate Azure admission environment variables before creating clients."""
    storage_account = _read_required_env("DEMO_STORAGE_ACCOUNT")
    if _STORAGE_ACCOUNT_RE.fullmatch(storage_account) is None:
        raise ValueError("DEMO_STORAGE_ACCOUNT has an invalid storage account name")

    table_name = _read_required_env("DEMO_ADMISSION_TABLE")
    if _ADMISSION_TABLE_RE.fullmatch(table_name) is None:
        raise ValueError("DEMO_ADMISSION_TABLE has an invalid table name")

    raw_client_id = _read_required_env("DEMO_MANAGED_IDENTITY_CLIENT_ID")
    try:
        # Normalize to canonical hyphenated UUID string for the Azure credential.
        managed_identity_client_id = str(UUID(raw_client_id))
    except ValueError:
        # Suppress the original exception so raw env values are never leaked.
        raise ValueError(
            "DEMO_MANAGED_IDENTITY_CLIENT_ID must be a valid UUID"
        ) from None

    raw_monthly_micros = _read_required_env("DEMO_MONTHLY_PROVIDER_MICROS")
    try:
        monthly_limit_micros = int(raw_monthly_micros)
    except ValueError:
        # Suppress int()'s ValueError, which includes the offending literal.
        raise ValueError(
            "DEMO_MONTHLY_PROVIDER_MICROS must be a non-negative integer"
        ) from None

    # Zero is a valid budget: the app stays ready and answers with 429 on quota checks.
    if monthly_limit_micros < 0:
        raise ValueError("DEMO_MONTHLY_PROVIDER_MICROS must be a non-negative integer")

    endpoint = f"https://{storage_account}.table.core.windows.net"

    return _AzureAdmissionConfig(
        endpoint=endpoint,
        table_name=table_name,
        managed_identity_client_id=managed_identity_client_id,
        monthly_limit_micros=monthly_limit_micros,
    )


@contextmanager
def open_azure_admission(
    *, max_input_tokens: int, max_output_tokens: int
) -> Generator[None]:
    """Open the Azure-backed admission store and build the admission request.

    Loads and validates the Azure admission configuration from the environment,
    authenticates with a managed identity, and creates a Table-backed admission
    store for the ``demo`` partition key. Readiness of the store is verified
    before yielding, so callers only receive a usable admission handle.

    Args:
        max_input_tokens: Maximum number of input tokens allowed per request.
        max_output_tokens: Maximum number of output tokens allowed per request.

    Yields:
        A tuple of ``(admit, reconcile)`` where ``admit`` is the callable
        returned by :func:`build_admit_request` and ``reconcile`` is
        ``store.reconcile``, used to settle usage after a request completes.

    Raises:
        ValueError: If a required environment variable is missing or invalid.
        AzureError: If the managed identity cannot be obtained, the table client
            cannot be created, or the readiness check fails.
    """
    # Validate all required configuration up front before constructing Azure clients.
    azure_config = _load_azure_admission_config()

    with (
        ManagedIdentityCredential(
            client_id=azure_config.managed_identity_client_id
        ) as credential,
        TableClient(
            endpoint=azure_config.endpoint,
            table_name=azure_config.table_name,
            credential=credential,
            retry_total=0,
            connection_timeout=3.0,
            read_timeout=5.0,
        ) as table,
    ):
        store = TableAdmissionStore(
            table,
            partition_key="demo",
            clock=lambda: datetime.now(UTC),
        )
        store.check_readiness()
        admit = build_admit_request(
            store,
            monthly_limit_micros=azure_config.monthly_limit_micros,
            max_input_tokens=max_input_tokens,
            max_output_tokens=max_output_tokens,
        )
        yield admit, store.reconcile
