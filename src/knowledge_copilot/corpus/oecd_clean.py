"""Clean verified OECD PDF page markers for derived extraction."""


def strip_oecd_page_marker(
    page_text: str,
    page_number: int,
    page_count: int,
) -> str:
    """Remove the verified three-line marker from an OECD body page."""
    if page_count != 12 or not 1 <= page_number <= page_count:
        raise ValueError(f"Unexpected OECD PDF page: {page_number}/{page_count}")

    if not 3 <= page_number <= 11:
        return page_text

    lines = page_text.splitlines(keepends=True)
    expected = ["OECD/LEGAL/0449", "_" * 93, str(page_number)]
    if [line.strip() for line in lines[-3:]] != expected:
        raise ValueError(f"Unexpected OECD marker on page {page_number}")

    return "".join(lines[:-3]).strip()
