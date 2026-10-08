from dataclasses import dataclass

from knowledge_copilot.corpus.schema import SourceUnit


def window_offsets(text: str, size: int, overlap: int) -> list[tuple[int, int]]:
    if size <= 0:
        raise ValueError("size must be positive")
    if overlap < 0:
        raise ValueError("overlap must not be negative")
    if overlap >= size:
        raise ValueError("overlap must be smaller than size")

    if not text:
        return []

    if len(text) <= size:
        return [(0, len(text))]

    step = size - overlap
    offsets = []
    start = 0

    while True:
        end = min(start + size, len(text))
        offsets.append((start, end))

        if end >= len(text):
            break

        start += step

    return offsets


@dataclass
class RetrievalUnit:
    retrieval_id: str
    source_unit_id: str
    locator: str
    doc_id: str
    language: str
    text: str
    char_start: int
    char_end: int


def fragment_source_b(
    unit: SourceUnit, size: int = 1500, overlap: int = 200
) -> list[RetrievalUnit]:
    """Fragment a Source Unit into overlapping fixed-size windows.

    The text is split into consecutive windows of at most `size` characters,
    each starting `size - overlap` characters after the previous one, so that
    adjacent windows share `overlap` characters. Every window becomes a
    RetrievalUnit with a deterministic ID of the form
    "{unit_id}|b:c{size}:o{overlap}:v1:{index:04d}".

    Args:
        unit: The Source Unit to fragment.
        size: Maximum number of characters per window. Must be positive.
        overlap: Number of characters shared by consecutive windows. Must
            be non-negative and smaller than `size`.

    Returns:
        One RetrievalUnit per window, in document order. The list is empty
        when the source text is empty.

    Raises:
        ValueError: If `size` is not positive, or if `overlap` is negative
            or not smaller than `size`.
    """
    windows = window_offsets(unit.text, size, overlap)

    retrieval_units: list[RetrievalUnit] = []
    for index, (start, end) in enumerate(windows):
        retrieval_text = unit.text[start:end]
        retrieval_units.append(
            RetrievalUnit(
                retrieval_id=f"{unit.unit_id}|b:c{size}:o{overlap}:v1:{index:04d}",
                source_unit_id=unit.unit_id,
                locator=unit.locator,
                doc_id=unit.doc_id,
                language=unit.language,
                text=retrieval_text,
                char_start=start,
                char_end=end,
            )
        )

    return retrieval_units


def fragment_source_a(unit: SourceUnit) -> list[RetrievalUnit]:
    """Fragment a Source Unit into a single whole-text Retrieval Unit.

    The source text is not split; it is kept intact as one RetrievalUnit
    spanning the full text, with a deterministic ID of the form
    "{unit_id}|a:whole:v1:0000". This strategy preserves the complete
    context of a unit and is intended for short sources that fit
    within the retrieval window without fragmentation.

    Args:
        unit: The Source Unit to fragment.

    Returns:
        A one-element list containing a RetrievalUnit whose text is the
        full source text, with char_start=0 and char_end=len(unit.text).
        The text is empty when the source text is empty.
    """
    retrieval_units: list[RetrievalUnit] = [
        RetrievalUnit(
            retrieval_id=f"{unit.unit_id}|a:whole:v1:0000",
            source_unit_id=unit.unit_id,
            locator=unit.locator,
            doc_id=unit.doc_id,
            language=unit.language,
            text=unit.text,
            char_start=0,
            char_end=len(unit.text),
        )
    ]
    return retrieval_units


def validate_retrieval_units(
    sources: list[SourceUnit], parts: list[RetrievalUnit]
) -> None:
    """Validate Retrieval Units against their Source Units.

    Raises ValueError when an invariant is violated:
    - Duplicate Source Unit or Retrieval Unit IDs.
    - A Retrieval Unit with no resolvable Source Unit.
    - doc_id, language, or locator that does not match the source.
    - Indices out of range, or text that does not match source.text[char_start:char_end].
    - Coverage gaps, windows that only repeat already-covered text,
      or a Source Unit with no Retrieval Units.
    """

    # --- Duplicate IDs -------------------------------------------------
    source_ids = [source.unit_id for source in sources]
    part_ids = [part.retrieval_id for part in parts]
    if len(source_ids) != len(set(source_ids)):
        raise ValueError("Duplicate Source Unit IDs")
    if len(part_ids) != len(set(part_ids)):
        raise ValueError("Duplicate Retrieval Unit IDs")

    sources_by_id = {source.unit_id: source for source in sources}
    parts_by_source_id: dict[str, list[RetrievalUnit]] = {}

    # --- Per-Retrieval-Unit checks ------------------------------------
    for part in parts:
        if part.source_unit_id is None or part.source_unit_id == "":
            raise ValueError(f"{part.retrieval_id}: Retrieval Unit without source")

        source = sources_by_id.get(part.source_unit_id)
        if source is None:
            raise ValueError(
                f"{part.retrieval_id}: references unknown Source Unit {part.source_unit_id}"
            )

        if part.doc_id != source.doc_id:
            raise ValueError(
                f"{part.retrieval_id}: doc_id mismatch with {source.unit_id}"
            )
        if part.language != source.language:
            raise ValueError(
                f"{part.retrieval_id}: language mismatch with {source.unit_id}"
            )
        if part.locator != source.locator:
            raise ValueError(
                f"{part.retrieval_id}: locator mismatch with {source.unit_id}"
            )

        # Index bounds within the source text.
        if (
            part.char_start < 0
            or part.char_end > len(source.text)
            or part.char_start > part.char_end
        ):
            raise ValueError(
                f"{part.retrieval_id}: indices ({part.char_start}, {part.char_end}) "
                f"out of range for text of length {len(source.text)}"
            )

        # Stored text must equal the source slice.
        if part.text != source.text[part.char_start : part.char_end]:
            raise ValueError(
                f"{part.retrieval_id}: text does not match "
                f"source.text[{part.char_start}:{part.char_end}]"
            )

        parts_by_source_id.setdefault(part.source_unit_id, []).append(part)

    # --- Coverage check per Source Unit --------------------------------
    for source in sources:
        source_parts = parts_by_source_id.get(source.unit_id)
        if not source_parts:
            raise ValueError(f"{source.unit_id}: Source Unit has no Retrieval Units")

        ordered = sorted(source_parts, key=lambda p: p.char_start)

        if ordered[0].char_start != 0:
            raise ValueError(
                f"{source.unit_id}: first Retrieval Unit starts at "
                f"{ordered[0].char_start}, expected 0"
            )

        previous_end = 0
        for part in ordered:
            if part.char_start > previous_end:
                raise ValueError(
                    f"{source.unit_id}: gap before char_start={part.char_start} "
                    f"(previous coverage ends at {previous_end})"
                )
            if part.char_end <= previous_end:
                raise ValueError(
                    f"{source.unit_id}: {part.retrieval_id} does not extend "
                    f"coverage (ends at {part.char_end}, previous ended at {previous_end})"
                )
            previous_end = part.char_end

        if previous_end != len(source.text):
            raise ValueError(
                f"{source.unit_id}: last Retrieval Unit ends at {previous_end}, "
                f"expected {len(source.text)}"
            )
