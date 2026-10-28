"""Offline file-reading contract for Build 12 exercise 2.

All questions and evidence in this module are synthetic. Source correspondence,
annotation semantics, and final dataset quotas belong to the next exercise.
"""

from copy import deepcopy

import pytest
import yaml

# isort: split

from knowledge_copilot.evaluation.golden import load_golden_batch


@pytest.fixture
def batch():
    return {
        "version": 1,
        "split": "development",
        "questions": [{
            "id": "dev-001",
            "question": "What does the demonstration document recommend?",
            "language": "en",
            "category": "answerable",
            "expected_behavior": "answer_with_citations",
            "required_facts": [{
                "id": "f1",
                "text": "The demonstration recommends protecting personal data.",
                "evidence": [{
                    "source_unit_id": "demo.fr#section-1",
                    "locator": "demo#section-1",
                    "char_start": 0,
                    "char_end": 37,
                    "quote": "Les données  doivent être\nprotégées.\n",
                }],
            }],
            "unsupported_reason": None,
            "unsupported_parts": [],
            "needs_legal_disclaimer": False,
            "adversarial": False,
        }],
    }


def write_batch(tmp_path, data):
    path = tmp_path / "batch.yaml"
    path.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
    return path


@pytest.mark.parametrize("split", ["development", "reserved"])
def test_reads_a_small_batch_without_enforcing_final_quotas(tmp_path, batch, split):
    batch["split"] = split
    path = write_batch(tmp_path, batch)
    assert load_golden_batch(path) == batch


def test_preserves_question_order_and_both_languages(tmp_path, batch):
    french = deepcopy(batch["questions"][0])
    french.update(
        id="dev-002",
        language="fr",
        question="Que recommande le document de démonstration ?",
    )
    batch["questions"].append(french)
    assert load_golden_batch(write_batch(tmp_path, batch)) == batch


def test_preserves_exact_text_nested_annotations_and_the_file(tmp_path, batch):
    batch["questions"][0]["question"] = "  Question with intentional spacing?\n"
    path = write_batch(tmp_path, batch)
    original_bytes = path.read_bytes()
    result = load_golden_batch(path)
    assert result == batch
    assert path.read_bytes() == original_bytes


@pytest.mark.parametrize(
    "category, behavior",
    [
        ("answerable", "answer_with_citations"),
        ("multi-document", "answer_with_citations"),
        ("ambiguous", "answer_with_caveats"),
        ("ambiguous", "partial_answer"),
        ("ambiguous", "abstain"),
        ("unsupported", "abstain"),
        ("unsupported", "disclaim"),
        ("out-of-domain", "abstain"),
    ],
)
def test_recognizes_category_and_behavior_vocabulary(
    tmp_path, batch, category, behavior,
):
    row = batch["questions"][0]
    row.update(category=category, expected_behavior=behavior)
    if category in {"unsupported", "out-of-domain"}:
        row.update(
            required_facts=[],
            unsupported_reason="The synthetic Corpus does not cover this request.",
        )
    if behavior == "disclaim":
        row["needs_legal_disclaimer"] = True
    if behavior == "partial_answer":
        row["unsupported_parts"] = ["The requested deadline is not supported."]
    assert load_golden_batch(write_batch(tmp_path, batch)) == batch


@pytest.mark.parametrize("value", [None, [], [1], "text", 42, True])
def test_rejects_a_nonmapping_root(tmp_path, value):
    with pytest.raises(ValueError):
        load_golden_batch(write_batch(tmp_path, value))


@pytest.mark.parametrize("field", ["version", "split", "questions"])
def test_requires_each_envelope_field(tmp_path, batch, field):
    del batch[field]
    with pytest.raises(ValueError):
        load_golden_batch(write_batch(tmp_path, batch))


def test_rejects_unknown_envelope_fields(tmp_path, batch):
    batch["splti"] = "reserved"
    with pytest.raises(ValueError):
        load_golden_batch(write_batch(tmp_path, batch))


@pytest.mark.parametrize(
    "extra_fields",
    [
        {None: "Unexpected null key", 7: "Unexpected integer key"},
        {"extra": "Unexpected string key", 7: "Unexpected integer key"},
    ],
)
def test_unknown_mixed_type_envelope_keys_raise_value_error(
    tmp_path, batch, extra_fields,
):
    batch.update(extra_fields)
    with pytest.raises(ValueError):
        load_golden_batch(write_batch(tmp_path, batch))


def test_an_unhashable_yaml_mapping_key_raises_value_error(tmp_path):
    path = tmp_path / "unhashable-key.yaml"
    path.write_text("? [one, two]\n: invalid\n", encoding="utf-8")
    with pytest.raises(ValueError):
        load_golden_batch(path)


@pytest.mark.parametrize("version", [True, False, 1.0, "1", 0, 2, None])
def test_requires_integer_version_one_not_a_boolean(tmp_path, batch, version):
    batch["version"] = version
    with pytest.raises(ValueError):
        load_golden_batch(write_batch(tmp_path, batch))


@pytest.mark.parametrize("split", ["test", "seed", "Development", "", None, 1, []])
def test_rejects_unknown_or_malformed_splits(tmp_path, batch, split):
    batch["split"] = split
    with pytest.raises(ValueError):
        load_golden_batch(write_batch(tmp_path, batch))


@pytest.mark.parametrize("questions", [None, {}, "question", [], 1])
def test_requires_a_nonempty_question_list(tmp_path, batch, questions):
    batch["questions"] = questions
    with pytest.raises(ValueError):
        load_golden_batch(write_batch(tmp_path, batch))


@pytest.mark.parametrize("row", [None, [], "question", 1, True])
def test_rejects_nonmapping_question_entries(tmp_path, batch, row):
    batch["questions"] = [row]
    with pytest.raises(ValueError):
        load_golden_batch(write_batch(tmp_path, batch))


@pytest.mark.parametrize(
    "field", ["id", "question", "language", "category", "expected_behavior"],
)
def test_requires_each_basic_question_field(tmp_path, batch, field):
    del batch["questions"][0][field]
    with pytest.raises(ValueError):
        load_golden_batch(write_batch(tmp_path, batch))


@pytest.mark.parametrize("field", ["id", "question"])
@pytest.mark.parametrize("value", [None, "", " \t\n", 1, True, []])
def test_requires_nonblank_question_identifiers_and_text(tmp_path, batch, field, value):
    batch["questions"][0][field] = value
    with pytest.raises(ValueError):
        load_golden_batch(write_batch(tmp_path, batch))


@pytest.mark.parametrize(
    "field, invalid_values",
    [
        ("language", ["de", "EN", "", None, 1, []]),
        ("category", ["adversarial", "unanswerable", "", None, 1, []]),
        ("expected_behavior", ["complete", "refuse", "", None, 1, []]),
    ],
)
def test_rejects_unknown_or_malformed_vocabulary(
    tmp_path, batch, field, invalid_values,
):
    for value in invalid_values:
        batch["questions"][0][field] = value
        with pytest.raises(ValueError):
            load_golden_batch(write_batch(tmp_path, batch))


def test_duplicate_question_ids_are_rejected_even_with_different_wording(tmp_path, batch):
    duplicate = deepcopy(batch["questions"][0])
    duplicate["question"] = "A different synthetic question?"
    batch["questions"].append(duplicate)
    with pytest.raises(ValueError):
        load_golden_batch(write_batch(tmp_path, batch))


@pytest.mark.parametrize(
    "fragment",
    [
        (
            "version: 1\nversion: 1\nsplit: development\nquestions:\n"
            "  - id: dev-001\n    question: A synthetic question?\n"
            "    language: en\n    category: unsupported\n"
            "    expected_behavior: abstain\n"
        ),
        (
            "version: 1\nsplit: development\nquestions:\n"
            "  - id: dev-001\n    id: dev-002\n"
            "    question: Which identifier is intended?\n"
            "    language: en\n    category: unsupported\n"
            "    expected_behavior: abstain\n"
        ),
        (
            "version: 1\nsplit: development\nquestions:\n"
            "  - id: dev-001\n    question: Which quote is intended?\n"
            "    language: en\n    category: answerable\n"
            "    expected_behavior: answer_with_citations\n"
            "    required_facts:\n      - evidence:\n"
            "          - quote: First\n            quote: Second\n"
        ),
    ],
)
def test_duplicate_yaml_keys_are_rejected_at_every_depth(tmp_path, fragment):
    path = tmp_path / "duplicate.yaml"
    path.write_text(fragment, encoding="utf-8")
    with pytest.raises(ValueError):
        load_golden_batch(path)


@pytest.mark.parametrize(
    "text", ["questions: [unfinished", "!!python/tuple [1, 2]"],
)
def test_invalid_yaml_and_unsafe_tags_raise_value_error(tmp_path, text):
    path = tmp_path / "invalid.yaml"
    path.write_text(text, encoding="utf-8")
    with pytest.raises(ValueError):
        load_golden_batch(path)


def test_a_missing_file_remains_a_file_error(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_golden_batch(tmp_path / "missing.yaml")
