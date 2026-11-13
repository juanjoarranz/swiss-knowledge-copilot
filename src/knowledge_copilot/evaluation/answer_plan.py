from knowledge_copilot.evaluation.reserved_plan import _validate_reserved_selection
from knowledge_copilot.utils.fingerprint import canonical_sha256
from knowledge_copilot.utils.validations import validate_nonempty_string


def build_answer_evaluation_plan(
    selection: dict,
    golden_set: dict,
    freeze_manifest: dict,
    *,
    corpus_version: str = "v1",
    corpus_fingerprint: str | None = None,
    vector_fingerprint: str | None = None,
) -> dict:
    """Declare a reproducible fifty-question plan without generating answers.

    Args:
        selection: Approved development-only A/Reranked selection with the
            reserved split still locked and its source fingerprint recorded.
        golden_set: Version 1 dataset with thirty development records and
            twenty reserved records in their canonical question-ID order.
        freeze_manifest: Versioned freeze metadata whose audit identifies the
            same dataset version and provides the frozen content fingerprint.

    Returns:
        A new ``answer-evaluation-plan.v1`` dictionary containing source
        fingerprints, ordered question IDs, split counts, unfiltered retrieval,
        fixed generation settings, the review protocol and a canonical hash.
        No input dictionary is modified and no provider is called.

    Raises:
        ValueError: The selection is invalid or not A/Reranked, the dataset or
            freeze metadata is invalid, or question IDs differ from the exact
            ordered fifty-question set.
    """
    # Reuse the selection checks that bind the human decision to its experiment.
    validated_selection = _validate_reserved_selection(selection)

    if corpus_version not in ("v1", "v2"):
        raise ValueError("Answer evaluation corpus version must be v1 or v2.")
    if corpus_version == "v2":
        validate_nonempty_string(
            corpus_fingerprint,
            "Corpus v2 input fingerprint must be a non-empty string.",
        )
        validate_nonempty_string(
            vector_fingerprint,
            "Corpus v2 vector fingerprint must be a non-empty string.",
        )
    elif corpus_fingerprint is not None or vector_fingerprint is not None:
        raise ValueError("Corpus v1 plan cannot carry v2 input fingerprints.")

    if (
        validated_selection["strategy"] != "a"
        or validated_selection["retrieval_path"] != "reranked"
    ):
        raise ValueError(
            "Answer evaluation requires the approved A/Reranked selection."
        )

    if not isinstance(golden_set, dict) or not isinstance(freeze_manifest, dict):
        raise ValueError(  # noqa: TRY004
            "Golden Set and freeze manifest must be dictionaries."
        )

    if type(golden_set.get("version")) is not int or golden_set["version"] != 1:
        raise ValueError("Answer evaluation requires Golden Set version 1.")

    if freeze_manifest.get("schema_version") != "golden-set-freeze.v1":
        raise ValueError("Freeze manifest schema must be golden-set-freeze.v1.")

    audit = freeze_manifest.get("audit")
    if not isinstance(audit, dict):
        raise ValueError(  # noqa: TRY004
            "Freeze manifest must contain an audit dictionary."
        )

    if (
        type(audit.get("dataset_version")) is not int
        or audit["dataset_version"] != golden_set["version"]
    ):
        raise ValueError("Freeze dataset_version must match the Golden Set version.")

    validate_nonempty_string(
        audit.get("fingerprint"),
        "Golden Set fingerprint must be a non-empty string.",
    )

    # Exact list equality rejects omissions, duplicates and reordered questions.
    expected_ids_by_split = {
        "development": [f"seed-{index:03d}" for index in range(1, 21)]
        + [f"dev-{index:03d}" for index in range(1, 11)],
        "reserved": [f"reserved-{index:03d}" for index in range(1, 21)],
    }
    question_ids = []
    split_counts = {}

    for split, expected_ids in expected_ids_by_split.items():
        questions = golden_set.get(split)
        if not isinstance(questions, list) or any(
            not isinstance(question, dict) for question in questions
        ):
            raise ValueError(
                f"Golden Set {split} must be a list of question dictionaries."
            )

        actual_ids = [question.get("id") for question in questions]
        if actual_ids != expected_ids:
            raise ValueError(
                f"Golden Set {split} must contain the exact ordered question IDs."
            )

        question_ids.extend(actual_ids)
        split_counts[split] = len(actual_ids)

    # Store only newly constructed containers, avoiding shared mutable input state.
    plan = {
        "schema_version": "answer-evaluation-plan.v1",
        "source_selection_fingerprint": validated_selection[
            "source_selection_fingerprint"
        ],
        "golden_set_fingerprint": audit["fingerprint"],
        "question_count": len(question_ids),
        "split_counts": split_counts,
        "question_ids": question_ids,
        "retrieval": {
            "strategy": "a",
            "path": "reranked",
            "doc_id": None,
            "source_language": None,
            "publisher": None,
        },
        "generation": {
            "model": "gpt-6-luna",
            "reasoning_effort": "none",
            "max_passages": 8,
            "max_source_tokens": 6000,
            "max_output_tokens": 2048,
        },
        "review_protocol": "answer-evaluation-protocol.v1",
    }

    if corpus_version == "v2":
        plan["schema_version"] = "answer-evaluation-plan.v2"
        plan["evaluation_scope"] = "exploratory-after-corpus-repair"
        plan["corpus"] = {
            "version": "v2",
            "input_fingerprint": corpus_fingerprint,
            "vector_input_fingerprint": vector_fingerprint,
            "selection_origin": "approved-v1-development-comparison",
        }

    # Hash the complete declaration before adding the hash itself.
    plan["plan_fingerprint"] = canonical_sha256(plan)

    return plan
