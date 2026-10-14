from contextlib import redirect_stdout
from io import StringIO
from itertools import pairwise

import pytest

from knowledge_copilot.retrieval.rerank_windows import plan_token_windows


@pytest.mark.parametrize(
    ("token_count", "window_size", "overlap", "expected"),
    [
        (0, 503, 64, []),
        (10, 503, 64, [(0, 10)]),
        (503, 503, 64, [(0, 503)]),
        (504, 503, 64, [(0, 503), (439, 504)]),
        (879, 503, 64, [(0, 503), (439, 879)]),
        (1000, 503, 64, [(0, 503), (439, 942), (878, 1000)]),
        (1000, 503, 0, [(0, 503), (503, 1000)]),
    ],
)
def test_token_windows_cover_input_without_redundant_tail(
    token_count, window_size, overlap, expected
):
    windows = plan_token_windows(token_count, window_size, overlap)

    assert windows == expected
    if not windows:
        return

    assert windows[0][0] == 0
    assert windows[-1][1] == token_count
    assert all(0 <= start < end <= token_count for start, end in windows)
    assert all(end - start <= window_size for start, end in windows)

    for previous, current in pairwise(windows):
        assert current[0] == previous[1] - overlap
        assert current[1] > previous[1]


@pytest.mark.parametrize(
    ("token_count", "window_size", "overlap"),
    [
        (True, 503, 64),
        (-1, 503, 64),
        (1.5, 503, 64),
        (10, True, 0),
        (10, 0, 0),
        (10, 1.5, 0),
        (10, 503, True),
        (10, 503, -1),
        (10, 503, 1.5),
        (10, 503, 503),
        (0, 503, 504),
    ],
)
def test_token_windows_reject_invalid_parameters_even_for_empty_input(
    token_count, window_size, overlap
):
    with pytest.raises(ValueError):
        plan_token_windows(token_count, window_size, overlap)


def test_long_passage_is_fully_covered_without_printing():
    output = StringIO()

    with redirect_stdout(output):
        windows = plan_token_windows(10000, 503, 64)

    assert len(windows) > 11
    assert windows[0][0] == 0
    assert windows[-1][1] == 10000
    assert all(0 <= start < end <= 10000 for start, end in windows)
    assert all(end - start <= 503 for start, end in windows)

    for previous, current in pairwise(windows):
        assert current[0] == previous[1] - 64
        assert current[1] > previous[1]

    assert output.getvalue() == ""
