def summarize_answer_citations(records: list[dict]) -> dict:
    """Summarize citation precision and completeness across reviewed answers.

    Args:
            records: Reviewed records with ``attempt_status`` and a ``review``
                    containing ``claims``. Each claim has boolean ``cited``, ``usable``,
                    and ``entailed`` verdicts.

    Returns:
            A dictionary with ``citation_precision`` (entailed claims / cited claims)
            and ``citation_completeness`` (usable citations / all delivered claims).
            Each metric contains ``numerator``, ``denominator``, and ``rate``; the
            rate is None when its denominator is zero. Only completed attempts
            contribute, regardless of category. Every reviewed claim counts once,
            even when multiple claims share a ``claim_index``. Operational failures
            and answers without claims contribute zero to all counts.
    """
    entailed_claim_count = 0
    cited_claim_count = 0
    usable_claim_count = 0
    delivered_claim_count = 0

    for record in records:
        # Operational failures do not contribute claims to either metric.
        if record["attempt_status"] != "completed":
            continue

        # Count each reviewed entry, not distinct claim indices.
        for claim in record["review"]["claims"]:
            delivered_claim_count += 1

            if claim["cited"] is True:
                cited_claim_count += 1

            if claim["usable"] is True:
                usable_claim_count += 1

            if claim["entailed"] is True:
                entailed_claim_count += 1

    # Precision concerns cited claims; completeness concerns all delivered claims.
    return {
        "citation_precision": {
            "numerator": entailed_claim_count,
            "denominator": cited_claim_count,
            "rate": (
                entailed_claim_count / cited_claim_count if cited_claim_count else None
            ),
        },
        "citation_completeness": {
            "numerator": usable_claim_count,
            "denominator": delivered_claim_count,
            "rate": (
                usable_claim_count / delivered_claim_count
                if delivered_claim_count
                else None
            ),
        },
    }
