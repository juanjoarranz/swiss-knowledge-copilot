from knowledge_copilot.utils.validations import validate_int_notboolean


def evidence_key(unit_id: str) -> str:
    """Remove the language suffix from a retrieval unit ID to identify evidence.

    Args:
        unit_id: Retrieval unit ID in ``doc_id.language#locator`` format,
            with language set to ``en`` or ``fr``.

    Returns:
        The language-independent evidence key in ``doc_id#locator`` format.

    Raises:
        ValueError: If the ID has an empty document ID or Locator, an unsupported
            language, or does not contain exactly one ``#`` separator.
    """
    doc, separator, locator = unit_id.partition("#")

    if not separator or not locator or "#" in locator:
        raise ValueError(f"Invalid retrieval unit ID: {unit_id}")

    doc_id, _, language = doc.rpartition(".")

    if not doc_id or language not in {"en", "fr"}:
        raise ValueError(f"Invalid retrieval unit ID: {unit_id}")

    return f"{doc_id}#{locator}"


def expected_unit_ranks(
    retrieved_ids: list[str],
    expected_evidence: list[str],
) -> dict[str, int | None]:
    """Find each expected evidence key's first rank in the top five unit IDs.

    Args:
        retrieved_ids: Retrieval unit IDs ordered from highest to lowest rank.
        expected_evidence: Language-independent evidence keys to find.

    Returns:
        A mapping from each expected evidence key to its first one-based rank,
        or ``None`` if absent from the top five retrieved IDs. Language variants
        of the same evidence key count as a single match.

    Raises:
        ValueError: If any of the inspected retrieval unit IDs is invalid.
    """

    ranks: dict[str, int | None] = {evidence: None for evidence in expected_evidence}

    for position, unit_id in enumerate(retrieved_ids[:5], start=1):
        key = evidence_key(unit_id)

        if key in ranks and ranks[key] is None:
            ranks[key] = position

    return ranks


def retrieval_metrics(
    ranks: dict[str, int | None],
) -> dict[str, bool | float | None]:
    """Compute retrieval quality metrics from expected evidence ranks.

    Args:
        ranks: Expected evidence keys mapped to positive one-based ranks,
            or ``None`` for evidence that was not retrieved.

    Returns:
        ``full_hit`` indicates whether all expected evidence was found;
        ``unit_recall`` is the fraction found; ``reciprocal_rank`` is the
        reciprocal of the best matching rank, or 0.0 when no evidence was found.
        All three values are ``None`` when there is no expected evidence.
    """
    if not ranks:
        return {
            "full_hit": None,
            "unit_recall": None,
            "reciprocal_rank": None,
        }

    found_ranks = [rank for rank in ranks.values() if rank is not None]
    found_count = len(found_ranks)
    expected_count = len(ranks)

    return {
        "full_hit": found_count == expected_count,
        "unit_recall": found_count / expected_count,
        "reciprocal_rank": 1 / min(found_ranks) if found_ranks else 0.0,
    }


def aggregate_retrieval(results: list[dict]) -> dict:
    """Average retrieval metrics for answerable and multi-document questions.

    Args:
        results: Question results containing ``category`` and, for eligible
            questions, ``metrics`` with numeric ``unit_recall`` and
            ``reciprocal_rank`` values plus a boolean ``full_hit`` value.
            Metrics are expected to have been computed from the top five hits.

    Returns:
        The eligible ``question_count``, mean ``recall_at_5``,
        ``full_hit_rate_at_5``, and ``mrr_at_5``. When no questions are eligible,
        the count is zero and the three aggregate metrics are ``None``.
    """
    selected = [
        result
        for result in results
        if result["category"] in {"answerable", "multi-document"}
    ]

    if not selected:
        return {
            "question_count": 0,
            "recall_at_5": None,
            "full_hit_rate_at_5": None,
            "mrr_at_5": None,
        }

    metrics = [result["metrics"] for result in selected]

    return {
        "question_count": len(selected),
        "recall_at_5": sum(m["unit_recall"] for m in metrics) / len(metrics),
        "full_hit_rate_at_5": sum(1 for m in metrics if m["full_hit"] is True)
        / len(metrics),
        "mrr_at_5": sum(m["reciprocal_rank"] for m in metrics) / len(metrics),
    }


def aggregate_abstention(results: list[dict]) -> dict:
    """Compute abstention counts, precision, and recall across question results.

    Ambiguous, unsupported, and out-of-domain questions are positive cases
    where abstention is expected; all other categories are negative cases.

    Args:
        results: Question results containing ``category`` and a boolean
            ``abstained`` value.

    Returns:
        ``true_positives``, ``false_negatives``, ``false_positives``, and
        ``true_negatives`` counts, plus abstention ``precision`` and ``recall``.
        Each metric is ``None`` when its denominator is zero.
    """
    true_positives = 0
    false_negatives = 0
    false_positives = 0
    true_negatives = 0

    for result in results:
        is_positive = result["category"] in {
            "ambiguous",
            "unsupported",
            "out-of-domain",
        }
        abstained = result["abstained"]

        if is_positive and abstained:
            true_positives += 1
        elif is_positive and not abstained:
            false_negatives += 1
        elif not is_positive and abstained:
            false_positives += 1
        else:
            true_negatives += 1

    precision_denominator = true_positives + false_positives
    recall_denominator = true_positives + false_negatives

    return {
        "true_positives": true_positives,
        "false_negatives": false_negatives,
        "false_positives": false_positives,
        "true_negatives": true_negatives,
        "precision": (
            true_positives / precision_denominator if precision_denominator else None
        ),
        "recall": true_positives / recall_denominator if recall_denominator else None,
    }


def expected_locator_ranks(
    hits: list[dict],
    expected_evidence: list[str],
    *,
    k: int = 5,
) -> dict[str, int | None]:
    """Return the first one-based rank of each expected Locator in the top k hits.

    Args:
        hits: Ranked retrieval hits, each containing a ``locator`` key.
        expected_evidence: Expected Locators to find in the retrieval hits.
        k: Number of leading hits to inspect; must be a positive integer.

    Returns:
        A mapping from each expected Locator to its first rank, or ``None``
        if it is not found among the leading k hits.

    Raises:
        ValueError: If k is not a positive integer or is a boolean.
    """

    # Validate that k is an integer, excluding booleans, and greater than zero.
    validate_int_notboolean(k)

    if k <= 0:
        raise ValueError("k must be an integer greater than 0.")

    # Initialize each expected Locator with None.
    expected_locator = {locator: None for locator in expected_evidence}

    # Iterate over the leading k hits using one-based ranks.
    for rank, hit in enumerate(hits[:k], start=1):
        locator = hit["locator"]
        if locator in expected_locator and expected_locator[locator] is None:
            expected_locator[locator] = rank

    return expected_locator
