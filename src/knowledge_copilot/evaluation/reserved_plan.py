"""Declare the one-shot reserved retrieval evaluation plan."""

from copy import deepcopy

from knowledge_copilot.utils.fingerprint import canonical_sha256
from knowledge_copilot.utils.validations import (
    validate_int_notboolean_positive,
    validate_nonempty_string,
)

# The schema of the artifact produced by `declare_development_selection`: the
# plan is only declared over a selection that carries this exact version.
SELECTION_SCHEMA_VERSION = "development-retrieval-selection.v1"

# The scope of the human decision: it was taken over the development evidence
# only, and the reserved split is still locked and unseen.
SELECTION_SCOPE = "development-only"
RESERVED_STATUS = "locked-unseen"

# The two declared fragmentation strategies.
ALLOWED_STRATEGIES = ("a", "b")

# The four supported retrieval paths.
ALLOWED_RETRIEVAL_PATHS = ("bm25", "vector", "rrf", "reranked")

# The shared settings of the plan. They must be positive integers, never
# booleans: a boolean would silently become 0 or 1 and change the experiment.
SHARED_SETTINGS_FIELDS = ("metric_top_k", "branch_k", "rrf_rank_constant")

# The fields the declaration reads from the selection. The real artifact holds
# more (evidence, rationale, policy and date): those are ignored, never
# rejected, and never modified.
REQUIRED_SELECTION_FIELDS = (
    "schema_version",
    "selection_scope",
    "reserved_status",
    "selected_experiment_id",
    "selected_configuration",
    "selection_fingerprint",
)

# The fields the declaration reads from the selected configuration.
REQUIRED_CONFIGURATION_FIELDS = (
    "strategy",
    "retrieval_path",
    *SHARED_SETTINGS_FIELDS,
)


def _validate_reserved_selection(selection: dict) -> dict:
    """Validate the human development selection before any plan is declared.

    The selection already carries the human decision: this function does NOT
    decide anything, it only checks that the decision is coherent and that it
    was taken over the development split while the reserved split stayed
    locked.

    Args:
        selection: A ``development-retrieval-selection.v1`` dictionary. Only
            the fields listed in ``REQUIRED_SELECTION_FIELDS`` are read; any
            other field of the artifact is ignored.

    Returns:
        A dictionary with the validated ``strategy``, the validated
        ``retrieval_path`` and the validated shared ``settings``.

    Raises:
        ValueError: If the selection is not a development-only selection whose
            reserved split is still locked, if the selected identifier
            disagrees with the selected configuration, if the strategy or the
            retrieval path is unknown, or if any of the three shared settings
            is not a positive integer.
    """

    # 1. Validate the envelope of the selection
    # -----------------------------------------
    if not isinstance(selection, dict):
        raise ValueError(  # noqa: TRY004
            f"Invalid selection: expected a mapping, got {type(selection).__name__}."
        )

    missing_fields = [
        name for name in REQUIRED_SELECTION_FIELDS if name not in selection
    ]
    if missing_fields:
        raise ValueError(
            f"Invalid selection fields: missing {missing_fields}. Expected at "
            f"least {list(REQUIRED_SELECTION_FIELDS)}."
        )

    if selection["schema_version"] != SELECTION_SCHEMA_VERSION:
        raise ValueError(
            f"Unsupported selection schema_version: "
            f"{selection['schema_version']!r}. "
            f"Expected {SELECTION_SCHEMA_VERSION!r}."
        )

    if selection["selection_scope"] != SELECTION_SCOPE:
        raise ValueError(
            f"Invalid selection_scope: {selection['selection_scope']!r}. "
            f"Expected {SELECTION_SCOPE!r}: the decision must come from the "
            "development split only."
        )

    if selection["reserved_status"] != RESERVED_STATUS:
        raise ValueError(
            f"Invalid reserved_status: {selection['reserved_status']!r}. "
            f"Expected {RESERVED_STATUS!r}: the reserved split must still be "
            "locked and unseen."
        )

    source_selection_fingerprint = selection["selection_fingerprint"]
    validate_nonempty_string(
        source_selection_fingerprint,
        "source_selection_fingerprint must be a non-empty string",
    )

    # 2. Validate the selected configuration
    # --------------------------------------
    configuration = selection["selected_configuration"]
    if not isinstance(configuration, dict):
        raise ValueError(  # noqa: TRY004
            "Invalid selected_configuration: expected a mapping, got "
            f"{type(configuration).__name__}."
        )

    missing_configuration_fields = [
        name for name in REQUIRED_CONFIGURATION_FIELDS if name not in configuration
    ]
    if missing_configuration_fields:
        raise ValueError(
            "Invalid selected_configuration fields: missing "
            f"{missing_configuration_fields}. Expected at least "
            f"{list(REQUIRED_CONFIGURATION_FIELDS)}."
        )

    strategy = configuration["strategy"]
    retrieval_path = configuration["retrieval_path"]

    if strategy not in ALLOWED_STRATEGIES:
        raise ValueError(
            f"Invalid strategy: {strategy!r}. "
            f"Expected one of {list(ALLOWED_STRATEGIES)}."
        )

    if retrieval_path not in ALLOWED_RETRIEVAL_PATHS:
        raise ValueError(
            f"Invalid retrieval_path: {retrieval_path!r}. "
            f"Expected one of {list(ALLOWED_RETRIEVAL_PATHS)}."
        )

    # 3. Validate the shared settings
    # --------------------------------
    # A boolean is an int in Python, so it must be rejected explicitly: `True`
    # would silently become 1 and change the experiment.
    settings = {}
    for name in SHARED_SETTINGS_FIELDS:
        value = configuration[name]
        validate_int_notboolean_positive(
            value,
            f"Invalid {name}: {value!r}. It must be a positive integer, not a "
            "boolean.",
        )
        settings[name] = value

    # 4. Validate that the identifier agrees with the configuration
    # -------------------------------------------------------------
    # The identifier is what binds the decision to a measured experiment: if it
    # disagrees with the configuration, the decision would be ambiguous.
    expected_experiment_id = f"development.{strategy}.{retrieval_path}"
    if selection["selected_experiment_id"] != expected_experiment_id:
        raise ValueError(
            f"Invalid selected_experiment_id: "
            f"{selection['selected_experiment_id']!r}. "
            f"Expected {expected_experiment_id!r}: the identifier must agree "
            "with the selected configuration."
        )

    return {
        "strategy": strategy,
        "retrieval_path": retrieval_path,
        "settings": settings,
        "source_selection_fingerprint": source_selection_fingerprint,
    }


def build_reserved_evaluation_plan(selection: dict) -> dict:
    """Return the frozen role bindings and unique reserved run configurations.

    Args:
        selection: A ``development-retrieval-selection.v1`` dictionary holding
            the human decision taken over the development evidence.

    Returns:
        A ``reserved-retrieval-plan.v1`` dictionary with the frozen role
        bindings, the unique reserved run configurations, the guardrails and
        the fingerprint of the plan.

    Raises:
        ValueError: If the selection is not a development-only selection whose
            reserved split is still locked, if the selected identifier
            disagrees with the selected configuration, if the strategy or the
            retrieval path is unknown, or if any of the three shared settings
            is not a positive integer.
    """

    # The validations run BEFORE anything is declared: an incoherent selection
    # must never produce a plan.
    validation = _validate_reserved_selection(selection)
    strategy = validation["strategy"]
    retrieval_path = validation["retrieval_path"]
    settings = validation["settings"]
    source_selection_fingerprint = validation["source_selection_fingerprint"]

    selected_run_id = f"reserved.{strategy}.{retrieval_path}"
    comparator_run_id = f"reserved.{strategy}.bm25"
    role_bindings = {
        "selected": selected_run_id,
        "matched_keyword_comparator": comparator_run_id,
    }

    unique_runs = []
    for role, run_id, path in (
        ("selected", selected_run_id, retrieval_path),
        ("matched_keyword_comparator", comparator_run_id, "bm25"),
    ):
        for run in unique_runs:
            if run["run_id"] == run_id:
                run["roles"].append(role)  # ← already existed: the role is added
                break
        else:
            unique_runs.append(  # ← did not exist: the run is created
                {
                    "run_id": run_id,
                    "strategy": strategy,
                    "retrieval_path": path,
                    "settings": deepcopy(settings),
                    "roles": [role],
                }
            )

    plan_payload = {
        "schema_version": "reserved-retrieval-plan.v1",
        "source_selection_fingerprint": source_selection_fingerprint,
        "split": "reserved",
        "question_count": 20,
        "plan_status": "declared-before-reserved",
        "role_bindings": role_bindings,
        "unique_runs": unique_runs,
        "unique_run_count": len(unique_runs),
        "planned_question_result_count": (20 * len(unique_runs)),
        "guardrails": {
            "reserved_opened": False,
            "run_limit_per_unique_configuration": 1,
            "selection_must_remain_unchanged": True,
            "post_result_changes_are_exploratory": True,
        },
    }

    return {
        **plan_payload,
        "plan_fingerprint": canonical_sha256(plan_payload),
    }
