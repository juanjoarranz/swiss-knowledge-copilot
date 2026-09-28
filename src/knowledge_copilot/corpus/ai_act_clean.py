"""Clean verified EUR-Lex page furniture for derived extraction."""

ELI_URL = "http://data.europa.eu/eli/reg/2024/1689/oj"
PUBLICATION_LINES = {
    "en": {"OJ L, 12.7.2024 EN", "EN OJ L, 12.7.2024"},
    "fr": {"JO L du 12.7.2024 FR", "FR JO L du 12.7.2024"},
}


def strip_ai_act_page_furniture(
    page_text: str,
    page_number: int,
    page_count: int,
    language: str,
) -> str:
    """Remove the verified two-line EUR-Lex marker from one PDF page."""
    if language not in PUBLICATION_LINES:
        raise ValueError(f"Unexpected AI Act language: {language}")
    if not 1 <= page_number <= page_count:
        raise ValueError(f"Invalid AI Act PDF page: {page_number}")

    # The title page has a different publication layout and no indexed unit.
    if page_number == 1:
        return page_text

    lines = page_text.splitlines(keepends=True)
    normalized = [" ".join(line.split()) for line in lines]
    expected_eli = {
        f"ELI: {ELI_URL} {page_number}/{page_count}",
        f"{page_number}/{page_count} ELI: {ELI_URL}",
    }
    pair_ends = [
        index
        for index in range(1, len(lines))
        if normalized[index] in expected_eli
        and normalized[index - 1] in PUBLICATION_LINES[language]
    ]
    if len(pair_ends) != 1:
        raise ValueError(
            f"Expected one EUR-Lex page marker on {language} page {page_number}"
        )

    end = pair_ends[0]
    return "".join(lines[: end - 1] + lines[end + 1 :])
