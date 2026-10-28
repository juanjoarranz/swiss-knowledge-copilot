from collections import Counter

from knowledge_copilot.evaluation.golden import ALLOWED_CATEGORIES, ALLOWED_LANGUAGES
from knowledge_copilot.utils.validations import validate_nonempty_string

# The fields this module needs to count a question. The question text and the
# annotation fields are validated by their own modules and are left untouched.
REQUIRED_COMPOSITION_FIELDS = ("id", "language", "category")

# The composition every group must have: the number of questions, the
# language split and the category split. The seed row mirrors the inventory
# verified in exercise 1.
GROUP_QUOTAS = {
    "seed": {
        "count": 20,
        "languages": {"en": 15, "fr": 5},
        "categories": {
            "answerable": 11,
            "multi-document": 2,
            "ambiguous": 2,
            "unsupported": 3,
            "out-of-domain": 2,
        },
    },
    "new_development": {
        "count": 10,
        "languages": {"en": 7, "fr": 3},
        "categories": {
            "answerable": 4,
            "multi-document": 2,
            "ambiguous": 1,
            "unsupported": 2,
            "out-of-domain": 1,
        },
    },
    "reserved": {
        "count": 20,
        "languages": {"en": 13, "fr": 7},
        "categories": {
            "answerable": 8,
            "multi-document": 3,
            "ambiguous": 3,
            "unsupported": 3,
            "out-of-domain": 3,
        },
    },
}


def _validate_group_is_list(group_name: str, questions: list) -> None:
    """Validate that a group is a list of question dictionaries.

    Args:
        group_name: The name of the group, used in the error message.
        questions: The group to validate.

    Raises:
        ValueError: If the group is not a list.
    """
    if not isinstance(questions, list):
        raise ValueError(  # noqa: TRY004
            f"Invalid '{group_name}' group: expected a list of question dictionaries, "
            f"got {questions!r}."
        )


def _validate_question(
    group_name: str,
    index: int,
    question: dict,
    seen_ids: dict[str, str],
) -> None:
    """Validate one question and register its identifier.

    The identifier is registered in ``seen_ids`` on the first visit, so an
    identifier repeated inside a group or shared with another group is
    rejected.

    Args:
        group_name: The name of the group, used in the error message.
        index: The position of the question inside its group.
        question: The question to validate.
        seen_ids: The identifiers already seen, mapped to the group that
            holds them.

    Raises:
        ValueError: If the question is not a mapping, if it misses a
            composition field, if a field holds an invalid value, or if its
            identifier is already used.
    """
    if not isinstance(question, dict):
        raise ValueError(  # noqa: TRY004
            f"Invalid question at position {index} of the '{group_name}' group: "
            f"expected a mapping, got {question!r}."
        )

    missing_fields = [
        field for field in REQUIRED_COMPOSITION_FIELDS if field not in question
    ]
    if missing_fields:
        raise ValueError(
            f"Invalid question at position {index} of the '{group_name}' group: "
            f"missing required field(s) {missing_fields}."
        )

    question_id = question["id"]
    validate_nonempty_string(
        question_id,
        f"Invalid 'id' value at position {index} of the '{group_name}' group: "
        f"expected a non-empty string, got {question_id!r}.",
    )

    language = question["language"]
    if not isinstance(language, str) or language not in ALLOWED_LANGUAGES:
        raise ValueError(
            f"Invalid 'language' value for {question_id!r}: expected one of "
            f"{list(ALLOWED_LANGUAGES)}, got {language!r}."
        )

    category = question["category"]
    if not isinstance(category, str) or category not in ALLOWED_CATEGORIES:
        raise ValueError(
            f"Invalid 'category' value for {question_id!r}: expected one of "
            f"{list(ALLOWED_CATEGORIES)}, got {category!r}."
        )

    if question_id in seen_ids:
        raise ValueError(
            f"Duplicate question id {question_id!r}: already used in the "
            f"'{seen_ids[question_id]}' group."
        )
    seen_ids[question_id] = group_name


def _summarize_group(questions: list[dict]) -> dict:
    """Count the questions of a group by language and by category.

    The returned dictionaries are always new objects, so a caller can mutate
    the summary without affecting later calls.

    Args:
        questions: The questions to count.

    Returns:
        A dictionary with the ``count`` of questions, the ``languages``
        counts and the ``categories`` counts.
    """
    languages = Counter(question["language"] for question in questions)
    categories = Counter(question["category"] for question in questions)
    return {
        "count": len(questions),
        "languages": {
            language: languages.get(language, 0) for language in ALLOWED_LANGUAGES
        },
        "categories": {
            category: categories.get(category, 0) for category in ALLOWED_CATEGORIES
        },
    }


def _validate_split(
    group_name: str,
    dimension: str,
    actual: dict[str, int],
    expected: dict[str, int],
) -> None:
    """Validate one quota dimension of a group.

    Args:
        group_name: The name of the group, used in the error message.
        dimension: The name of the dimension, used in the error message.
        actual: The counted values of the group.
        expected: The expected values of the group.

    Raises:
        ValueError: If a counted value does not match the expected one.
    """
    for key, expected_count in expected.items():
        actual_count = actual.get(key, 0)
        if actual_count != expected_count:
            raise ValueError(
                f"Invalid '{group_name}' group {dimension} quota: expected "
                f"{expected_count} {key!r}, got {actual_count}."
            )


def _validate_group_quota(group_name: str, summary: dict, quota: dict) -> None:
    """Validate the size, language and category quotas of a group.

    Args:
        group_name: The name of the group, used in the error message.
        summary: The counted composition of the group.
        quota: The expected composition of the group.

    Raises:
        ValueError: If the group does not match its quota.
    """
    if summary["count"] != quota["count"]:
        raise ValueError(
            f"Invalid '{group_name}' group size: expected {quota['count']} "
            f"questions, got {summary['count']}."
        )
    _validate_split(group_name, "languages", summary["languages"], quota["languages"])
    _validate_split(
        group_name, "categories", summary["categories"], quota["categories"]
    )


def validate_golden_composition(
    seed_questions: list[dict],
    new_development_questions: list[dict],
    reserved_questions: list[dict],
) -> dict:
    """Validate the composition of the three Golden Set groups.

    Every group must match its own quota of questions, languages and
    categories. The quotas apply per group, so a wrong split that keeps the
    overall totals correct is still rejected.

    The arguments are only read: the questions are never modified, and the
    question text and the annotation fields are left untouched.

    Args:
        seed_questions: The 20 seed questions.
        new_development_questions: The 10 new development questions.
        reserved_questions: The 20 reserved questions.

    Returns:
        A dictionary with one entry per group: ``seed``, ``new_development``,
        ``development`` (the seed plus the new development questions),
        ``reserved`` and ``overall``. Each entry holds the ``count`` of
        questions, the ``languages`` counts and the ``categories`` counts.

    Raises:
        ValueError: If a group is not a list of question dictionaries, if a
            question misses a composition field or holds an invalid value, if
            a question identifier is repeated, or if a group does not match
            its size, language or category quota.
    """
    groups = (
        ("seed", seed_questions),
        ("new_development", new_development_questions),
        ("reserved", reserved_questions),
    )

    seen_ids: dict[str, str] = {}
    for group_name, questions in groups:
        _validate_group_is_list(group_name, questions)
        for index, question in enumerate(questions):
            _validate_question(group_name, index, question, seen_ids)

    summaries: dict[str, dict] = {}
    for group_name, questions in groups:
        group_summary = _summarize_group(questions)
        _validate_group_quota(group_name, group_summary, GROUP_QUOTAS[group_name])
        summaries[group_name] = group_summary

    development = _summarize_group(seed_questions + new_development_questions)
    overall = _summarize_group(
        seed_questions + new_development_questions + reserved_questions
    )

    return {
        "seed": summaries["seed"],
        "new_development": summaries["new_development"],
        "development": development,
        "reserved": summaries["reserved"],
        "overall": overall,
    }
