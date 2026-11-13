"""Calculate per-question retrieval metrics from precomputed ranks."""

from knowledge_copilot.utils.validations import validate_int_notboolean_positive


def question_retrieval_metrics(
    locator_ranks: dict[str, int | None], fact_ranks: dict[str, int | None]
) -> dict:
    """Summarize Locator and fact ranks for a single evaluation question.

    The function compares the precomputed ranking positions of the expected
    Locators and facts against the retrieved ones and derives the standard
    retrieval quality indicators used by the evaluation pipeline.

    Args:
        locator_ranks: Mapping of expected Locator identifiers to the rank
            (1-based position) where each one was found in the retrieval
            results. A value of ``None`` means the Locator was not retrieved.
        fact_ranks: Mapping of expected fact identifiers to the rank where each
            fact was found in the retrieval results. A value of ``None`` means
            the fact was not retrieved.

    Returns:
        A dictionary with the following metrics:

        - ``locator_recall``: Fraction of expected Locators that were
          retrieved. ``None`` when no Locators were expected.
        - ``fact_recall``: Fraction of expected facts that were retrieved.
          ``None`` when no facts were expected.
        - ``fact_full_hit``: ``True`` when every expected fact was retrieved,
          ``False`` otherwise. ``None`` when no facts were expected.
        - ``locator_reciprocal_rank``: Reciprocal of the best (lowest) Locator
          rank, ``0`` when Locators were expected but none were found, and
          ``None`` when no Locators were expected.

    Raises:
        ValueError: If a non-``None`` rank is not a positive integer (booleans
            are rejected as well).
    """

    expected_locators = len(locator_ranks.items())
    found_locators = 0
    best_locator = 0
    for ranking in locator_ranks.values():
        if not ranking is None:
            validate_int_notboolean_positive(ranking)
            found_locators += 1
            best_locator = ranking if best_locator == 0 else min(best_locator, ranking)

    expected_facts = len(fact_ranks.items())
    found_facts = 0
    for fact_ranking in fact_ranks.values():
        if fact_ranking is not None:
            validate_int_notboolean_positive(fact_ranking)
            found_facts += 1

    return {
        "locator_recall": (
            None if expected_locators == 0 else found_locators / expected_locators
        ),
        "fact_recall": None if expected_facts == 0 else found_facts / expected_facts,
        "fact_full_hit": (
            None
            if expected_facts == 0
            else (found_facts == expected_facts if expected_facts > 0 else False)
        ),
        "locator_reciprocal_rank": (
            0
            if found_locators == 0 and expected_locators > 0
            else (1 / best_locator if best_locator > 0 else None)
        ),
    }
