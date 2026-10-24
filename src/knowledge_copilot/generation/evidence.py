from knowledge_copilot.corpus.schema import SourceUnit
from knowledge_copilot.utils.validations import (
    validate_int_notboolean,
    validate_nonempty_string,
)


def build_cited_passages(selected, sources_by_id: dict[str, SourceUnit]) -> list[dict]:
    """Build cited passages linking retrieval units to their citable sources.

    Validates each retrieval unit against its SourceUnit and returns citation
    records whose metadata comes exclusively from the SourceUnit object.
    Citation ids are assigned as S1, S2, ... in the received order.

    Args:
        selected: List of retrieval-unit records, in order (the
            `select_context(...)["selected"]` output).
        sources_by_id: Mapping from Source Unit id to its SourceUnit object.

    Returns:
        A list of new citation dicts, one per retrieval unit, each carrying
        the validated retrieval fields plus the source identity, public
        reference, versioning, and file/page metadata.

    Raises:
        ValueError: If a retrieval_id is empty, wrongly typed, or duplicated;
            if the referenced source does not exist; if the dictionary key does
            not match the found SourceUnit.unit_id; if the candidate's doc_id,
            language, or locator do not match the source; if the offsets are
            not valid integers (excluding booleans) or violate
            `0 <= char_start < char_end <= len(source.text)`; if the text is
            empty or whitespace-only; or if the text does not exactly match
            `source.text[char_start:char_end]`.
    """

    # 1) Reject with `ValueError` any of the following cases:
    # -------------------------------------------------------
    retrieval_ids = set()
    citations: list[dict] = []
    for index, retrieval_unit in enumerate(selected, start=1):
        # `retrieval_id` empty, wrongly typed, or duplicated.
        retrieval_id = retrieval_unit.get("retrieval_id")
        validate_nonempty_string(retrieval_id)
        if retrieval_id in retrieval_ids:
            raise ValueError(f"Duplicate retrieval_id: {retrieval_id!r}")
        retrieval_ids.add(retrieval_id)

        # The source referenced by `source_unit_id` does not exist.
        source_unit_id = retrieval_unit.get("source_unit_id")
        source = sources_by_id.get(source_unit_id)
        if source is None:
            raise ValueError(f"Unknown source_unit_id {source_unit_id!r}")

        # The dictionary key does not match the `unit_id` of the found object.
        if source.unit_id != source_unit_id:
            raise ValueError(
                f"Dictionary key {source_unit_id!r} does not match "
                f"SourceUnit.unit_id {source.unit_id!r}"
            )

        # The candidate's `doc_id`, `language`, or `locator` do not match the source.
        for key in ("doc_id", "language", "locator"):
            value = retrieval_unit.get(key)
            source_value = getattr(source, key)  # equivalent to source.doc_id

            if source_value != value:
                raise ValueError(
                    f"Candidate {key} {value!r} does not match "
                    f"SourceUnit.{key} {source_value!r} "
                    f"(retrieval_id {retrieval_id!r})"
                )

        # Offsets are not valid integers —booleans excluded— or violate `0 <= char_start < char_end <= len(source.text)`.
        char_start = retrieval_unit.get("char_start")
        char_end = retrieval_unit.get("char_end")
        validate_int_notboolean(char_start)
        validate_int_notboolean(char_end)
        if not 0 <= char_start < char_end <= len(source.text):
            raise ValueError(
                f"Invalid offsets for retrieval_id {retrieval_id!r}: "
                f"expected 0 <= char_start < char_end <= {len(source.text)}, "
                f"got char_start={char_start!r}, char_end={char_end!r}"
            )

        # The text is empty or contains only whitespace.
        validate_nonempty_string(retrieval_unit.get("text"))

        # It is not enough to check that the text appears somewhere in the source.
        if retrieval_unit["text"] != source.text[char_start:char_end]:
            raise ValueError(
                f"Text does not match source.text[{char_start}:{char_end}] "
                f"for retrieval_id {retrieval_id!r} "
                f"(source_unit_id {source_unit_id!r})"
            )

        # 2) Build citation
        # --------------------------------
        citations.append(
            {
                "citation_id": f"S{index}",
                # from the retrieval unit (candidate)
                "retrieval_id": retrieval_id,
                "source_unit_id": source_unit_id,
                "text": retrieval_unit["text"],
                "char_start": char_start,
                "char_end": char_end,
                # from the source
                "doc_id": source.doc_id,
                "language": source.language,
                "locator": source.locator,
                # public reference
                "title": source.title,
                "publisher": source.publisher,
                "canonical_url": source.canonical_url,
                "authority": source.authority,
                # versioning
                "fetch_date": source.fetch_date,
                "source_version": source.source_version,
                "source_date_kind": source.source_date_kind,
                "source_date_value": source.source_date_value,
                "source_date_precision": source.source_date_precision,
                # files and pages
                "raw_file": source.raw_file,
                "raw_sha256": source.raw_sha256,
                "source_format": source.source_format,
                "pdf_page_start": source.pdf_page_start,
                "pdf_page_end": source.pdf_page_end,
            }
        )

    return citations
