"""Clean recurring Fedlex PDF page headers for derived extraction."""

import re


def strip_fedlex_running_header(
    page_text: str,
    page_number: int,
    page_count: int,
    doc_id: str,
    language: str,
) -> str:
    """Remove the verified three-line header from a Fedlex body page."""
    sr_numbers = {"fadp": "235.1", "dpo": "235.11"}
    if doc_id not in sr_numbers or language not in {"en", "fr"}:
        raise ValueError(f"Unexpected Fedlex variant: {doc_id}.{language}")
    if not 1 <= page_number <= page_count:
        raise ValueError(f"Invalid PDF page: {page_number}")

    # The first page has a different title/notice layout.
    if page_number == 1:
        return page_text

    lines = page_text.splitlines(keepends=True)
    if len(lines) < 3:
        raise ValueError(f"Incomplete header on {doc_id}.{language} page {page_number}")

    first, second, third = (" ".join(line.split()) for line in lines[:3])
    title_prefix = "Data Protection" if language == "en" else "Protection des donn"

    if (
        not first.startswith(title_prefix)
        or second != f"{page_number} / {page_count}"
        or third != sr_numbers[doc_id]
    ):
        raise ValueError(f"Unexpected header on {doc_id}.{language} page {page_number}")

    return "".join(lines[3:])


_TRAILING_HEADING_ARTICLES = {
    "fadp": {4, 13, 15, 18, 24, 29, 32, 42, 48, 53, 55, 58, 59, 66, 67},
    "dpo": {6, 7, 12, 15, 19, 22, 24, 28, 30, 31, 34, 35, 44},
}
_TRAILING_HEADING = re.compile(r"(?m)^[ \t]*(?:Section|Chapter|Chapitre)[ \t]+\d+\b")


def trim_fedlex_trailing_heading(unit_text: str, unit_id: str) -> str:
    """Exclude a verified following structural heading from an article."""
    try:
        doc_id, rest = unit_id.split(".", 1)
        article_number = int(rest.split("#art-", 1)[1])
    except (ValueError, IndexError) as exc:
        raise ValueError(f"Invalid Fedlex unit ID: {unit_id}") from exc

    if doc_id not in _TRAILING_HEADING_ARTICLES:
        raise ValueError(f"Unexpected Fedlex document: {doc_id}")

    match = _TRAILING_HEADING.search(unit_text)
    expected = article_number in _TRAILING_HEADING_ARTICLES[doc_id]
    if expected != (match is not None):
        raise ValueError(f"Unexpected trailing heading in {unit_id}")

    return unit_text[: match.start()].rstrip() if match else unit_text
