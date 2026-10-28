from knowledge_copilot.corpus.schema import SourceUnit
from knowledge_copilot.utils.validations import (
    validate_dict_fields,
    validate_int_notboolean_notnegative,
    validate_non_duplicate_value,
    validate_nonempty_list,
    validate_nonempty_string,
)

REQUIRED_FACT_FIELDS = (
    "id",
    "text",
    "evidence",
)

REQUIRED_EVIDENCE_SPAN_FIELDS = (
    "source_unit_id",
    "locator",
    "char_start",
    "char_end",
    "quote",
)


def validate_fact_evidence(
    facts: list[dict],
    sources_by_id: dict[str, SourceUnit],
) -> None:
    """Validate the structure and the evidence spans of a list of facts.

    Each fact must provide an ``id``, a ``text`` and a non-empty list of
    ``evidence`` spans. Every evidence span must reference a known source unit
    and its ``locator``, ``char_start``, ``char_end`` and ``quote`` values must
    be consistent with the referenced source unit.

    Args:
        facts: The list of fact dictionaries to validate.
        sources_by_id: Mapping of source unit ids to their ``SourceUnit``,
            used to resolve and cross-check the evidence spans.

    Raises:
        ValueError: If ``facts`` is not a list, or if any fact or evidence
            span is malformed or inconsistent with the source units.
    """
    if not isinstance(facts, list):
        raise ValueError(  # noqa: TRY004
            f"Invalid 'facts' value: expected a list of fact dictionaries, got {facts!r}."
        )

    fact_ids = set()
    for fact in facts:
        validate_dict_fields(fact, REQUIRED_FACT_FIELDS, "fact")

        # validate fact id
        fact_id = fact["id"]
        validate_nonempty_string(fact_id, "fact['id'] must be a non-empty string")
        validate_non_duplicate_value(fact_id, fact_ids, "fact id")

        # validadte fact text
        validate_nonempty_string(
            fact["text"], "fact['text'] must be a non-empty string"
        )

        # validate fact evidence
        evidence = fact["evidence"]
        validate_nonempty_list(
            evidence,
            f"Invalid 'evidence' value for fact {fact_id!r}: expected a non-empty "
            f"list of evidence spans, got {evidence!r}.",
        )
        for span in evidence:
            validate_dict_fields(span, REQUIRED_EVIDENCE_SPAN_FIELDS, "span evidence")

            source_unit_id = span["source_unit_id"]
            validate_nonempty_string(
                source_unit_id,
                f"Invalid 'source_unit_id' value for fact {fact['id']} span evidence: expected a "
                f"non-empty string, got {source_unit_id!r}.",
            )

            locator = span["locator"]
            validate_nonempty_string(
                locator,
                f"Invalid 'locator' value for fact {fact['id']} span evidence: expected a "
                f"non-empty string, got {locator!r}.",
            )
            if source_unit_id not in sources_by_id:
                raise ValueError(
                    f"Unknown source unit {source_unit_id!r} for fact {fact_id!r} "
                    f"evidence span: expected one of the provided source units."
                )

            source = sources_by_id[source_unit_id]
            source_unit_id_in_source = getattr(source, "unit_id", None)
            if source_unit_id_in_source != source_unit_id:
                raise ValueError(
                    f"Invalid 'sources_by_id' mapping for fact {fact_id!r} span evidence: "
                    f"expected the entry {source_unit_id!r} to hold the Source Unit "
                    f"{source_unit_id!r}, got {source_unit_id_in_source!r}."
                )
            if locator != source.locator:
                raise ValueError(
                    f"Invalid 'locator' value for fact {fact_id!r} span evidence: "
                    f"expected {source.locator!r} to match source unit "
                    f"{source_unit_id!r}, got {locator!r}."
                )

            char_start = span["char_start"]
            validate_int_notboolean_notnegative(
                char_start,
                f"Invalid 'char_start' value for fact {fact_id!r} span evidence: "
                f"expected a non-negative integer (booleans excluded), got {char_start!r}.",
            )

            char_end = span["char_end"]
            validate_int_notboolean_notnegative(
                char_end,
                f"Invalid 'char_end' value for fact {fact['id']} span evidence: "
                f"expected a non-negative integer (booleans excluded), got {char_end!r}.",
            )

            if not (0 <= char_start < char_end <= len(source.text)):
                raise ValueError(
                    f"Invalid character span for fact {fact_id!r} span evidence: expected "
                    f"0 <= char_start < char_end <= {len(source.text)} for source unit "
                    f"{source_unit_id!r}, got char_start={char_start!r} and char_end={char_end!r}."
                )

            quote = span["quote"]
            validate_nonempty_string(
                quote,
                f"Invalid 'quote' value for fact {fact['id']} span evidence: expected a "
                f"non-empty string, got {quote!r}.",
            )
            if not quote == source.text[char_start:char_end]:
                raise ValueError(
                    f"Invalid 'quote' value for fact {fact_id!r} span evidence: "
                    f"expected the quote to match source unit {source_unit_id!r} "
                    f"text from char_start={char_start!r} to char_end={char_end!r}, "
                    f"got {quote!r}."
                )
