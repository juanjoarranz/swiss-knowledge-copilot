"""Strict hexadecimal digit and string validation."""

import pytest

from knowledge_copilot.utils.hexadecimal import (
    hex_counter,
    is_hex,
    is_hex_string,
)


@pytest.mark.parametrize("char", list("0123456789abcdefABCDEF"))
def test_ascii_hexadecimal_digits_are_accepted(char):
    assert is_hex(char) is True


@pytest.mark.parametrize(
    "char",
    [
        "g",
        "z",
        "G",
        "Z",
        " ",
        "\t",
        "\n",
        "+",
        "-",
        "_",
        "0x1",
        "",
        "٣",
        "５",
        "Ａ",
        "é",
    ],
)
def test_non_hexadecimal_characters_are_rejected(char):
    assert is_hex(char) is False


def test_is_hex_rejects_non_string_values():
    assert is_hex(1) is False
    assert is_hex(None) is False
    assert is_hex(b"a") is False


def test_hex_counter_counts_only_hexadecimal_digits():
    assert hex_counter("a" * 40) == 40
    assert hex_counter("a" * 40 + "g") == 40
    assert hex_counter("g" + "a" * 40) == 40
    assert hex_counter("a" * 20 + "-" + "a" * 20) == 40
    assert hex_counter("0123456789abcdef") == 16
    assert hex_counter("abcghi") == 3
    assert hex_counter("") == 0


def test_is_hex_string_requires_every_character_to_be_hexadecimal():
    assert is_hex_string("a" * 40) is True
    assert is_hex_string("0123456789abcdef" * 2 + "0123456789abcdef") is True
    assert is_hex_string("a" * 40 + "g") is False
    assert is_hex_string("g" + "a" * 40) is False
    assert is_hex_string("a" * 20 + "-" + "a" * 20) is False


def test_is_hex_string_checks_the_exact_length():
    assert is_hex_string("a" * 40, 40) is True
    assert is_hex_string("a" * 39, 40) is False
    assert is_hex_string("a" * 41, 40) is False
    assert is_hex_string("", 40) is False


def test_is_hex_string_without_a_length_accepts_any_length():
    assert is_hex_string("") is True
    assert is_hex_string("abc") is True


def test_is_hex_string_rejects_digits_from_other_scripts():
    # Python's `int` parses these, but they are not Git commit hashes.
    assert is_hex_string("\u0663" * 40, 40) is False
    assert is_hex_string("\uff15" * 40, 40) is False


def test_is_hex_string_rejects_non_string_values():
    assert is_hex_string(None, 40) is False
    assert is_hex_string(12345, 40) is False
