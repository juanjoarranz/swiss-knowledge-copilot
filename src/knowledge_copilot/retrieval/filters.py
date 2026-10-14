def select_eligible_rows(
    rows: list[dict],
    *,
    doc_id: str | None = None,
    language: str | None = None,
    publisher: str | None = None,
) -> set[int]:
    """Return zero-based positions of rows matching all supplied filters.

    Args:
        rows: Metadata dictionaries to filter. Document ID and language are
            top-level fields; publisher is stored in the nested ``source`` dict.
        doc_id: Required document ID, or None to skip this filter.
        language: Required language, or None to skip this filter.
        publisher: Required publisher, or None to skip this filter.

    Returns:
        A set of row original positions whose metadata exactly matches every non-None
        filter. With no filters, all row positions are returned. Empty input
        returns an empty set.

    Raises:
        KeyError: If a row lacks a metadata key needed by an active filter.
    """

    row_positions = set()
    for position, row in enumerate(rows):

        selected_row = True
        for key, value in (
            ("doc_id", doc_id),
            ("language", language),
            ("publisher", publisher),
        ):

            if value is None:
                continue

            if key == "publisher":
                if row["source"][key] != value:
                    selected_row = False
                continue

            if row[key] != value:
                selected_row = False

        if selected_row:
            row_positions.add(position)

    return row_positions
