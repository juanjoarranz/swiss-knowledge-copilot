import pytest

from knowledge_copilot.utils.validations import (
    validate_nonempty_string,
    validate_number_notboolean,
)


@pytest.mark.parametrize("value", [0, 1, -1, 10**1000, 0.0, 1.5, -1.5])
def test_finite_numbers_are_accepted(value):
    assert validate_number_notboolean(value) is None


@pytest.mark.parametrize(
    "value",
    [True, False, None, "1", 1 + 0j, [], float("nan"), float("inf"), -float("inf")],
)
def test_invalid_numbers_are_rejected(value):
    with pytest.raises(ValueError):
        validate_number_notboolean(value)


@pytest.mark.parametrize("value", ["hello", " hello ", "0", "\ttext\n"])
def test_nonempty_strings_are_accepted(value):
    assert validate_nonempty_string(value) is None


@pytest.mark.parametrize("value", ["", " ", "   ", "\t\n\r", None, 1, True, []])
def test_invalid_strings_are_rejected(value):
    with pytest.raises(ValueError):
        validate_nonempty_string(value)
