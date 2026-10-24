from knowledge_copilot.utils.validations import validate_int_notboolean_notnegative


def _redundant_candidate(selected, candidate) -> bool:
    """Check whether selected intervals fully cover the candidate's interval.

    Coverage uses the union of half-open character intervals belonging to
    the same Source Unit, including its language variant.

    Args:
        selected: Previously accepted candidate records.
        candidate: Record with source_unit_id, char_start, and char_end.

    Returns:
        True if the candidate's interval is fully covered; otherwise False.
    """
    target_source_unit_id = candidate["source_unit_id"]
    sorted_selected_targets = sorted(
        (item for item in selected if item["source_unit_id"] == target_source_unit_id),
        key=lambda item: item["char_start"],
    )

    covered_until = candidate["char_start"]
    candidate_end = candidate["char_end"]

    for item in sorted_selected_targets:
        if item["char_start"] > covered_until:
            return False

        covered_until = max(covered_until, item["char_end"])

        if covered_until >= candidate_end:
            return True

    return covered_until >= candidate_end


def select_context(
    candidates, *, count_tokens, max_passages=8, max_source_tokens=6000
) -> dict:
    """Select complete retrieval units within passage and source-token limits.

    Process candidates in their supplied ranking order without truncating text
    or modifying the original records. Exclude candidates in this precedence:
    empty text, redundant coverage, passage limit, then token budget. Continue
    examining candidates after every exclusion. Selection does not determine
    whether the evidence supports an answer.

    Args:
        candidates: Ordered records containing retrieval_id, source_unit_id,
            text, char_start, and char_end. Character intervals are half-open.
        count_tokens: Callable that returns the token count of supplied text.
        max_passages: Maximum number of accepted passages. Defaults to 8.
        max_source_tokens: Maximum total tokens in accepted source texts.
            Defaults to 6000. Partial overlaps count their full text tokens.

    Returns:
        A dictionary with selected records in their original order, excluded
        records containing only retrieval_id and reason, and source_tokens
        containing the total token count of accepted texts.

    Raises:
        ValueError: If either limit is not a nonnegative integer or is a boolean.
    """
    # Validate both limits as nonnegative integers, excluding booleans.
    for value in (max_passages, max_source_tokens):
        validate_int_notboolean_notnegative(value)

    # Process candidates in the supplied order.
    selected = []
    excluded = []
    consumed_tokens = 0
    for candidate in candidates:
        # Exclude empty or whitespace-only text with `empty_text`.
        text = candidate.get("text")
        retrieval_id = candidate.get("retrieval_id")

        if text is None or text.strip() == "":
            excluded.append(
                {
                    "retrieval_id": retrieval_id,
                    "reason": "empty_text",
                }
            )
            continue

        # Exclude intervals fully covered by selected units of the same source.
        if _redundant_candidate(selected, candidate):
            excluded.append(
                {
                    "retrieval_id": retrieval_id,
                    "reason": "redundant",
                }
            )
            continue

        # Record `passage_limit` if the passage limit has been reached.
        if len(selected) >= max_passages:
            excluded.append(
                {
                    "retrieval_id": retrieval_id,
                    "reason": "passage_limit",
                }
            )
            continue

        # Count the complete text; record `token_budget` if it exceeds the budget.
        candidate_tokens = count_tokens(text)
        if consumed_tokens + candidate_tokens > max_source_tokens:
            excluded.append(
                {
                    "retrieval_id": retrieval_id,
                    "reason": "token_budget",
                }
            )
            continue

        selected.append(candidate)
        consumed_tokens += candidate_tokens

    return {
        "excluded": excluded,
        "selected": selected,
        "source_tokens": consumed_tokens,
    }
