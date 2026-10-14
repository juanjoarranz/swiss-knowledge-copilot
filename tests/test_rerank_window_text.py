import pytest

from knowledge_copilot.retrieval.rerank_windows import materialize_token_windows


def test_windows_preserve_original_text_and_both_coordinate_systems():
    text = "The report."
    offsets = [(0, 3), (4, 10), (10, 11)]

    result = materialize_token_windows(text, offsets, [(0, 2), (1, 3)])

    assert result == [
        {
            "token_start": 0,
            "token_end": 2,
            "char_start": 0,
            "char_end": 10,
            "text": "The report",
        },
        {
            "token_start": 1,
            "token_end": 3,
            "char_start": 4,
            "char_end": 11,
            "text": "report.",
        },
    ]
    for window in result:
        assert window["text"] == text[window["char_start"]:window["char_end"]]


def test_windows_preserve_accents_and_internal_whitespace():
    text = "\nDonnées sûres.\n"
    offsets = [(1, 8), (9, 14), (14, 15)]

    result = materialize_token_windows(text, offsets, [(0, 3)])

    assert result[0]["text"] == "Données sûres."
    assert (result[0]["char_start"], result[0]["char_end"]) == (1, 15)


def test_no_token_windows_returns_no_text_windows():
    assert materialize_token_windows("", [], []) == []


def test_tokens_may_share_character_offsets():
    result = materialize_token_windows("é", [(0, 1), (0, 1)], [(0, 2)])

    assert result[0]["text"] == "é"
    assert result[0]["token_end"] == 2
    assert result[0]["char_end"] == 1


@pytest.mark.parametrize(
    "window",
    [(-1, 1), (0, 0), (1, 0), (0, 4), (True, 1), (0, 1.5)],
)
def test_invalid_token_window_is_rejected(window):
    with pytest.raises(ValueError):
        materialize_token_windows(
            "The report.", [(0, 3), (4, 10), (10, 11)], [window]
        )


@pytest.mark.parametrize("offset", [(-1, 3), (0, 20), (2, 1), (True, 3)])
def test_invalid_character_offset_is_rejected(offset):
    with pytest.raises(ValueError):
        materialize_token_windows("The report.", [offset], [(0, 1)])
