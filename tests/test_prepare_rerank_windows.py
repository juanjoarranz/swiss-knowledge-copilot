from itertools import pairwise

import pytest

from knowledge_copilot.retrieval.rerank_windows import prepare_rerank_windows


class CharacterTokenizer:
    """Provide deterministic token lengths without downloads or model dependencies."""

    model_max_length = 512

    def num_special_tokens_to_add(self, pair=False):
        return 4 if pair else 2

    def __call__(
        self,
        text,
        text_pair=None,
        *,
        add_special_tokens=True,
        truncation=False,
        return_offsets_mapping=False,
        verbose=False,
    ):
        assert truncation is False
        input_ids = [ord(character) for character in text]
        if text_pair is not None:
            input_ids.extend(ord(character) for character in text_pair)
        if add_special_tokens:
            input_ids.extend([0] * self.num_special_tokens_to_add(text_pair is not None))

        result = {"input_ids": input_ids}
        if return_offsets_mapping:
            assert text_pair is None
            assert add_special_tokens is False
            result["offset_mapping"] = [(position, position + 1) for position in range(len(text))]
        return result


def test_prepared_pair_count_includes_special_tokens_and_function_is_silent(capsys):
    tokenizer = CharacterTokenizer()

    windows = prepare_rerank_windows(
        tokenizer,
        "Q",
        "abc",
        max_sequence_tokens=8,
        overlap_tokens=1,
    )

    assert len(windows) == 1
    assert windows[0]["text"] == "abc"
    actual_count = len(tokenizer("Q", "abc")["input_ids"])
    assert actual_count == 8  # One query token, three passage tokens, four special tokens.
    assert windows[0]["pair_tokens"] == actual_count
    assert capsys.readouterr().out == ""


class BoundaryTokenizer(CharacterTokenizer):
    """Simulate an extra token introduced when encoding a query-window pair."""

    def __call__(self, text, text_pair=None, **kwargs):
        result = super().__call__(text, text_pair, **kwargs)
        if text_pair is not None:
            result["input_ids"].append(999)
        return result


def test_overlong_pairs_are_replanned_without_losing_passage_coverage(capsys):
    tokenizer = BoundaryTokenizer()
    passage = "abcdefghij"

    windows = prepare_rerank_windows(
        tokenizer,
        "Q",
        passage,
        max_sequence_tokens=10,
        overlap_tokens=1,
    )

    assert [(window["token_start"], window["token_end"]) for window in windows] == [
        (0, 4), (3, 7), (6, 10)
    ]
    assert windows[0]["char_start"] == 0
    assert windows[-1]["char_end"] == len(passage)
    for window in windows:
        assert window["text"] == passage[window["char_start"]:window["char_end"]]
        assert window["pair_tokens"] == len(tokenizer("Q", window["text"])["input_ids"])
        assert window["pair_tokens"] <= 10
    for previous, current in pairwise(windows):
        assert current["token_start"] == previous["token_end"] - 1
    assert capsys.readouterr().out == ""


def test_replanning_fails_explicitly_when_window_cannot_exceed_overlap():
    with pytest.raises(ValueError, match="overlap"):
        prepare_rerank_windows(
            BoundaryTokenizer(),
            "Q",
            "abcdefghij",
            max_sequence_tokens=7,
            overlap_tokens=1,
        )
