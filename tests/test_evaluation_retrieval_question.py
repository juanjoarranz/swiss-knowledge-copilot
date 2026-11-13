"""Check integration of annotated facts, retrieval ranks and metrics."""

import pytest

from knowledge_copilot.evaluation.retrieval_question import evaluate_retrieval_question
from knowledge_copilot.retrieval.fragmentation import RetrievalUnit


def unit(source_id, locator, text):
    doc_id = locator.split("#")[0]
    return RetrievalUnit(
        retrieval_id=f"{source_id}|test",
        source_unit_id=source_id,
        locator=locator,
        doc_id=doc_id,
        language="en",
        text=text,
        char_start=0,
        char_end=len(text),
    )


def fact(fact_id, source_id, locator, quote):
    return {
        "id": fact_id,
        "text": "Synthetic fact",
        "evidence": [{
            "source_unit_id": source_id,
            "locator": locator,
            "char_start": 0,
            "char_end": len(quote),
            "quote": quote,
        }],
    }


def question(facts, category="answerable"):
    return {
        "id": "synthetic-1",
        "language": "en",
        "category": category,
        "required_facts": facts,
    }


def test_locator_hit_without_fact_hit_then_evidence_in_second_position():
    q = question([fact("f1", "doc.en#section", "doc#section", "proof")])
    units = [
        unit("doc.en#section", "doc#section", "other"),
        unit("doc.en#section", "doc#section", "proof"),
    ]
    assert evaluate_retrieval_question(q, units) == {
        "id": "synthetic-1",
        "language": "en",
        "category": "answerable",
        "locator_ranks": {"doc#section": 1},
        "fact_ranks": {"f1": 2},
        "metrics": {
            "locator_recall": 1.0,
            "fact_recall": 1.0,
            "fact_full_hit": True,
            "locator_reciprocal_rank": 1.0,
        },
    }


def test_multi_document_fact_missing_and_cutoff():
    q = question([
        fact("f1", "a.en#x", "a#x", "alpha"),
        fact("f2", "b.en#y", "b#y", "beta"),
    ], category="multi-document")
    units = [unit("a.en#x", "a#x", "alpha"), unit("b.en#y", "b#y", "beta")]
    result = evaluate_retrieval_question(q, units, k=1)
    assert result["locator_ranks"] == {"a#x": 1, "b#y": None}
    assert result["fact_ranks"] == {"f1": 1, "f2": None}
    assert result["metrics"]["fact_recall"] == 0.5
    assert result["metrics"]["fact_full_hit"] is False


def test_multiple_spans_same_locator_are_deduplicated():
    first = fact("f1", "doc.en#section", "doc#section", "proof")
    first["evidence"].append({**first["evidence"][0], "source_unit_id": "doc.fr#section"})
    second = fact("f2", "doc.en#section", "doc#section", "proof")
    result = evaluate_retrieval_question(question([first, second]), [])
    assert result["locator_ranks"] == {"doc#section": None}
    assert result["fact_ranks"] == {"f1": None, "f2": None}


def test_question_without_required_facts_has_undefined_metrics():
    result = evaluate_retrieval_question(question([], category="unsupported"), [])
    assert result["locator_ranks"] == {}
    assert result["fact_ranks"] == {}
    assert all(value is None for value in result["metrics"].values())


@pytest.mark.parametrize("invalid_k", [True, 0, -1, 1.5])
def test_invalid_cutoff_is_rejected(invalid_k):
    with pytest.raises(ValueError):
        evaluate_retrieval_question(question([]), [], k=invalid_k)
