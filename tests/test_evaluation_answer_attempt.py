"""One answer attempt must preserve question identity and operational failures."""

from copy import deepcopy

import pytest

from knowledge_copilot.evaluation.answer_attempt import execute_answer_task


def plan() -> dict:
    return {
        "plan_fingerprint": "frozen-plan",
        "retrieval": {
            "strategy": "a",
            "path": "reranked",
            "doc_id": None,
            "source_language": None,
            "publisher": None,
        },
        "generation": {"max_output_tokens": 2048},
    }


def task() -> dict:
    return {
        "split": "development",
        "question": {
            "id": "dev-004",
            "question": "What can the factsheet support?",
            "language": "en",
            "category": "ambiguous",
            "expected_behavior": "partial_answer",
            "required_facts": [{"id": "f1"}, {"id": "f2"}],
        },
    }


def result() -> dict:
    return {
        "question": "What can the factsheet support?",
        "language": "en",
        "answer": {"status": "partial", "claims": [{"text": "Supported fact"}]},
        "generation": {"response_id": "resp-one", "response_model": "gpt-6-luna"},
        "retrieval": {"strategy": "a", "path": "reranked"},
    }


def clock(*values):
    ticks = iter(values)
    return lambda: next(ticks)


def test_success_calls_answer_once_with_exact_frozen_settings():
    calls = []
    generated = result()

    def answer(question, **kwargs):
        calls.append((question, kwargs))
        return generated

    record = execute_answer_task(task(), plan(), answer=answer, clock=clock(1, 1.125))

    assert calls == [
        (
            "What can the factsheet support?",
            {
                "language": "en",
                "strategy": "a",
                "retrieval_path": "reranked",
                "doc_id": None,
                "source_language": None,
                "publisher": None,
                "max_output_tokens": 2048,
            },
        )
    ]
    assert record["schema_version"] == "answer-attempt.v1"
    assert record["plan_fingerprint"] == "frozen-plan"
    assert record["question_id"] == "dev-004"
    assert record["split"] == "development"
    assert record["category"] == "ambiguous"
    assert record["expected_behavior"] == "partial_answer"
    assert record["required_fact_ids"] == ["f1", "f2"]
    assert record["status"] == "completed"
    assert record["result"] == generated
    assert record["error"] is None
    assert record["elapsed_ms"] == pytest.approx(125)


def test_provider_failure_is_recorded_once_and_never_becomes_abstention():
    calls = []

    def fail(question, **kwargs):
        calls.append(question)
        raise RuntimeError("Provider unavailable")

    record = execute_answer_task(task(), plan(), answer=fail, clock=clock(2, 2.075))

    assert calls == ["What can the factsheet support?"]
    assert record["status"] == "operational_failure"
    assert record["result"] is None
    assert record["error"] == {
        "class": "RuntimeError",
        "message": "Provider unavailable",
    }
    assert record["elapsed_ms"] == pytest.approx(75)


def test_result_for_another_question_is_a_failure_not_a_valid_answer():
    other = result()
    other["question"] = "A different question?"

    record = execute_answer_task(
        task(), plan(), answer=lambda *_args, **_kwargs: other, clock=clock(0, 0.1)
    )

    assert record["status"] == "operational_failure"
    assert record["result"] is None
    assert record["error"]["class"] == "ValueError"


def test_record_does_not_alias_or_modify_inputs_or_returned_result():
    frozen_task = task()
    frozen_plan = plan()
    generated = result()
    before = deepcopy((frozen_task, frozen_plan, generated))

    record = execute_answer_task(
        frozen_task,
        frozen_plan,
        answer=lambda *_args, **_kwargs: generated,
        clock=clock(0, 0.2),
    )
    record["result"]["answer"]["claims"][0]["text"] = "changed"
    record["required_fact_ids"].append("f3")

    assert (frozen_task, frozen_plan, generated) == before
