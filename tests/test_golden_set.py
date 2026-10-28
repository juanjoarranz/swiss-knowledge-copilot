"""Synthetic assembly tests: historical seed identity and split integrity.

No frozen Corpus files, retrieval, network or generation are required.
"""

from copy import deepcopy
from dataclasses import replace

import pytest

from knowledge_copilot.corpus.schema import SourceUnit
from knowledge_copilot.evaluation.golden_set import assemble_golden_set


@pytest.fixture
def inputs():
    first = SourceUnit(
        unit_id="demo.en#section-1", locator="demo#section-1",
        text="Keep personal data safe.", raw_file="demo.en.pdf",
        raw_sha256="a" * 64, doc_id="demo", language="en", source_format="pdf",
        title="Demonstration Document", publisher="Example Publisher",
        canonical_url="https://example.org/demo.pdf", authority="official",
        fetch_date="2026-09-04", source_version="2025",
        source_date_kind="versioned", source_date_value="2025",
        source_date_precision="year", pdf_page_start=1, pdf_page_end=1,
    )
    second = replace(first, unit_id="other.en#section-1", locator="other#section-1",
        doc_id="other", text="Define responsibilities.", raw_file="other.en.pdf")

    def fact(source, index):
        return {"id": f"f{index}", "text": source.text, "evidence": [{
            "source_unit_id": source.unit_id, "locator": source.locator,
            "char_start": 0, "char_end": len(source.text), "quote": source.text,
        }]}

    def rows(prefix, counts, english):
        categories = [category for category, count in counts.items() for _ in range(count)]
        result = []
        for index, category in enumerate(categories):
            supported = category in {"answerable", "multi-document", "ambiguous"}
            facts = [fact(first, 1)] if supported else []
            if category == "multi-document":
                facts.append(fact(second, 2))
            behavior = "answer_with_citations" if supported else "abstain"
            if category == "ambiguous":
                behavior = "answer_with_caveats"
            result.append({
                "id": f"{prefix}-{index + 1:03d}",
                "question": f"Synthetic question {prefix}-{index + 1:03d}?",
                "language": "en" if index < english else "fr",
                "category": category, "expected_behavior": behavior,
                "required_facts": facts,
                "unsupported_reason": None if category in {"answerable", "multi-document"} else "Context or source support is insufficient.",
                "unsupported_parts": [], "needs_legal_disclaimer": False, "adversarial": False,
            })
        return result

    annotations = rows("seed", {"answerable": 11, "multi-document": 2, "ambiguous": 2,
        "unsupported": 3, "out-of-domain": 2}, 15)
    seed = []
    for row in annotations:
        original = {key: row[key] for key in ("id", "question", "language", "category", "expected_behavior")}
        original["required_facts"] = [fact["text"] for fact in row["required_facts"]]
        original["expected_evidence"] = sorted({
            item["locator"] for fact in row["required_facts"] for item in fact["evidence"]
        })
        seed.append(original)
    return {
        "seed_questions": seed,
        "seed_annotations": annotations,
        "new_development_questions": rows("dev", {"answerable": 4, "multi-document": 2,
            "ambiguous": 1, "unsupported": 2, "out-of-domain": 1}, 7),
        "reserved_questions": rows("reserved", {"answerable": 8, "multi-document": 3,
            "ambiguous": 3, "unsupported": 3, "out-of-domain": 3}, 13),
        "sources_by_id": {source.unit_id: source for source in (first, second)},
    }


def test_assembles_annotated_thirty_and_reserved_twenty(inputs):
    result = assemble_golden_set(**inputs)
    assert set(result) == {"version", "development", "reserved", "composition"}
    assert result["version"] == 1 and type(result["version"]) is int
    assert result["development"] == inputs["seed_annotations"] + inputs["new_development_questions"]
    assert result["reserved"] == inputs["reserved_questions"]
    assert result["composition"]["overall"] == {
        "count": 50, "languages": {"en": 35, "fr": 15},
        "categories": {"answerable": 23, "multi-document": 7, "ambiguous": 6,
            "unsupported": 8, "out-of-domain": 6},
    }
    assert result["composition"]["development"]["count"] == 30
    assert result["composition"]["reserved"]["count"] == 20


def test_seed_order_is_restored_when_annotation_input_order_differs(inputs):
    inputs["seed_annotations"].reverse()
    result = assemble_golden_set(**inputs)
    assert [row["id"] for row in result["development"][:20]] == [
        row["id"] for row in inputs["seed_questions"]
    ]


def test_inputs_remain_unchanged_and_repeated_calls_agree(inputs):
    before = deepcopy(inputs)
    result = assemble_golden_set(**inputs)
    assert inputs == before
    assert assemble_golden_set(**inputs) == result


def test_result_does_not_share_nested_mutable_state_with_inputs(inputs):
    before = deepcopy(inputs)
    result = assemble_golden_set(**inputs)
    for key, index in [("development", 0), ("development", 20), ("reserved", 0)]:
        result[key][index]["required_facts"][0]["evidence"][0]["quote"] = "Changed in output."
    result["development"].pop()
    result["reserved"].clear()
    assert inputs == before


@pytest.mark.parametrize("change", ["missing", "duplicate", "unexpected"])
def test_seed_annotation_ids_must_correspond_exactly(inputs, change):
    rows = inputs["seed_annotations"]
    if change == "missing":
        rows.pop()
    elif change == "duplicate":
        rows[-1] = deepcopy(rows[0])
    else:
        rows[-1]["id"] = "unregistered-seed"
    with pytest.raises(ValueError):
        assemble_golden_set(**inputs)


@pytest.mark.parametrize("invalid", [None, {}, "annotations", 1])
def test_seed_annotations_must_be_a_list(inputs, invalid):
    inputs["seed_annotations"] = invalid
    with pytest.raises(ValueError):
        assemble_golden_set(**inputs)


@pytest.mark.parametrize("field,value", [
    ("question", "A different historical question?"), ("language", "fr"),
    ("category", "ambiguous"), ("expected_behavior", "answer_with_caveats"),
])
def test_seed_basic_fields_cannot_drift(inputs, field, value):
    inputs["seed_annotations"][0][field] = value
    with pytest.raises(ValueError):
        assemble_golden_set(**inputs)


@pytest.mark.parametrize("change", ["wording", "order", "count"])
def test_seed_required_fact_texts_and_order_are_preserved(inputs, change):
    facts = inputs["seed_annotations"][11]["required_facts"]
    if change == "wording":
        facts[0]["text"] = "A different requirement."
    elif change == "order":
        facts.reverse()
    else:
        extra = deepcopy(facts[0])
        extra["id"] = "f3"
        facts.append(extra)
    with pytest.raises(ValueError):
        assemble_golden_set(**inputs)


def test_annotation_locator_set_must_match_historical_expectations(inputs):
    inputs["seed_questions"][0]["expected_evidence"] = ["other#section-1"]
    with pytest.raises(ValueError):
        assemble_golden_set(**inputs)


@pytest.mark.parametrize("group", ["seed_annotations", "new_development_questions", "reserved_questions"])
def test_all_three_annotation_groups_are_checked_against_sources(inputs, group):
    inputs[group][0]["required_facts"][0]["evidence"][0]["quote"] = "Not present in the source."
    with pytest.raises(ValueError):
        assemble_golden_set(**inputs)


def test_duplicate_identity_across_splits_is_rejected(inputs):
    inputs["reserved_questions"][0]["id"] = inputs["new_development_questions"][0]["id"]
    with pytest.raises(ValueError):
        assemble_golden_set(**inputs)


def test_wrong_split_quotas_are_rejected(inputs):
    inputs["reserved_questions"][0]["language"] = "fr"
    with pytest.raises(ValueError):
        assemble_golden_set(**inputs)


def test_non_mapping_seed_annotation_is_rejected(inputs):
    inputs["seed_annotations"][0] = None
    with pytest.raises(ValueError):
        assemble_golden_set(**inputs)
