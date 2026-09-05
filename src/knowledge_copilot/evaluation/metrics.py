def evidence_key(unit_id: str) -> str:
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

    ranks: dict[str, int | None] = {evidence: None for evidence in expected_evidence}

    for position, unit_id in enumerate(retrieved_ids[:5], start=1):
        key = evidence_key(unit_id)

        if key in ranks and ranks[key] is None:
            ranks[key] = position

    return ranks


def retrieval_metrics(
    ranks: dict[str, int | None],
) -> dict[str, bool | float | None]:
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
