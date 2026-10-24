"""Strict hexadecimal helpers for validating pinned identifiers."""

HEX_DIGITS = frozenset("0123456789abcdefABCDEF")


def is_hex(char: str) -> bool:
    """Check whether a character is a valid hexadecimal digit.

    Only the ASCII characters ``0``-``9``, ``a``-``f`` and ``A``-``F`` are
    accepted. Digits from other scripts that Python's ``int`` can parse, such
    as the Arabic-Indic digits, are rejected, so the result matches the
    hexadecimal notation used by Git commit hashes.

    Args:
        char (str): The character to validate.

    Returns:
        bool: True if the character is a single hexadecimal digit,
            False otherwise.
    """
    return isinstance(char, str) and char in HEX_DIGITS


def hex_counter(input: str) -> int:
    """Count the number of hexadecimal digits in a string.

    Args:
        input (str): The string to inspect.

    Returns:
        number: The total count of characters that are valid
            hexadecimal digits.
    """
    return sum(1 for c in input if is_hex(c))


def is_hex_string(value: str, length: int | None = None) -> bool:
    """Check whether a string contains only hexadecimal digits.

    Every character must be a hexadecimal digit, and the string must have the
    required length when one is given. An empty string is accepted only when
    no length is required.

    Args:
        value (str): The string to validate.
        length (int): Exact required length, or None to accept any length.

    Returns:
        bool: True if the string is a hexadecimal string of the required
            length, False otherwise.
    """
    if not isinstance(value, str):
        return False

    if length is not None and len(value) != length:
        return False

    return all(is_hex(char) for char in value)
