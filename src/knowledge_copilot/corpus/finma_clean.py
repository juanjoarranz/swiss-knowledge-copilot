"""Separate FINMA page text from page numbers and numbered footnotes."""

import re

_PAGE_COUNTS = {"en": 7, "fr": 8}
_NOTES_BY_PAGE = {
    "en": {3: (1, 2, 3, 4), 4: (5, 6), 5: (7, 8), 6: (9, 10)},
    "fr": {3: (1, 2, 3, 4), 5: (5, 6, 7), 6: (8, 9, 10)},
}


def extract_finma_page(
    page_text: str, page_number: int, language: str
) -> tuple[str, dict[int, str]]:
    """Return page body and its numbered notes separately."""
    if language not in _PAGE_COUNTS:
        raise ValueError(f"Unexpected FINMA language: {language}")

    page_count = _PAGE_COUNTS[language]
    if not 1 <= page_number <= page_count:
        raise ValueError(f"Unexpected FINMA page: {page_number}/{page_count}")

    lines = page_text.splitlines()
    if page_number > 1:
        expected_header = ["", "", f"{page_number}/{page_count}", ""]
        if [line.strip() for line in lines[:4]] != expected_header:
            raise ValueError(f"Unexpected FINMA page number: {page_number}")
        lines = lines[4:]

    numbers = _NOTES_BY_PAGE[language].get(page_number, ())
    if not numbers:
        return "\n".join(lines).strip(), {}

    def note_starts(number: int, after: int = -1) -> list[int]:
        pattern = re.compile(rf"^\s*{number}\s+")
        return [
            index
            for index in range(after + 1, len(lines))
            if pattern.match(lines[index])
        ]

    first_matches = note_starts(numbers[0])
    if not first_matches:
        raise ValueError(f"Missing FINMA note {numbers[0]} on page {page_number}")

    # Page 3 also has a numbered heading; its final match starts the note.
    starts = [first_matches[-1]]
    for number in numbers[1:]:
        matches = note_starts(number, starts[-1])
        if len(matches) != 1:
            raise ValueError(f"Unexpected FINMA note {number} on page {page_number}")
        starts.append(matches[0])

    body = "\n".join(lines[: starts[0]]).strip()
    notes = {
        number: "\n".join(lines[start:end]).strip()
        for number, start, end in zip(numbers, starts, starts[1:] + [len(lines)])
    }
    return body, notes


_NOTES_BY_SECTION = {
    "section-1": (1, 2),
    "section-2": (3, 4),
    "section-2-2": (5, 6, 7),
    "section-2-4": (8, 9, 10),
}


def append_finma_notes(unit_id: str, body: str, notes: dict[int, str]) -> str:
    """Place a section's source notes after its complete body."""
    locator = unit_id.partition("#")[2]
    numbers = _NOTES_BY_SECTION.get(locator, ())
    missing = [number for number in numbers if number not in notes]
    if missing:
        raise ValueError(f"Missing FINMA notes for {unit_id}: {missing}")
    if not numbers:
        return body
    return body + "\n\n" + "\n".join(notes[number] for number in numbers)
