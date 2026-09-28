"""Date meanings recorded for the frozen Corpus."""

from knowledge_copilot.corpus.schema import DateKind, DatePrecision

SourceDate = tuple[DateKind, str, DatePrecision]

SOURCE_DATES: dict[str, SourceDate] = {
    "fadp": ("in_force", "2023-09-01", "day"),
    "dpo": ("in_force", "2023-09-01", "day"),
    "ai-act": ("in_force", "2024-08-01", "day"),
    "oecd-ai-principles": ("amended", "2024-05-03", "day"),
    "finma-guidance-08-2024": ("published", "2024-12-18", "day"),
    "bk-generative-ai-factsheet": ("versioned", "2024-01-18", "day"),
    "fdpic-ai-statement": ("statement", "2023-11-09", "day"),
    "geneva-ai-charter": ("unspecified", "2025", "year"),
}


def source_date_for(doc_id: str) -> SourceDate:
    """Return the recorded date meaning, value and precision."""
    try:
        return SOURCE_DATES[doc_id]
    except KeyError as exc:
        raise ValueError(f"Unknown document ID: {doc_id}") from exc
