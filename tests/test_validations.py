import pytest

from knowledge_copilot.utils.validations import (
    validate_int_notboolean,
    validate_int_notboolean_notnegative,
    validate_nonempty_string,
    validate_number_notboolean,
)


@pytest.mark.parametrize("value", [0, 1, -1, 10**1000])
def test_integers_are_accepted(value):
    assert validate_int_notboolean(value) is None
    assert validate_int_notboolean(value, error_message="Invalid") is None


@pytest.mark.parametrize("value", [True, False, None, "1", 1.0, []])
def test_invalid_integers_are_rejected(value):
    with pytest.raises(ValueError) as exc_info:
        validate_int_notboolean(value)
    assert str(exc_info.value) == "Value must be an integer, not a boolean"


@pytest.mark.parametrize(
    ("validator", "value", "default_message"),
    [
        (validate_int_notboolean, True, "Value must be an integer, not a boolean"),
        (
            validate_number_notboolean,
            True,
            "Value must be an int or float, not a boolean",
        ),
        (validate_number_notboolean, float("nan"), "Value must be finite"),
        (validate_number_notboolean, float("inf"), "Value must be finite"),
        (validate_number_notboolean, -float("inf"), "Value must be finite"),
        (
            validate_nonempty_string,
            " ",
            "Value must be a non-empty string, not whitespace-only",
        ),
    ],
)
@pytest.mark.parametrize("error_message", [None, "Custom validation error", ""])
def test_validators_use_error_message(validator, value, default_message, error_message):
    with pytest.raises(ValueError) as exc_info:
        if error_message is None:
            validator(value)
        else:
            validator(value, error_message=error_message)
    assert str(exc_info.value) == (
        default_message if error_message is None else error_message
    )


@pytest.mark.parametrize("value", [0, 1, 10**1000])
def test_nonnegative_integers_are_accepted(value):
    assert validate_int_notboolean_notnegative(value) is None
    assert validate_int_notboolean_notnegative(value, error_message="Invalid") is None


@pytest.mark.parametrize("value", [True, False, -1, 1.0, "1", None])
@pytest.mark.parametrize(
    "error_message",
    [None, "Count must be a nonnegative integer", ""],
)
def test_invalid_nonnegative_integers_use_error_message(value, error_message):
    with pytest.raises(ValueError) as exc_info:
        if error_message is None:
            validate_int_notboolean_notnegative(value)
        else:
            validate_int_notboolean_notnegative(value, error_message=error_message)
    expected = (
        "Value must be a not negative integer, not a boolean"
        if error_message is None
        else error_message
    )
    assert str(exc_info.value) == expected


@pytest.mark.parametrize("value", [0, 1, -1, 10**1000, 0.0, 1.5, -1.5])
def test_finite_numbers_are_accepted(value):
    assert validate_number_notboolean(value) is None
    assert validate_number_notboolean(value, error_message="Invalid") is None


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
    assert validate_nonempty_string(value, error_message="Invalid") is None


@pytest.mark.parametrize("value", ["", " ", "   ", "\t\n\r", None, 1, True, []])
def test_invalid_strings_are_rejected(value):
    with pytest.raises(ValueError):
        validate_nonempty_string(value)
