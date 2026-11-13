"""The answer-evaluation CLI checks frozen inputs before any paid execution."""

import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from knowledge_copilot.evaluation.answer_plan import build_answer_evaluation_plan

ROOT = Path(__file__).resolve().parents[1]


def selection() -> dict:
    return {
        "schema_version": "development-retrieval-selection.v1",
        "selection_scope": "development-only",
        "reserved_status": "locked-unseen",
        "selection_fingerprint": "approved-selection",
        "selected_experiment_id": "development.a.reranked",
        "selected_configuration": {
            "strategy": "a", "retrieval_path": "reranked", "metric_top_k": 5,
            "branch_k": 20, "rrf_rank_constant": 60,
        },
    }


def golden_set() -> dict:
    def question(question_id):
        return {
            "id": question_id, "question": f"Question {question_id}?",
            "language": "en", "category": "answerable",
            "expected_behavior": "answer_with_citations", "required_facts": [],
        }

    return {
        "version": 1,
        "development": [question(f"seed-{i:03d}") for i in range(1, 21)]
        + [question(f"dev-{i:03d}") for i in range(1, 11)],
        "reserved": [question(f"reserved-{i:03d}") for i in range(1, 21)],
    }


def freeze_manifest() -> dict:
    return {
        "schema_version": "golden-set-freeze.v1",
        "audit": {"dataset_version": 1, "fingerprint": "frozen-golden"},
    }


@pytest.fixture
def app(tmp_path: Path, monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    spec = importlib.util.spec_from_file_location(
        "answer_evaluation_script_under_test", ROOT / "scripts/run_answer_evaluation.py"
    )
    script = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(script)

    results = tmp_path / "data/eval/results"
    results.mkdir(parents=True)
    approved = selection()
    plan = build_answer_evaluation_plan(approved, golden_set(), freeze_manifest())
    (results / "answer-evaluation-plan.v1.json").write_text(
        json.dumps(plan), encoding="utf-8"
    )
    selection_path = results / "development-retrieval-selection.v1.20261109.json"
    selection_path.write_text(json.dumps(approved), encoding="utf-8")
    monkeypatch.setattr(
        script, "load_frozen_golden_set",
        Mock(return_value=(golden_set(), freeze_manifest())),
    )
    return SimpleNamespace(
        script=script, root=tmp_path, results=results,
        selection_path=selection_path, plan=plan,
    )


def progress(plan_fingerprint: str, *, new_attempts: int) -> dict:
    return {
        "schema_version": "answer-batch-progress.v1",
        "plan_fingerprint": plan_fingerprint,
        "status": "paused",
        "recorded_count": new_attempts,
        "new_attempt_count": new_attempts,
        "next_question_id": f"seed-{new_attempts + 1:03d}",
    }


def test_default_check_validates_fifty_tasks_without_calling_answer(app, monkeypatch):
    calls = []

    def fake_batch(tasks, plan, **kwargs):
        calls.append((tasks, plan, kwargs))
        return progress(plan["plan_fingerprint"], new_attempts=0)

    monkeypatch.setattr(app.script, "run_answer_batch", fake_batch)

    assert app.script.main(["--corpus-version", "v1"], root=app.root) == 0

    assert len(calls) == 1
    tasks, plan, options = calls[0]
    assert len(tasks) == 50
    assert [task["question"]["id"] for task in tasks] == plan["question_ids"]
    assert options["max_new_attempts"] == 0
    assert options["output_dir"] == app.results / "answer-evaluation.v1"
    assert options["usage_path"] == app.results / "api-usage.v1.jsonl"
    assert not options["output_dir"].exists()


def test_explicit_execute_passes_bounded_count_and_final_budget_mode(
    app, monkeypatch
):
    calls = []

    def fake_batch(tasks, plan, **kwargs):
        calls.append((tasks, plan, kwargs))
        return progress(plan["plan_fingerprint"], new_attempts=2)

    monkeypatch.setattr(app.script, "run_answer_batch", fake_batch)

    assert app.script.main(
        ["--corpus-version", "v1", "--execute", "--max-new-attempts", "2"],
        root=app.root,
    ) == 0

    assert len(calls) == 1
    _, _, options = calls[0]
    assert options["max_new_attempts"] == 2
    assert options["answer"].keywords["final_evaluation"] is True
    assert options["answer"].keywords["root"] == app.root


def test_v2_check_uses_separate_plan_outputs_and_corpus_binding(app, monkeypatch):
    v2 = build_answer_evaluation_plan(
        selection(), golden_set(), freeze_manifest(),
        corpus_version="v2", corpus_fingerprint="v2-source-fingerprint",
        vector_fingerprint="v2-vector-fingerprint",
    )
    (app.results / "answer-evaluation-plan.v2.json").write_text(
        json.dumps(v2), encoding="utf-8"
    )
    from knowledge_copilot.retrieval import vector_manifest_v2

    monkeypatch.setattr(
        vector_manifest_v2,
        "validate_derived_inputs_v2",
        Mock(return_value={"input_fingerprint": "v2-source-fingerprint"}),
    )
    load_resources = Mock(
        return_value={"input_manifest": {"input_fingerprint": "v2-vector-fingerprint"}}
    )
    monkeypatch.setattr(app.script, "load_answer_resources", load_resources)
    calls = []

    def fake_batch(tasks, plan, **kwargs):
        calls.append((tasks, plan, kwargs))
        return progress(plan["plan_fingerprint"], new_attempts=0)

    monkeypatch.setattr(app.script, "run_answer_batch", fake_batch)

    assert app.script.main([], root=app.root) == 0
    assert calls[0][1] == v2
    assert calls[0][2]["output_dir"] == app.results / "answer-evaluation.v2"
    assert calls[0][2]["answer"].keywords["corpus_version"] == "v2"
    load_resources.assert_called_once_with(app.root, "a", corpus_version="v2")


def test_v2_vector_drift_stops_before_any_answer_attempt(app, monkeypatch):
    v2 = build_answer_evaluation_plan(
        selection(), golden_set(), freeze_manifest(),
        corpus_version="v2", corpus_fingerprint="v2-source-fingerprint",
        vector_fingerprint="approved-vector-fingerprint",
    )
    (app.results / "answer-evaluation-plan.v2.json").write_text(
        json.dumps(v2), encoding="utf-8"
    )
    from knowledge_copilot.retrieval import vector_manifest_v2

    monkeypatch.setattr(
        vector_manifest_v2,
        "validate_derived_inputs_v2",
        Mock(return_value={"input_fingerprint": "v2-source-fingerprint"}),
    )
    monkeypatch.setattr(
        app.script,
        "load_answer_resources",
        Mock(return_value={"input_manifest": {"input_fingerprint": "changed"}}),
    )
    batch = Mock()
    monkeypatch.setattr(app.script, "run_answer_batch", batch)

    with pytest.raises(ValueError, match="vector fingerprint"):
        app.script.main(["--execute", "--max-new-attempts", "1"], root=app.root)
    batch.assert_not_called()


def test_selection_drift_fails_before_batch_execution(app, monkeypatch):
    changed = selection()
    changed["selection_fingerprint"] = "changed-selection"
    app.selection_path.write_text(json.dumps(changed), encoding="utf-8")
    batch = Mock()
    monkeypatch.setattr(app.script, "run_answer_batch", batch)

    with pytest.raises(ValueError, match="plan"):
        app.script.main(
            ["--corpus-version", "v1", "--execute", "--max-new-attempts", "1"],
            root=app.root,
        )

    batch.assert_not_called()


def test_execute_requires_a_positive_explicit_limit(app, monkeypatch):
    batch = Mock()
    monkeypatch.setattr(app.script, "run_answer_batch", batch)

    with pytest.raises(SystemExit):
        app.script.main(["--execute"], root=app.root)
    with pytest.raises(SystemExit):
        app.script.main(
            ["--execute", "--max-new-attempts", "0"], root=app.root
        )

    batch.assert_not_called()


def test_blocked_batch_exits_nonzero_so_a_failure_is_not_reported_as_success(
    app, monkeypatch
):
    blocked = progress(app.plan["plan_fingerprint"], new_attempts=1)
    blocked.update(status="blocked", next_question_id=None)
    monkeypatch.setattr(app.script, "run_answer_batch", Mock(return_value=blocked))

    assert app.script.main(
        ["--corpus-version", "v1", "--execute", "--max-new-attempts", "2"],
        root=app.root,
    ) == 1


@pytest.mark.parametrize(
    "argv",
    [
        ["--acknowledge-recorded-failures"],
        ["--acknowledge-recorded-failures", "--execute", "--max-new-attempts", "1"],
    ],
)
def test_acknowledgement_is_explicit_and_forwarded_without_repeating_failure(
    app, monkeypatch, argv
):
    calls = []

    def fake_batch(tasks, plan, **kwargs):
        calls.append(kwargs)
        state = progress(plan["plan_fingerprint"], new_attempts=1)
        state["next_question_id"] = "seed-002"
        return state

    monkeypatch.setattr(app.script, "run_answer_batch", fake_batch)

    assert app.script.main(["--corpus-version", "v1", *argv], root=app.root) == 0
    assert len(calls) == 1
    assert calls[0]["allow_recorded_failures"] is True
    assert calls[0]["max_new_attempts"] == (1 if "--execute" in argv else 0)


def test_finished_batch_with_recorded_failures_exits_nonzero(app, monkeypatch):
    finished = progress(app.plan["plan_fingerprint"], new_attempts=0)
    finished.update(status="complete_with_failures", recorded_count=50, next_question_id=None)
    monkeypatch.setattr(app.script, "run_answer_batch", Mock(return_value=finished))

    assert app.script.main(
        ["--corpus-version", "v1", "--acknowledge-recorded-failures"],
        root=app.root,
    ) == 1
