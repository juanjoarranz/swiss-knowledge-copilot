"""Build versioned Source Unit records from verified Corpus inputs."""

from pathlib import Path

from pypdf import PdfReader

from knowledge_copilot.corpus.ai_act_clean import strip_ai_act_page_furniture
from knowledge_copilot.corpus.bk_clean import (
    append_bk_notes,
    extract_bk_page,
    repair_bk_line_wraps,
)
from knowledge_copilot.corpus.fedlex_clean import (
    strip_fedlex_running_header,
    trim_fedlex_trailing_heading,
)
from knowledge_copilot.corpus.finma_clean import append_finma_notes, extract_finma_page
from knowledge_copilot.corpus.geneva_clean import clean_geneva_unit
from knowledge_copilot.corpus.loader import (
    load_corpus_units,
    split_ai_act_units,
    split_bk_units,
    split_fedlex_articles,
    split_finma_units,
    split_oecd_units,
)
from knowledge_copilot.corpus.manifest import read_manifest, verify_raw_files
from knowledge_copilot.corpus.oecd_clean import strip_oecd_page_marker
from knowledge_copilot.corpus.page_map import locate_pdf_unit
from knowledge_copilot.corpus.schema import SourceUnit
from knowledge_copilot.corpus.source_dates import source_date_for


def build_source_unit(
    unit_id: str,
    unit_text: str,
    entry: dict[str, str],
    verified_sha256: str,
    pdf_pages: tuple[int, int] | None,
) -> SourceUnit:
    """Combine one structural unit with verified source provenance."""
    doc_id = entry["doc_id"]
    language = entry["lang"]
    source_format = entry["format"]
    prefix = f"{doc_id}.{language}#"

    if not unit_id.startswith(prefix) or len(unit_id) == len(prefix):
        raise ValueError(f"Unit ID does not match source: {unit_id}")
    if not unit_text.strip():
        raise ValueError(f"Empty Source Unit: {unit_id}")
    if language not in {"en", "fr"}:
        raise ValueError(f"Unexpected language: {language}")
    if source_format not in {"pdf", "html"}:
        raise ValueError(f"Unexpected source format: {source_format}")

    if source_format == "pdf":
        if pdf_pages is None or not (1 <= pdf_pages[0] <= pdf_pages[1]):
            raise ValueError(f"Missing or invalid PDF pages: {unit_id}")
    elif pdf_pages is not None:
        raise ValueError(f"HTML unit cannot have PDF pages: {unit_id}")

    date_kind, date_value, date_precision = source_date_for(doc_id)
    page_start, page_end = pdf_pages if pdf_pages is not None else (None, None)

    return SourceUnit(
        unit_id=unit_id,
        locator=f"{doc_id}#{unit_id[len(prefix) :]}",
        text=unit_text,
        raw_file=entry["file"],
        raw_sha256=verified_sha256,
        doc_id=doc_id,
        language=language,
        source_format=source_format,
        title=entry["title"],
        publisher=entry["publisher"],
        canonical_url=entry["canonical_url"],
        authority=entry["authority"],
        fetch_date=entry["fetch_date"],
        source_version=entry["version"],
        source_date_kind=date_kind,
        source_date_value=date_value,
        source_date_precision=date_precision,
        pdf_page_start=page_start,
        pdf_page_end=page_end,
    )


def ingest_corpus(raw_dir: Path, manifest_path: Path) -> list[SourceUnit]:
    """Build Source Units only after verifying every frozen source file."""
    entries = read_manifest(manifest_path)
    hashes = verify_raw_files(entries, raw_dir)
    historical_units = load_corpus_units(raw_dir)
    records: list[SourceUnit] = []

    for filename, entry in entries.items():
        prefix = f"{entry['doc_id']}.{entry['lang']}#"
        variant_units = [
            (unit_id, text)
            for unit_id, text in historical_units.items()
            if unit_id.startswith(prefix)
        ]
        if not variant_units:
            raise ValueError(f"No Source Units for {filename}")

        page_texts = None
        finma_notes = None
        bk_notes = None
        if entry["format"] == "pdf":
            reader = PdfReader(raw_dir / filename)

            if entry["doc_id"] in {"fadp", "dpo"}:
                page_texts = [
                    strip_fedlex_running_header(
                        page.extract_text() or "",
                        number,
                        len(reader.pages),
                        entry["doc_id"],
                        entry["lang"],
                    )
                    for number, page in enumerate(reader.pages, 1)
                ]
                extracted = split_fedlex_articles(
                    "\n".join(page_texts), entry["doc_id"], entry["lang"]
                )
                variant_units = [
                    (unit_id, trim_fedlex_trailing_heading(text, unit_id))
                    for unit_id, text in extracted.items()
                ]

            elif entry["doc_id"] == "ai-act":
                page_texts = [
                    strip_ai_act_page_furniture(
                        page.extract_text() or "",
                        number,
                        len(reader.pages),
                        entry["lang"],
                    )
                    for number, page in enumerate(reader.pages, 1)
                ]
                extracted = split_ai_act_units("\n".join(page_texts), entry["lang"])
                variant_units = list(extracted.items())

            elif entry["doc_id"] == "oecd-ai-principles":
                page_texts = [
                    strip_oecd_page_marker(
                        page.extract_text() or "",
                        number,
                        len(reader.pages),
                    )
                    for number, page in enumerate(reader.pages, 1)
                ]
                extracted = split_oecd_units("\n".join(page_texts), entry["lang"])
                variant_units = list(extracted.items())

            elif entry["doc_id"] == "finma-guidance-08-2024":
                page_parts = [
                    extract_finma_page(page.extract_text() or "", number, entry["lang"])
                    for number, page in enumerate(reader.pages, 1)
                ]
                page_texts = [body for body, _notes in page_parts]
                finma_notes = {
                    number: note
                    for _body, notes in page_parts
                    for number, note in notes.items()
                }
                if len(finma_notes) != 10:
                    raise ValueError(f"Unexpected FINMA notes: {filename}")
                extracted = split_finma_units("\n".join(page_texts), entry["lang"])
                variant_units = list(extracted.items())

            elif entry["doc_id"] == "bk-generative-ai-factsheet":
                page_parts = [
                    extract_bk_page(page.extract_text() or "", number, entry["lang"])
                    for number, page in enumerate(reader.pages, 1)
                ]
                page_texts = [body for body, _notes in page_parts]
                bk_notes = {
                    number: note
                    for _body, notes in page_parts
                    for number, note in notes.items()
                }
                if len(bk_notes) != 8:
                    raise ValueError(f"Unexpected BK notes: {filename}")
                extracted = split_bk_units("\n".join(page_texts), entry["lang"])
                variant_units = list(extracted.items())

            else:
                mode = "layout" if entry["doc_id"] == "geneva-ai-charter" else "plain"
                page_texts = [
                    page.extract_text(extraction_mode=mode) or ""
                    for page in reader.pages
                ]

        for unit_id, text in variant_units:
            pages = (
                locate_pdf_unit(page_texts, text, unit_id)
                if page_texts is not None
                else None
            )

            if finma_notes is not None:
                text = append_finma_notes(unit_id, text, finma_notes)

            if bk_notes is not None:
                text = repair_bk_line_wraps(append_bk_notes(unit_id, text, bk_notes))

            if entry["doc_id"] == "geneva-ai-charter":
                if pages is None:
                    raise ValueError(f"Missing Geneva PDF pages: {unit_id}")
                text = clean_geneva_unit(text, unit_id, pages)

            records.append(
                build_source_unit(unit_id, text, entry, hashes[filename], pages)
            )

    record_ids = [record.unit_id for record in records]
    if len(record_ids) != len(set(record_ids)) or set(record_ids) != set(
        historical_units
    ):
        raise ValueError("Derived Source Unit IDs differ from historical IDs")

    return sorted(records, key=lambda record: record.unit_id)
