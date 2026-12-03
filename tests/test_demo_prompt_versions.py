"""Contract checks for the development prompt comparison."""

import json
from copy import deepcopy

import pytest

from knowledge_copilot.generation.prompt import (
    ACTIVE_PROMPT_VERSION,
    answer_text_format,
    build_answer_input,
)

QUESTION = "Which algorithm or key length is specified?"
PASSAGES = [
    {
        "citation_id": "S1",
        "language": "fr",
        "locator": "example#security",
        "text": "La Ville applique les normes de cybersécurité.",
    }
]


@pytest.mark.parametrize("versions", [("v1", "v2"), ("v2", "v3"), ("v3", "v4")])
def test_only_developer_instructions_change_between_versions(versions):
    baseline_version, candidate_version = versions
    before = deepcopy(PASSAGES)
    schema = answer_text_format()
    baseline = build_answer_input(
        QUESTION, PASSAGES, language="en", prompt_version=baseline_version
    )
    candidate = build_answer_input(
        QUESTION, PASSAGES, language="en", prompt_version=candidate_version
    )

    assert len(baseline) == len(candidate) == 2
    assert baseline[0]["role"] == candidate[0]["role"] == "developer"
    assert baseline[0]["content"] != candidate[0]["content"]
    assert baseline[1] == candidate[1]
    assert json.loads(candidate[1]["content"]) == {
        "question": QUESTION,
        "answer_language": "en",
        "passages": before,
    }
    assert PASSAGES == before
    assert answer_text_format() == schema
    assert schema["name"] == "auditable_answer_v1"
    assert schema["strict"] is True


def test_default_uses_the_version_selected_for_serving():
    assert ACTIVE_PROMPT_VERSION in {"v1", "v2", "v3", "v4"}
    assert build_answer_input(QUESTION, PASSAGES, language="en") == build_answer_input(
        QUESTION, PASSAGES, language="en", prompt_version=ACTIVE_PROMPT_VERSION
    )


def test_unsupported_prompt_version_fails_before_building_a_request():
    with pytest.raises(ValueError):
        build_answer_input(QUESTION, PASSAGES, language="en", prompt_version="unknown")
