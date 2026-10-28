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


def validate_dict_fields(
    input_dict: dict,
    required_envelope_fields: tuple,
    envelope_name: str | None = None,
) -> None:
    """Validate that a mapping holds exactly the required fields.

    Args:
        input_dict: The mapping to validate.
        required_envelope_fields: The tuple of required field names.
        envelope_name: Optional name of the envelope, used to improve the error message.

    Raises:
        ValueError: If the value is not a mapping, if a required field is missing,
            or if the mapping holds fields outside the required ones.
    """
    label = f"'{envelope_name}'" if envelope_name else "envelope"
    if not isinstance(input_dict, dict):
        raise ValueError(  # noqa: TRY004
            f"Invalid {label} value: expected a mapping, got {input_dict!r}."
        )

    missing_fields = [
        name for name in required_envelope_fields if name not in input_dict
    ]
    if missing_fields:
        raise ValueError(
            f"Invalid {label} fields: expected exactly "
            f"{list(required_envelope_fields)}, got missing {missing_fields}."
        )

    unknown_fields = sorted(set(input_dict) - set(required_envelope_fields), key=repr)
    if unknown_fields:
        raise ValueError(
            f"Invalid {label} fields: expected exactly "
            f"{list(required_envelope_fields)}, got unexpected {unknown_fields}."
        )


def validate_nonempty_list(
    value,
    error_message: str = "Value must be a non-empty list",
) -> None:
    """Validate that value is a list containing at least one element.

    Args:
        value: The value to validate.
        error_message: The error message to use when validation fails.

    Raises:
        ValueError: If value is not a list or is empty.
    """
    if not isinstance(value, list) or not value:
        raise ValueError(error_message)


def validate_non_duplicate_value(
    value, value_set: set, field_name: str | None = None
) -> None:
    """Validate that value is not already present in value_set, adding it if absent.

    Args:
        value: The value to validate.
        value_set: The set of already seen values.
        field_name: Optional name of the field, used to improve the error message.

    Raises:
        ValueError: If value is already present in value_set.
    """
    if value in value_set:
        label = f" for field '{field_name}'" if field_name else ""
        raise ValueError(f"Duplicate value{label}: {value!r}.")
    value_set.add(value)
