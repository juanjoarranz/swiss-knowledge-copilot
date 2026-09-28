"""Separate BK factsheet body text from page numbers and footnotes."""

import re

_NOTES_BY_PAGE = {
    "en": {1: (1, 2, 3, 4), 2: (5, 6, 7, 8)},
    "fr": {1: (1, 2, 3), 2: (4, 5, 6, 7, 8)},
}


def extract_bk_page(
    page_text: str, page_number: int, language: str
) -> tuple[str, dict[int, str]]:
    """Return one page's body and its numbered notes separately."""
    if language not in _NOTES_BY_PAGE or not 1 <= page_number <= 3:
        raise ValueError(f"Unexpected BK page: {language} {page_number}")

    lines = page_text.splitlines()
    if page_number > 1:
        expected_header = ["", "", "", "", f"{page_number}/3"]
        if [line.strip() for line in lines[:5]] != expected_header:
            raise ValueError(f"Unexpected BK page number: {page_number}")
        lines = lines[5:]

    numbers = _NOTES_BY_PAGE[language].get(page_number, ())
    if not numbers:
        return "\n".join(lines).strip(), {}

    starts = []
    for number in numbers:
        pattern = re.compile(rf"^\s*{number}\s+")
        matches = [index for index, line in enumerate(lines) if pattern.match(line)]
        if len(matches) != 1:
            raise ValueError(f"Unexpected BK note {number} on page {page_number}")
        starts.append(matches[0])

    if starts != sorted(starts):
        raise ValueError(f"BK notes out of order on page {page_number}")

    body = "\n".join(lines[: starts[0]]).strip()
    notes = {
        number: "\n".join(lines[start:end]).strip()
        for number, start, end in zip(numbers, starts, starts[1:] + [len(lines)])
    }
    return body, notes


_NOTES_BY_LOCATOR = {
    "what-are-generative-ai-tools": (2, 3),
    "entering-information": (4, 5, 6, 7),
    "using-results": (8,),
}


def append_bk_notes(unit_id: str, body: str, notes: dict[int, str]) -> str:
    """Place only the notes cited by this unit after its body."""
    locator = unit_id.partition("#")[2]
    numbers = _NOTES_BY_LOCATOR.get(locator, ())
    missing = [number for number in numbers if number not in notes]
    if missing:
        raise ValueError(f"Missing BK notes for {unit_id}: {missing}")
    if not numbers:
        return body
    return body + "\n\n" + "\n".join(notes[number] for number in numbers)


_LINE_WRAP = re.compile(r"(?P<left>[^\W\d_]+)-[ \t]*\n[ \t]*(?P<right>[^\W\d_]+)")
_KEEP_HYPHEN = {("co", "rapport"), ("Power", "Point")}


def repair_bk_line_wraps(text: str) -> str:
    """Join verified PDF line wraps while preserving real compounds."""

    def replace(match: re.Match[str]) -> str:
        left, right = match.group("left", "right")
        separator = "-" if (left, right) in _KEEP_HYPHEN else ""
        return left + separator + right

    repaired = _LINE_WRAP.sub(replace, text)
    return repaired.replace("non -\ndisclosure", "non-disclosure")
