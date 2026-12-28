"""Regression checks for Geneva Charter two-column reading order."""

import json
from pathlib import Path
from shutil import copyfile, copytree

import pytest

from knowledge_copilot.corpus.storage import read_source_units
from knowledge_copilot.corpus_v2.geneva import (
    reflow_about_page,
    reflow_glossary_page,
    repair_geneva_source_units,
)
from knowledge_copilot.generation.quote_alignment import (
    QuoteAlignmentError,
    align_quote_to_passage,
    prepare_answer_evidence,
)
from knowledge_copilot.retrieval.vector_manifest import validate_derived_inputs
from scripts.prepare_demo_corpus_provenance import prepare_provenance

ROOT = Path(__file__).resolve().parents[1]
RAW_PDF = ROOT / "data/raw/geneva-ai-charter.fr.pdf"
SOURCES_V1 = ROOT / "data/derived/source-units.v1.jsonl"
CAPTURE = ROOT / "data/eval/results/answer-evaluation.v1/seed-013/response.json"


def test_about_reflow_restores_heading_and_column_continuity() -> None:
    page = (
        "2\n"
        "Left first line\nLeft second line\n"
        "Right first line\nRight second line\n"
        "À propos de ce document\n"
    )

    assert reflow_about_page(page) == (
        "À propos de ce document\n"
        "Left first line\nLeft second line\n"
        "Right first line\nRight second line"
    )


def test_glossary_reflow_moves_introduction_before_terms() -> None:
    page = (
        "8\nGlossaire des termes clés\n8\n"
        "Left term: definition\nRight term: definition\n"
        "Ce glossaire explique les termes.\n"
    )

    assert reflow_glossary_page(page) == (
        "8 Glossaire des termes clés\n"
        "Ce glossaire explique les termes.\n"
        "Left term: definition\nRight term: definition"
    )


@pytest.mark.parametrize(
    ("reflow", "bad_page"),
    [
        (reflow_about_page, "À propos de ce document\nBody\n"),
        (reflow_glossary_page, "Glossaire des termes clés\nBody\n"),
    ],
)
def test_reflow_rejects_unexpected_pdf_layout(reflow, bad_page: str) -> None:
    with pytest.raises(ValueError, match="Unexpected Geneva"):
        reflow(bad_page)


@pytest.mark.skipif(
    not (RAW_PDF.exists() and SOURCES_V1.exists()),
    reason="Requires local frozen corpus files in data/raw and data/derived",
)
def test_v2_repairs_only_two_source_units_without_changing_v1(tmp_path: Path) -> None:
    prepare_provenance(ROOT, tmp_path)
    copytree(ROOT / "data/raw", tmp_path / "data/raw")
    derived = tmp_path / "data/derived"
    derived.mkdir()
    for name in (
        "source-units.v1.manifest.json",
        "source-units.v1.jsonl",
        "retrieval-units.v1.manifest.json",
        "retrieval-units.a.v1.jsonl",
        "retrieval-units.b.v1.jsonl",
    ):
        copyfile(ROOT / "data/derived" / name, derived / name)
    validate_derived_inputs(tmp_path)
    before = SOURCES_V1.read_bytes()
    original = read_source_units(SOURCES_V1)
    repaired = repair_geneva_source_units(original, RAW_PDF)

    changes = {
        old.unit_id
        for old, new in zip(original, repaired, strict=True)
        if old.text != new.text
    }
    assert changes == {
        "geneva-ai-charter.fr#about",
        "geneva-ai-charter.fr#glossaire-8",
    }
    assert len(repaired) == len(original) == 579
    assert SOURCES_V1.read_bytes() == before

    glossary = next(
        unit for unit in repaired if unit.unit_id == "geneva-ai-charter.fr#glossaire-8"
    )
    assert glossary.text.index("Ce glossaire explique") < glossary.text.index(
        "Intelligence artificielle (IA)"
    )
    assert glossary.text.index("Intelligence artificielle (IA)") < glossary.text.index(
        "Consentement explicite"
    )

    for old, new in zip(original, repaired, strict=True):
        assert old.unit_id == new.unit_id
        assert old.locator == new.locator
        assert old.raw_sha256 == new.raw_sha256
        assert old.pdf_page_start == new.pdf_page_start
        assert old.pdf_page_end == new.pdf_page_end


@pytest.mark.skipif(
    not (RAW_PDF.exists() and SOURCES_V1.exists()),
    reason="Requires local frozen corpus files in data/raw and data/derived",
)
def test_captured_seed_013_quote_aligns_only_with_repaired_source() -> None:
    original = read_source_units(SOURCES_V1)
    repaired = repair_geneva_source_units(original, RAW_PDF)
    about_v1 = next(
        unit for unit in original if unit.unit_id == "geneva-ai-charter.fr#about"
    )
    about_v2 = next(
        unit for unit in repaired if unit.unit_id == "geneva-ai-charter.fr#about"
    )
    capture = json.loads(CAPTURE.read_text(encoding="utf-8"))
    answer = json.loads(
        next(
            content["text"]
            for item in capture["response"]["output"]
            for content in item["content"]
            if content["type"] == "output_text"
        )
    )
    quote = answer["claims"][3]["evidence"][1]["quote"]

    with pytest.raises(QuoteAlignmentError):
        align_quote_to_passage(quote, about_v1.text)
    assert align_quote_to_passage(quote, about_v2.text)

    passages = [dict(passage) for passage in capture["passages"]]
    next(p for p in passages if p["citation_id"] == "S3")["text"] = about_v2.text
    prepared = prepare_answer_evidence(answer, passages, language="en")
    assert prepared["answer"]["status"] == "complete"
    assert prepared["answer"]["claims"][3]["evidence"][1]["quote"] == quote
