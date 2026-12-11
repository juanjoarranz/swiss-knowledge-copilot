"""Validate Azure admission environment configuration before client construction."""

import pytest

from backend.app.azure_admission import (
    _load_azure_admission_config,
    open_azure_admission,
)

VALID_ENV = {
    "DEMO_STORAGE_ACCOUNT": "swissdemo123",
    "DEMO_ADMISSION_TABLE": "DemoAdmission1",
    "DEMO_MANAGED_IDENTITY_CLIENT_ID": "12345678-1234-5678-1234-567812345678",
    "DEMO_MONTHLY_PROVIDER_MICROS": "1000000",
}


def _set_valid_env(monkeypatch, **overrides):
    for name, value in {**VALID_ENV, **overrides}.items():
        if value is None:
            monkeypatch.delenv(name, raising=False)
        else:
            monkeypatch.setenv(name, value)


def test_valid_config_is_stripped_and_normalized(monkeypatch):
    _set_valid_env(
        monkeypatch,
        DEMO_STORAGE_ACCOUNT="  swissdemo123  ",
        DEMO_ADMISSION_TABLE="  DemoAdmission1  ",
        DEMO_MANAGED_IDENTITY_CLIENT_ID="  12345678123456781234567812345678  ",
        DEMO_MONTHLY_PROVIDER_MICROS="  0  ",
    )

    config = _load_azure_admission_config()

    assert config.endpoint == "https://swissdemo123.table.core.windows.net"
    assert config.table_name == "DemoAdmission1"
    assert config.managed_identity_client_id == "12345678-1234-5678-1234-567812345678"
    assert config.monthly_limit_micros == 0


@pytest.mark.parametrize(
    "var_name",
    [
        "DEMO_STORAGE_ACCOUNT",
        "DEMO_ADMISSION_TABLE",
        "DEMO_MANAGED_IDENTITY_CLIENT_ID",
        "DEMO_MONTHLY_PROVIDER_MICROS",
    ],
)
@pytest.mark.parametrize("raw_value", [None, "", "   "])
def test_missing_or_blank_env_raises_value_error_with_var_name(
    monkeypatch, var_name, raw_value
):
    _set_valid_env(monkeypatch, **{var_name: raw_value})

    with (
        pytest.raises(ValueError) as exc_info,
        open_azure_admission(max_input_tokens=16_000, max_output_tokens=4_096),
    ):
        pass

    assert var_name in str(exc_info.value)


@pytest.mark.parametrize(
    ("var_name", "invalid_value"),
    [
        ("DEMO_STORAGE_ACCOUNT", "ab"),
        ("DEMO_STORAGE_ACCOUNT", "a" * 25),
        ("DEMO_STORAGE_ACCOUNT", "SwissDemo"),
        ("DEMO_STORAGE_ACCOUNT", "swiss-demo"),
        ("DEMO_ADMISSION_TABLE", "xy"),
        ("DEMO_ADMISSION_TABLE", "1table"),
        ("DEMO_ADMISSION_TABLE", "table_name"),
        ("DEMO_ADMISSION_TABLE", "a" * 64),
        ("DEMO_MANAGED_IDENTITY_CLIENT_ID", "not-a-uuid-secret"),
        ("DEMO_MONTHLY_PROVIDER_MICROS", "-1"),
        ("DEMO_MONTHLY_PROVIDER_MICROS", "12.5"),
        ("DEMO_MONTHLY_PROVIDER_MICROS", "secret-budget-text"),
    ],
)
def test_invalid_env_raises_value_error_naming_var_without_leaking_value(
    monkeypatch, var_name, invalid_value
):
    _set_valid_env(monkeypatch, **{var_name: invalid_value})

    with (
        pytest.raises(ValueError) as exc_info,
        open_azure_admission(max_input_tokens=16_000, max_output_tokens=4_096),
    ):
        pass

    message = str(exc_info.value)
    assert var_name in message
    assert invalid_value not in message
    assert exc_info.value.__cause__ is None
