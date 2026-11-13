"""Retain the exact prompt and raw provider response for each answer attempt."""

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from knowledge_copilot.evaluation.answer_capture import wrap_answer_with_capture
from knowledge_copilot.generation import pipeline


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.fixture
def fake_pipeline(monkeypatch):
    messages = [{"role": "developer", "content": "Frozen instructions"}]
    passages = [{"citation_id": "S1", "text": "Exact source passage."}]
    response = SimpleNamespace(
        model_dump=lambda **kwargs: {
            "id": "resp-one",
            "model": "gpt-6-luna",
            "usage": {"input_tokens": 100, "output_tokens": 20},
        }
    )

    def build_input(question, selected, *, language):
        assert question == "Frozen question?"
        assert selected == passages
        assert language == "en"
        return messages

    def prepare_response(raw, selected, *, language):
        assert raw is response
        assert selected == passages
        assert language == "en"
        return {"answer": {"status": "complete"}}

    monkeypatch.setattr(pipeline, "build_answer_input", build_input)
    monkeypatch.setattr(pipeline, "prepare_generation_response", prepare_response)
    return SimpleNamespace(messages=messages, passages=passages, response=response)


def test_success_captures_exact_input_and_raw_response(
    tmp_path: Path, fake_pipeline
):
    calls = []

    def answer(question, **kwargs):
        calls.append((question, kwargs))
        prompt = pipeline.build_answer_input(
            question, fake_pipeline.passages, language="en"
        )
        prepared = pipeline.prepare_generation_response(
            fake_pipeline.response, fake_pipeline.passages, language="en"
        )
        return {"prompt": prompt, **prepared}

    wrapped = wrap_answer_with_capture(answer, tmp_path)
    result = wrapped("Frozen question?", language="en")

    assert result == {
        "prompt": fake_pipeline.messages,
        "answer": {"status": "complete"},
    }
    assert calls == [("Frozen question?", {"language": "en"})]
    assert read(tmp_path / "input.json") == fake_pipeline.messages
    assert read(tmp_path / "response.json") == {
        "response": {
            "id": "resp-one",
            "model": "gpt-6-luna",
            "usage": {"input_tokens": 100, "output_tokens": 20},
        },
        "passages": fake_pipeline.passages,
        "language": "en",
    }


def test_raw_response_remains_if_preparation_fails(
    tmp_path: Path, fake_pipeline, monkeypatch
):
    def invalid_response(*args, **kwargs):
        raise ValueError("Citation does not match supplied passage")

    monkeypatch.setattr(pipeline, "prepare_generation_response", invalid_response)

    def answer(question, **kwargs):
        pipeline.build_answer_input(question, fake_pipeline.passages, language="en")
        pipeline.prepare_generation_response(
            fake_pipeline.response, fake_pipeline.passages, language="en"
        )

    wrapped = wrap_answer_with_capture(answer, tmp_path)
    with pytest.raises(ValueError, match="Citation"):
        wrapped("Frozen question?", language="en")

    assert read(tmp_path / "input.json") == fake_pipeline.messages
    assert read(tmp_path / "response.json")["response"]["id"] == "resp-one"


def test_existing_capture_refuses_a_second_call_before_provider_response(
    tmp_path: Path, fake_pipeline
):
    provider_calls = []

    def answer(question, **kwargs):
        pipeline.build_answer_input(question, fake_pipeline.passages, language="en")
        provider_calls.append(1)
        return {"answer": "example"}

    wrapped = wrap_answer_with_capture(answer, tmp_path)
    wrapped("Frozen question?", language="en")
    with pytest.raises(FileExistsError):
        wrapped("Frozen question?", language="en")

    assert provider_calls == [1]
