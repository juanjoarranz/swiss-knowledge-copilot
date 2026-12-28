"""Focused integrity checks for the versioned Source Unit corpus."""

import hashlib
from pathlib import Path

import pytest

from knowledge_copilot.corpus.ingest import ingest_corpus
from knowledge_copilot.corpus.manifest import read_manifest, verify_raw_files
from knowledge_copilot.corpus.schema import SourceUnit

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def records() -> list[SourceUnit]:
    raw_dir = ROOT / "data/raw"
    if not raw_dir.exists() or not any(raw_dir.iterdir()):
        pytest.skip("Requires local frozen corpus files in data/raw")
    return ingest_corpus(raw_dir, ROOT / "docs/corpus-manifest.md")


def test_source_units_match_registered_provenance(records: list[SourceUnit]) -> None:
    entries = read_manifest(ROOT / "docs/corpus-manifest.md")
    ids = [record.unit_id for record in records]

    assert len(records) == 579
    assert ids == sorted(set(ids))
    assert {record.raw_file for record in records} == set(entries)

    for record in records:
        entry = entries[record.raw_file]
        assert record.raw_sha256 == entry["sha256"].lower()
        assert record.doc_id == entry["doc_id"]
        assert record.language == entry["lang"]
        assert record.source_format == entry["format"]
        assert record.canonical_url == entry["canonical_url"]
        assert record.source_version == entry["version"]
        assert record.text.strip()
        assert record.locator == (f"{record.doc_id}#{record.unit_id.split('#', 1)[1]}")

        if record.source_format == "pdf":
            assert record.pdf_page_start is not None
            assert record.pdf_page_end is not None
            assert 1 <= record.pdf_page_start <= record.pdf_page_end
        else:
            assert record.pdf_page_start is None
            assert record.pdf_page_end is None


def test_modified_raw_file_is_rejected(tmp_path: Path) -> None:
    original = b"source"
    source = tmp_path / "demo.pdf"
    source.write_bytes(original)
    entries = {
        "demo.pdf": {
            "size": str(len(original)),
            "sha256": hashlib.sha256(original).hexdigest(),
        }
    }

    assert (
        verify_raw_files(entries, tmp_path)["demo.pdf"] == entries["demo.pdf"]["sha256"]
    )

    source.write_bytes(b"wrong!")  # Same size; only its contents changed.
    with pytest.raises(ValueError, match="SHA-256 mismatch"):
        verify_raw_files(entries, tmp_path)


@pytest.mark.parametrize(
    ("unit_id", "expected_pages"),
    [
        ("fadp.en#art-19", (8, 9)),
        ("dpo.en#art-7", (4, 4)),
        ("dpo.fr#art-7", (4, 4)),
        ("ai-act.en#annex-iii", (127, 129)),
        ("ai-act.fr#annex-iii", (127, 129)),
        ("oecd-ai-principles.en#principle-1-3", (8, 9)),
        ("oecd-ai-principles.fr#principle-1-3", (9, 9)),
        ("finma-guidance-08-2024.en#section-2-2", (4, 5)),
        ("finma-guidance-08-2024.fr#section-2-2", (4, 5)),
        ("bk-generative-ai-factsheet.en#entering-information", (1, 2)),
        ("bk-generative-ai-factsheet.fr#entering-information", (2, 2)),
        ("geneva-ai-charter.fr#formation-accompagnement-6", (8, 9)),
    ],
)
def test_audited_pdf_pages(
    records: list[SourceUnit],
    unit_id: str,
    expected_pages: tuple[int, int],
) -> None:
    record = next(record for record in records if record.unit_id == unit_id)
    assert (record.pdf_page_start, record.pdf_page_end) == expected_pages
