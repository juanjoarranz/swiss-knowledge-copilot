from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from knowledge_copilot.retrieval.fragmentation import (
    fragment_source_b,
    validate_retrieval_units,
    window_offsets,
)
from knowledge_copilot.retrieval.storage import (
    read_retrieval_units,
    write_retrieval_units,
)


@pytest.fixture
def demo_source():
    return SimpleNamespace(
        text="abcdefghijkl",
        unit_id="demo.en#section-1",
        locator="demo#section-1",
        doc_id="demo",
        language="en",
    )


@pytest.mark.parametrize(
    ("length", "expected"),
    [
        (9, [(0, 5), (3, 8), (6, 9)]),
        (10, [(0, 5), (3, 8), (6, 10)]),
        (12, [(0, 5), (3, 8), (6, 11), (9, 12)]),
    ],
)
def test_window_offsets_boundaries(length: int, expected: list[tuple[int, int]]):
    assert window_offsets("abcdefghijkl"[:length], size=5, overlap=2) == expected


def test_fragment_source_b_provenance_and_coverage(demo_source):
    parts = fragment_source_b(demo_source, size=5, overlap=2)

    validate_retrieval_units([demo_source], parts)
    for part in parts:
        assert part.source_unit_id == demo_source.unit_id
        assert part.locator == demo_source.locator
        assert part.doc_id == demo_source.doc_id
        assert part.language == demo_source.language
        assert part.text == demo_source.text[part.char_start : part.char_end]

    altered_parts = [replace(parts[0], text="XXXXX"), *parts[1:]]
    with pytest.raises(ValueError, match="text does not match"):
        validate_retrieval_units([demo_source], altered_parts)

    missing_second_window = [parts[0], *parts[2:]]
    with pytest.raises(ValueError, match="gap before char_start=6"):
        validate_retrieval_units([demo_source], missing_second_window)


def test_retrieval_units_persistence_is_deterministic(demo_source, tmp_path: Path):
    parts = fragment_source_b(demo_source, size=5, overlap=2)
    normal_path = tmp_path / "normal.jsonl"
    reversed_path = tmp_path / "reversed.jsonl"

    normal_hash = write_retrieval_units(parts, normal_path)
    reversed_hash = write_retrieval_units(list(reversed(parts)), reversed_path)

    assert normal_hash == reversed_hash
    expected = sorted(parts, key=lambda part: part.retrieval_id)
    assert read_retrieval_units(normal_path) == expected
    assert read_retrieval_units(reversed_path) == expected
