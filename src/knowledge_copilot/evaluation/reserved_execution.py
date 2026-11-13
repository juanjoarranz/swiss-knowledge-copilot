from copy import deepcopy

from knowledge_copilot.utils.fingerprint import canonical_sha256


def run_reserved_evaluation_plan(
    plan: dict, prepared_inputs: dict, execute_run
) -> dict:
    """Execute each declared reserved run once and preserve plan order.

    Args:
            plan: Reserved plan with a fingerprint and ordered ``unique_runs``.
            prepared_inputs: Twenty reserved questions, their cached query vectors,
                    and the matching plan and Golden Set fingerprints.
            execute_run: Callable receiving ``run``, ``questions`` and
                    ``query_vectors`` as keyword arguments and returning a batch report.

    Returns:
            The split, input fingerprints, run count and ordered ``run_results``.
            Each result retains the run metadata and its report under ``batch_result``.

    Raises:
            ValueError: If the split, plan binding, question count, vector coverage,
                    declared runs or callback are invalid.

    Notes:
            Every callback receives independent deep copies of the run, questions
            and vectors. Callback failures propagate without retries. No retrieval
            resources are loaded here, and no cross-invocation execution lock is kept.
    """
    if not isinstance(plan, dict) or plan.get("split") != "reserved":
        raise ValueError("Reserved evaluation requires a plan with split 'reserved'.")
    if (
        not isinstance(prepared_inputs, dict)
        or prepared_inputs.get("split") != "reserved"
    ):
        raise ValueError("Reserved evaluation requires inputs with split 'reserved'.")
    plan_fingerprint = plan.get("plan_fingerprint")
    if (
        not plan_fingerprint
        or prepared_inputs.get("plan_fingerprint") != plan_fingerprint
    ):
        raise ValueError("Prepared inputs must match the plan fingerprint.")

    fingerprint_payload = {
        key: deepcopy(value) for key, value in plan.items() if key != "plan_fingerprint"
    }
    computed_fingerprint = canonical_sha256(fingerprint_payload)
    if computed_fingerprint != plan_fingerprint:
        raise ValueError("Plan fingerprint does not match the declared plan content.")

    questions = prepared_inputs.get("questions")
    if (
        not isinstance(questions, list)
        or len(questions) != 20
        or prepared_inputs.get("question_count") != 20
        or plan.get("question_count") != 20
    ):
        raise ValueError("Reserved evaluation requires exactly 20 questions.")
    if any(
        not isinstance(question, dict)
        or not isinstance(question.get("id"), str)
        or not question["id"]
        for question in questions
    ):
        raise ValueError("Reserved questions must have nonempty string IDs.")
    question_ids = {question["id"] for question in questions}
    if len(question_ids) != 20:
        raise ValueError("Reserved questions must have unique IDs.")
    query_vectors = prepared_inputs.get("query_vectors")
    if (
        prepared_inputs.get("missing_question_ids")
        or not isinstance(query_vectors, dict)
        or set(query_vectors) != question_ids
        or any(query_vectors[question_id] is None for question_id in question_ids)
    ):
        raise ValueError("Reserved evaluation requires vectors for every question ID.")
    golden_set_fingerprint = prepared_inputs.get("golden_set_fingerprint")
    if not golden_set_fingerprint:
        raise ValueError("Prepared inputs must provide the Golden Set fingerprint.")

    runs = plan.get("unique_runs")
    if (
        not isinstance(runs, list)
        or not runs
        or len(runs) != plan.get("unique_run_count")
        or any(
            not isinstance(run, dict)
            or not isinstance(run.get("run_id"), str)
            or not run["run_id"]
            for run in runs
        )
    ):
        raise ValueError("The plan must declare its ordered unique runs and count.")
    if len({run["run_id"] for run in runs}) != len(runs):
        raise ValueError("The plan must not repeat a run ID.")
    if not callable(execute_run):
        raise ValueError("execute_run must be callable.")  # noqa: TRY004

    run_results = []
    for run in runs:
        batch_result = execute_run(
            run=deepcopy(run),
            questions=deepcopy(questions),
            query_vectors=deepcopy(query_vectors),
        )
        run_results.append({**deepcopy(run), "batch_result": batch_result})

    return {
        "split": "reserved",
        "plan_fingerprint": plan_fingerprint,
        "golden_set_fingerprint": golden_set_fingerprint,
        "run_count": len(run_results),
        "run_results": run_results,
    }
