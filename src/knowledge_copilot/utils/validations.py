import math


def validate_int_notboolean(
    value,
    error_message: str = "Value must be an integer, not a boolean",
) -> None:
    """Validate that value is an integer and not a boolean.

    Args:
        value: The value to validate.
        error_message: The error message to use when validation fails.

    Raises:
        ValueError: If value is a boolean or is not an integer.
    """
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(error_message)  # noqa: TRY004


def validate_int_notboolean_notnegative(
    value,
    error_message: str = "Value must be a not negative integer, not a boolean",
) -> None:
    """Validate that value is an integer, not a boolean and not negative

    Args:
        value: The value to validate.
        error_message: The error message to use when validation fails.

    Raises:
        ValueError: If value is a boolean or is not an integer or is negative.
    """
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(error_message)


def validate_int_notboolean_positive(
    value,
    error_message: str = "Value must be a positive integer, not a boolean",
) -> None:
    """Validate that value is a positive integer, not a boolean

    Args:
        value: The value to validate.
        error_message: The error message to use when validation fails.

    Raises:
        ValueError: If value is a boolean or is not a positive integer.
    """
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ValueError(error_message)


def validate_number_notboolean(value, error_message: str | None = None) -> None:
    """Validate that value is a finite int or float, excluding booleans.

    Args:
        value: The value to validate.
        error_message: Override for either failure; None uses the default messages.

    Raises:
        ValueError: If value is a boolean, not an int or float, or non-finite.
    """
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(  # noqa: TRY004
            "Value must be an int or float, not a boolean"
            if error_message is None
            else error_message
        )
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError(
            "Value must be finite" if error_message is None else error_message
        )


def validate_nonempty_string(
    value,
    error_message: str = "Value must be a non-empty string, not whitespace-only",
) -> None:
    """Validate that value is a string containing non-whitespace characters.

    Args:
        value: The value to validate.
        error_message: The error message to use when validation fails.

    Raises:
        ValueError: If value is not a string, is empty, or is whitespace-only.
    """
    if not isinstance(value, str) or not value.strip():
        raise ValueError(error_message)
