def page_span_for_offsets(
    page_texts: list[str], start: int, end: int
) -> tuple[int, int]:
    """Return the 1-based PDF page span overlapping [start, end)."""

    cursor = 0
    start_page = None
    end_page = None

    if 0 <= start < end <= len("\n".join(page_texts)):
        for page_number, page_text in enumerate(page_texts, start=1):
            page_start = cursor
            page_end = page_start + len(page_text)

            if max(start, page_start) < min(end, page_end):
                if start_page is None:
                    start_page = page_number
                end_page = page_number

            cursor = page_end + 1

    if start_page is None or end_page is None:
        raise ValueError()

    return (start_page, end_page)


def locate_pdf_unit(
    page_texts: list[str], unit_text: str, unit_id: str
) -> tuple[int, int]:
    """Locate one complete unit in PDF text and return its 1-based page span."""

    joined_text = "\n".join(page_texts)

    if not unit_text.strip():
        raise ValueError(f"Empty unit text: {unit_id}")

    start = joined_text.find(unit_text)
    if start == -1:
        raise ValueError(f"Unit not found in PDF: {unit_id}")

    if joined_text.find(unit_text, start + 1) != -1:
        raise ValueError(f"Unit text appears more than once in PDF: {unit_id}")

    end = start + len(unit_text)

    return page_span_for_offsets(page_texts, start, end)
