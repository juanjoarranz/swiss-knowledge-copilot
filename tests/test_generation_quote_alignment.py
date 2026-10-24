"""Whitespace-only alignment must recover an actual original source substring.

Alignment is separate from strict answer validation. It never changes words,
punctuation, case, accents or hyphens, and never guesses between multiple
whitespace-equivalent occurrences. Production integration is tested separately.
"""

import pytest

from knowledge_copilot.generation.quote_alignment import (
    QuoteAlignmentError,
    align_quote_to_passage,
)


@pytest.mark.parametrize(
    "quote, passage, expected",
    [
        ("data \nsubject", "the data \nsubject has rights", "data \nsubject"),
        ("data subject", "data subject; data subject", "data subject"),
        (
            "inform the \ndata subject",
            "please inform the data \nsubject now",
            "inform the data \nsubject",
        ),
        ("personal data", "the personal   data is protected", "personal   data"),
        ("personal data", "the personal\t\r\ndata is protected", "personal\t\r\ndata"),
        (
            "données personnelles",
            "les données\u00a0personnelles sont protégées",
            "données\u00a0personnelles",
        ),
        (" \tpersonal data\n", "the personal   data is protected", "personal   data"),
        ("été protégé", "Préface : été\n  protégé ; fin", "été\n  protégé"),
    ],
)
def test_returns_the_original_substring_for_exact_or_unique_whitespace_matches(
    quote,
    passage,
    expected,
):
    result = align_quote_to_passage(quote, passage)
    assert result == expected
    assert result in passage


@pytest.mark.parametrize(
    "quote, passage",
    [
        ("data controller", "data processor"),
        ("Data subject", "data subject"),
        ("exception", "ex-\nception"),
        ("identity, purpose", "identity; purpose"),
        ("identity ... purpose", "identity and purpose"),
        ("prote\u0301ge\u0301", "protégé"),
        ("datasubject", "data\nsubject"),
        ("personal data", "données personnelles"),
    ],
)
def test_rejects_every_difference_other_than_whitespace(quote, passage):
    with pytest.raises(QuoteAlignmentError):
        align_quote_to_passage(quote, passage)


@pytest.mark.parametrize(
    "quote, passage",
    [
        ("personal data", "personal\ndata; personal\tdata"),
        ("a\ta", "a  a  a"),
    ],
)
def test_rejects_multiple_whitespace_matches_including_overlapping_ones(quote, passage):
    with pytest.raises(QuoteAlignmentError):
        align_quote_to_passage(quote, passage)


@pytest.mark.parametrize(
    "quote, passage",
    [
        (None, "source text"),
        (True, "source text"),
        (42, "source text"),
        ("", "source text"),
        (" \n\t", "source text"),
        ("quote", None),
        ("quote", True),
        ("quote", 42),
        ("quote", ""),
        ("quote", " \n\t"),
    ],
)
def test_inputs_must_be_nonempty_strings(quote, passage):
    with pytest.raises(ValueError):
        align_quote_to_passage(quote, passage)


def test_recovers_the_exact_source_excerpt_from_the_captured_seed_001_failure():
    source_excerpt = (
        "If the personal data are disclosed abroad, the controller shall also inform the data \n"
        "subject of the State or the international body to which such data are disclosed and if \n"
        "applicable of the guarantees under Article 16 paragraph 2 or the application of an ex-\n"
        "ception under Article 17."
    )
    generated_quote = (
        "If the personal data are disclosed abroad, the controller shall also inform the \n"
        "data subject of the State or the international body to which such data are disclosed and if \n"
        "applicable of the guarantees under Article 16 paragraph 2 or the application of an ex-\n"
        "ception under Article 17."
    )
    passage = "Earlier paragraph.\n4 " + source_excerpt + " \n5 Later paragraph."
    assert generated_quote not in passage
    assert align_quote_to_passage(generated_quote, passage) == source_excerpt


def test_alignment_has_no_console_output(capsys):
    assert align_quote_to_passage("personal data", "personal\ndata") == "personal\ndata"
    assert capsys.readouterr() == ("", "")


def test_quote_alignment_error_is_a_value_error():
    assert issubclass(QuoteAlignmentError, ValueError)


def test_a_literal_match_wins_over_the_ambiguity_check():
    # The quote occurs literally twice, so the whitespace normalization is
    # never needed and no excerpt has to be chosen.
    result = align_quote_to_passage("data subject", "data subject; data subject")
    assert result == "data subject"


@pytest.mark.parametrize(
    "quote, passage",
    [
        ("data subject", "the data \nsubject has rights"),
        ("inform the \ndata subject", "please inform the data \nsubject now"),
        ("personal data", "the personal   data is protected"),
        ("été protégé", "Préface : été\n  protégé ; fin"),
    ],
)
def test_the_aligned_excerpt_only_differs_from_the_quote_in_whitespace(quote, passage):
    result = align_quote_to_passage(quote, passage)
    # The excerpt is a contiguous slice of the original passage.
    assert result in passage
    # And it differs from the quote in whitespace only.
    assert " ".join(result.split()) == " ".join(quote.split())


def test_a_failed_alignment_does_not_return_a_partial_excerpt():
    with pytest.raises(QuoteAlignmentError):
        align_quote_to_passage("data controller", "the data processor acts")
