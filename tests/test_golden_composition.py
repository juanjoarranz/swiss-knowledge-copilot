"""Golden Set size, language, category and identity checks for Build 12.

Synthetic minimal rows deliberately omit evidence: question annotation and
source integrity are separate, previously tested boundaries.
"""

from copy import deepcopy

import pytest

# isort: split

from knowledge_copilot.evaluation.golden_composition import validate_golden_composition


def make_questions(prefix, category_counts, english_count):
    categories = [
        category
        for category, count in category_counts.items()
        for _ in range(count)
    ]
    return [
        {
            "id": f"{prefix}-{index + 1:03d}",
            "language": "en" if index < english_count else "fr",
            "category": category,
        }
        for index, category in enumerate(categories)
    ]


@pytest.fixture
def groups():
    seed = make_questions("seed", {
        "answerable": 11, "multi-document": 2, "ambiguous": 2,
        "unsupported": 3, "out-of-domain": 2,
    }, english_count=15)
    new_development = make_questions("dev", {
        "answerable": 4, "multi-document": 2, "ambiguous": 1,
        "unsupported": 2, "out-of-domain": 1,
    }, english_count=7)
    reserved = make_questions("reserved", {
        "answerable": 8, "multi-document": 3, "ambiguous": 3,
        "unsupported": 3, "out-of-domain": 3,
    }, english_count=13)
    return seed, new_development, reserved


def test_returns_an_explicit_summary_of_each_group_and_aggregate(groups):
    assert validate_golden_composition(*groups) == {
        "seed": {
            "count": 20, "languages": {"en": 15, "fr": 5},
            "categories": {
                "answerable": 11, "multi-document": 2, "ambiguous": 2,
                "unsupported": 3, "out-of-domain": 2,
            },
        },
        "new_development": {
            "count": 10, "languages": {"en": 7, "fr": 3},
            "categories": {
                "answerable": 4, "multi-document": 2, "ambiguous": 1,
                "unsupported": 2, "out-of-domain": 1,
            },
        },
        "development": {
            "count": 30, "languages": {"en": 22, "fr": 8},
            "categories": {
                "answerable": 15, "multi-document": 4, "ambiguous": 3,
                "unsupported": 5, "out-of-domain": 3,
            },
        },
        "reserved": {
            "count": 20, "languages": {"en": 13, "fr": 7},
            "categories": {
                "answerable": 8, "multi-document": 3, "ambiguous": 3,
                "unsupported": 3, "out-of-domain": 3,
            },
        },
        "overall": {
            "count": 50, "languages": {"en": 35, "fr": 15},
            "categories": {
                "answerable": 23, "multi-document": 7, "ambiguous": 6,
                "unsupported": 8, "out-of-domain": 6,
            },
        },
    }


def test_preserves_all_input_records_and_is_repeatable(groups):
    before = deepcopy(groups)
    first = validate_golden_composition(*groups)
    assert groups == before
    assert validate_golden_composition(*groups) == first


def test_returned_summary_does_not_share_mutable_state_with_later_calls(groups):
    first = validate_golden_composition(*groups)
    first["seed"]["languages"]["en"] = 999
    assert validate_golden_composition(*groups)["seed"]["languages"]["en"] == 15


def test_accepts_full_records_without_revalidating_or_removing_annotations(groups):
    for group in groups:
        for row in group:
            row["question"] = f"Synthetic question {row['id']}?"
            row["annotation_note"] = {"text": "  Keep this note unchanged.\n"}
    before = deepcopy(groups)
    assert validate_golden_composition(*groups)["overall"]["count"] == 50
    assert groups == before


@pytest.mark.parametrize("group_index", [0, 1, 2])
@pytest.mark.parametrize("invalid", [None, {}, "questions", 1])
def test_each_group_must_be_a_list(groups, group_index, invalid):
    inputs = list(groups)
    inputs[group_index] = invalid
    with pytest.raises(ValueError):
        validate_golden_composition(*inputs)


@pytest.mark.parametrize("group_index", [0, 1, 2])
def test_each_group_has_its_own_required_size(groups, group_index):
    groups[group_index].pop()
    with pytest.raises(ValueError):
        validate_golden_composition(*groups)


def test_fifty_total_does_not_allow_moving_a_reserved_question_into_development(groups):
    groups[1].append(groups[2].pop())
    assert sum(map(len, groups)) == 50
    with pytest.raises(ValueError):
        validate_golden_composition(*groups)


@pytest.mark.parametrize("group_index", [0, 1, 2])
def test_language_quotas_apply_to_each_group(groups, group_index):
    groups[group_index][0]["language"] = "fr"
    with pytest.raises(ValueError):
        validate_golden_composition(*groups)


def test_correct_overall_language_totals_do_not_hide_wrong_split_quotas(groups):
    groups[1][0]["language"] = "fr"
    groups[2][-1]["language"] = "en"
    assert sum(row["language"] == "en" for group in groups for row in group) == 35
    with pytest.raises(ValueError):
        validate_golden_composition(*groups)


@pytest.mark.parametrize("group_index", [0, 1, 2])
def test_category_quotas_apply_to_each_group(groups, group_index):
    groups[group_index][0]["category"] = "unsupported"
    with pytest.raises(ValueError):
        validate_golden_composition(*groups)


def test_correct_overall_category_totals_do_not_hide_wrong_split_quotas(groups):
    groups[1][0]["category"] = "unsupported"
    reserved_unsupported = next(row for row in groups[2] if row["category"] == "unsupported")
    reserved_unsupported["category"] = "answerable"
    assert sum(row["category"] == "answerable" for group in groups for row in group) == 23
    with pytest.raises(ValueError):
        validate_golden_composition(*groups)


@pytest.mark.parametrize("group_index", [0, 1, 2])
def test_question_identifiers_are_unique_within_each_group(groups, group_index):
    groups[group_index][1]["id"] = groups[group_index][0]["id"]
    with pytest.raises(ValueError):
        validate_golden_composition(*groups)


@pytest.mark.parametrize("left, right", [(0, 1), (0, 2), (1, 2)])
def test_question_identifiers_are_unique_across_groups(groups, left, right):
    groups[right][0]["id"] = groups[left][0]["id"]
    with pytest.raises(ValueError):
        validate_golden_composition(*groups)


@pytest.mark.parametrize("invalid", [None, [], "question", 1])
def test_every_record_must_be_a_mapping(groups, invalid):
    groups[1][0] = invalid
    with pytest.raises(ValueError):
        validate_golden_composition(*groups)


@pytest.mark.parametrize("field", ["id", "language", "category"])
def test_requires_the_three_composition_fields(groups, field):
    del groups[1][0][field]
    with pytest.raises(ValueError):
        validate_golden_composition(*groups)


@pytest.mark.parametrize("invalid", [None, "", " \n", 1, []])
def test_question_identifiers_must_be_nonblank_strings(groups, invalid):
    groups[1][0]["id"] = invalid
    with pytest.raises(ValueError):
        validate_golden_composition(*groups)


@pytest.mark.parametrize(
    "field, invalid",
    [("language", "de"), ("language", []),
     ("category", "adversarial"), ("category", [])],
)
def test_languages_and_categories_use_the_existing_vocabulary(groups, field, invalid):
    groups[1][0][field] = invalid
    with pytest.raises(ValueError):
        validate_golden_composition(*groups)
