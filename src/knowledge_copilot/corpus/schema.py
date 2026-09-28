"""Versioned records for the derived Corpus."""

from dataclasses import dataclass
from typing import Literal

SCHEMA_VERSION = "source-units.v1"

DateKind = Literal[
    "in_force",
    "amended",
    "published",
    "statement",
    "versioned",
    "unspecified",
]
DatePrecision = Literal["day", "year"]


@dataclass(frozen=True, slots=True)
class SourceUnit:
    unit_id: str
    locator: str
    text: str

    raw_file: str
    raw_sha256: str
    doc_id: str
    language: Literal["en", "fr"]
    source_format: Literal["pdf", "html"]

    title: str
    publisher: str
    canonical_url: str
    authority: str
    fetch_date: str

    source_version: str
    source_date_kind: DateKind
    source_date_value: str
    source_date_precision: DatePrecision

    pdf_page_start: int | None
    pdf_page_end: int | None
