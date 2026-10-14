import math


def validate_int_notboolean(value) -> None:
    """Validate that value is an integer and not a boolean.

    Args:
        value: The value to validate.

    Raises:
        ValueError: If value is a boolean or is not an integer.
    """
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("Value must be an integer, not a boolean")  # noqa: TRY004


def validate_number_notboolean(value) -> None:
    """Validate that value is a finite int or float, excluding booleans.

    Args:
        value: The value to validate.

    Raises:
        ValueError: If value is a boolean, not an int or float, or non-finite.
    """
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("Value must be an int or float, not a boolean")  # noqa: TRY004
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("Value must be finite")


def validate_nonempty_string(value) -> None:
    """Validate that value is a string containing non-whitespace characters.

    Args:
        value: The value to validate.

    Raises:
        ValueError: If value is not a string, is empty, or is whitespace-only.
    """
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Value must be a non-empty string, not whitespace-only")
