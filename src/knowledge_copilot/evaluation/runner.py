from knowledge_copilot.evaluation.metrics import (
    aggregate_abstention,
    aggregate_retrieval,
    expected_unit_ranks,
    retrieval_metrics,
)
from knowledge_copilot.retrieval.bm25 import BM25Index


def evaluate_question(question: dict, index: BM25Index) -> dict:
    """Evaluate retrieval for one seed question against the BM25 index."""
    result = index.search(question["question"])

    top_5 = [unit_id for unit_id, _score in result.hits]

    ranks = expected_unit_ranks(
        retrieved_ids=top_5,
        expected_evidence=question["expected_evidence"],
    )

    return {
        "id": question["id"],
        "question": question["question"],
        "language": question["language"],
        "category": question["category"],
        "expected_behavior": question["expected_behavior"],
        "top_5": top_5,
        "expected_unit_ranks": ranks,
        "abstained": result.status == "no evidence",
        "metrics": retrieval_metrics(ranks),
    }


def evaluate_seed(seed: dict, index: BM25Index) -> dict:
    """Evaluate every seed question against the BM25 index."""
    results = [evaluate_question(question, index) for question in seed["questions"]]

    return {
        "seed_version": seed["version"],
        "top_k": 5,
        "results": results,
        "summary": {
            "retrieval": aggregate_retrieval(results),
            "abstention": aggregate_abstention(results),
        },
    }
