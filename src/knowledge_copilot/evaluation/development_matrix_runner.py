"""Run every matched retrieval experiment over the prepared development inputs."""

from copy import deepcopy


def run_development_experiment_matrix(
    matrix: dict,
    prepared_inputs: dict,
    execute_experiment,
) -> dict:
    """Execute the development matrix and return its ordered batch reports.

    The runner validates that both the matrix and the prepared inputs belong to the
    ``development`` split, that no question id is missing from the prepared inputs,
    that exactly 30 questions are prepared, and that the prepared query vectors cover
    the prepared question ids exactly (no missing and no unexpected ids).

    Every experiment of the matrix is then executed against a deep copy of the
    settings, questions and query vectors, so that the caller inputs are never
    mutated by an experiment. The batch report returned by ``execute_experiment`` is
    stored together with the experiment identifier, the retrieval strategy and the
    retrieval path, preserving the order of the experiments in the matrix.

    Args:
        matrix: Development experiment matrix containing the ``split``, the shared
            ``settings`` and the ordered list of ``experiments``.
        prepared_inputs: Prepared development inputs containing the ``split``, the
            ``questions``, the ``query_vectors``, the ``missing_question_ids`` and
            the ``golden_set_fingerprint``.
        execute_experiment: Callable invoked once per experiment with the
            ``experiment``, ``settings``, ``questions`` and ``query_vectors``
            keyword arguments, returning the batch report of that experiment.

    Returns:
        A dictionary with the ``split``, the ``golden_set_fingerprint``, the
        ``experiment_count`` and the ordered ``experiment_reports``.

    Raises:
        ValueError: If the matrix or the prepared inputs are not for the
            ``development`` split, if the prepared inputs have missing question ids,
            if the number of prepared questions is not 30, or if the prepared query
            vectors do not match the prepared question ids exactly.
    """

    # Validations
    if matrix["split"] != "development":
        raise ValueError(
            f"Development matrix requires split 'development', got '{matrix['split']}'."
        )

    if prepared_inputs["split"] != "development":
        raise ValueError(
            f"Development matrix requires prepared inputs with split 'development', "
            f"got '{prepared_inputs['split']}'."
        )

    if prepared_inputs["missing_question_ids"]:
        raise ValueError(
            f"Development matrix requires prepared inputs with no missing question ids, "
            f"got {len(prepared_inputs['missing_question_ids'])}: "
            f"{sorted(prepared_inputs['missing_question_ids'])}."
        )

    if len(prepared_inputs["questions"]) != 30:
        raise ValueError(
            f"Development matrix requires prepared inputs with exactly 30 questions, "
            f"got {len(prepared_inputs['questions'])}."
        )

    # The `query_vectors` keys must match the question ids exactly, with no missing or extra ids.
    query_vectors_ids = {key for key in prepared_inputs["query_vectors"]}
    questions_ids = {question["id"] for question in prepared_inputs["questions"]}
    if query_vectors_ids != questions_ids:
        missing_vectors_ids = sorted(questions_ids - query_vectors_ids)
        extra_vectors_ids = sorted(query_vectors_ids - questions_ids)
        raise ValueError(
            f"Development matrix requires query vectors for exactly the prepared "
            f"question ids. Missing query vector ids: {missing_vectors_ids}. "
            f"Unexpected query vector ids: {extra_vectors_ids}."
        )

    settings = matrix["settings"]
    questions = prepared_inputs["questions"]
    query_vectors = prepared_inputs["query_vectors"]
    experiment_reports = []
    for experiment in matrix["experiments"]:
        batch_report = execute_experiment(
            experiment=deepcopy(experiment),
            settings=deepcopy(settings),
            questions=deepcopy(questions),
            query_vectors=deepcopy(query_vectors),
        )
        experiment_reports.append(
            {
                "experiment_id": experiment["experiment_id"],
                "strategy": experiment["strategy"],
                "retrieval_path": experiment["retrieval_path"],
                "batch_report": batch_report,
            }
        )

    return {
        "split": "development",
        "golden_set_fingerprint": prepared_inputs["golden_set_fingerprint"],
        "experiment_count": len(matrix["experiments"]),
        "experiment_reports": experiment_reports,
        "settings": deepcopy(settings),
    }
