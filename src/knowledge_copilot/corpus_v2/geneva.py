"""Restore reading order on two-column Geneva Charter pages for Corpus v2."""

import hashlib
from dataclasses import replace
from pathlib import Path

from pypdf import PdfReader

from knowledge_copilot.corpus.schema import SourceUnit

ABOUT_ID = "geneva-ai-charter.fr#about"
GLOSSARY_ID = "geneva-ai-charter.fr#glossaire-8"
ABOUT_HEADING = "À propos de ce document"
GLOSSARY_HEADING = "Glossaire des termes clés"
RAW_FILENAME = "geneva-ai-charter.fr.pdf"


def _nonempty_lines(text: str) -> list[str]:
    """Keep the PDF's plain-extraction reading order, trimming line furniture."""
    return [line.strip() for line in text.splitlines() if line.strip()]


def reflow_about_page(plain_text: str) -> str:
    """Move the late-drawn heading before the two sequential text columns."""
    lines = _nonempty_lines(plain_text)
    if len(lines) < 4 or lines[0] != "2" or lines[-1] != ABOUT_HEADING:
        raise ValueError("Unexpected Geneva about-page extraction")
    return "\n".join([ABOUT_HEADING, *lines[1:-1]])


def reflow_glossary_page(plain_text: str) -> str:
    """Move the late-drawn introduction before the glossary's two columns."""
    lines = _nonempty_lines(plain_text)
    if (
        len(lines) < 6
        or lines[:3] != ["8", GLOSSARY_HEADING, "8"]
        or sum(line.startswith("Ce glossaire explique") for line in lines) != 1
    ):
        raise ValueError("Unexpected Geneva glossary-page extraction")

    introduction = next(
        index for index, line in enumerate(lines) if line.startswith("Ce glossaire explique")
    )
    if introduction <= 3 or introduction < len(lines) - 2:
        raise ValueError("Unexpected Geneva glossary introduction position")

    return "\n".join(
        [
            f"8 {GLOSSARY_HEADING}",
            *lines[introduction:],
            *lines[3:introduction],
        ]
    )


def repair_geneva_source_units(
    original: list[SourceUnit], raw_pdf: Path
) -> list[SourceUnit]:
    """Return v2 records, changing only the two audited Geneva Source Units.

    The frozen v1 records and raw PDF remain untouched. Their provenance and
    locators are copied; only the reading order of the two page texts changes.
    """
    if not raw_pdf.is_file():
        raise FileNotFoundError(raw_pdf)

    source_by_id = {source.unit_id: source for source in original}
    if len(source_by_id) != len(original):
        raise ValueError("Duplicate Source Unit IDs")
    if ABOUT_ID not in source_by_id or GLOSSARY_ID not in source_by_id:
        raise ValueError("Missing Geneva two-column Source Units")

    raw_sha256 = hashlib.sha256(raw_pdf.read_bytes()).hexdigest()
    for unit_id, pages in ((ABOUT_ID, (4, 4)), (GLOSSARY_ID, (10, 10))):
        source = source_by_id[unit_id]
        if (
            source.raw_file != RAW_FILENAME
            or source.raw_sha256 != raw_sha256
            or (source.pdf_page_start, source.pdf_page_end) != pages
        ):
            raise ValueError(f"Unexpected Geneva source provenance: {unit_id}")

    reader = PdfReader(raw_pdf)
    corrected = {
        ABOUT_ID: reflow_about_page(reader.pages[3].extract_text() or ""),
        GLOSSARY_ID: reflow_glossary_page(reader.pages[9].extract_text() or ""),
    }
    return [
        replace(source, text=corrected[source.unit_id])
        if source.unit_id in corrected
        else source
        for source in original
    ]
