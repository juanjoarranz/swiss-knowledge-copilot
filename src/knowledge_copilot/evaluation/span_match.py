"""Match retrieved passages against annotated Evidence Spans."""

from knowledge_copilot.retrieval.fragmentation import RetrievalUnit


def retrieval_unit_contains_span(unit: RetrievalUnit, span: dict) -> bool:
    """Return whether the unit contains the complete annotated span.

    Args:
        unit: The Retrieval Unit to inspect.
        span: The annotated Evidence Span to look for.

    Returns:
        ``True`` when the span belongs to the same Source Unit, is fully
        contained in the unit interval, and its quote matches the unit text
        at the local offsets. ``False`` otherwise.
    """

    # 1. The unit and the Evidence Span must belong to the same Source Unit.
    if unit.source_unit_id != span["source_unit_id"]:
        return False

    # 2. The unit must contain the complete span interval. Both intervals use Source Unit character offsets, with an exclusive end.
    if not unit.char_start <= span["char_start"] <= span["char_end"] <= unit.char_end:
        return False

    # 3. The unit text at the local offsets must match the annotated quote.
    local_start = span["char_start"] - unit.char_start
    local_end = span["char_end"] - unit.char_start
    unit_target_text = unit.text[local_start:local_end]

    return unit_target_text == span["quote"]
