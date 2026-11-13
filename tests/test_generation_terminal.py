"""Terminal argument and output contract with an injected answer operation."""

from copy import deepcopy
from unittest.mock import Mock

import pytest
from openai import OpenAIError

from knowledge_copilot.generation.rendering import render_answer
from knowledge_copilot.generation.terminal import terminal_main

QUESTION = "What does the corpus substantiate?"


def arguments(**overrides):
    values = {
        "question": QUESTION, "language": "en",
        "strategy": "a", "retrieval_path": "reranked",
    }
    values.update(overrides)
    return [item for key, value in values.items() for item in ("--" + key.replace("_", "-"), value)]


@pytest.fixture
def result():
    return {
        "question": QUESTION, "language": "en",
        "answer": {
            "status": "abstention", "language": "en", "claims": [],
            "unsupported_parts": [], "caveats": [],
            "abstention_reason": "The consulted passages provide insufficient evidence.",
            "needs_legal_disclaimer": False,
        },
        "passages": [],
        "context": {
            "selected_retrieval_ids": [], "excluded": [],
            "source_tokens_upper_bound": 0,
            "source_token_count_method": "responses.input_tokens.count",
            "max_passages": 8, "max_source_tokens": 6000,
        },
        "generation": {
            "requested_model": "gpt-6-luna", "response_model": "gpt-6-luna",
            "response_id": "resp-offline", "reasoning_effort": "none",
            "max_output_tokens": 2048, "answer_format_name": "auditable_answer_v1",
        },
    }


def test_calls_the_answer_operation_once_and_prints_the_rendered_result(result, capsys):
    answer_question = Mock(return_value=result)
    before = deepcopy(result)
    code = terminal_main(arguments(), answer_question=answer_question)
    answer_question.assert_called_once_with(
        QUESTION, language="en", strategy="a", retrieval_path="reranked",
        corpus_version="v2", doc_id=None, source_language=None,
        publisher=None, max_output_tokens=2048,
    )
    assert code == 0
    assert result == before
    captured = capsys.readouterr()
    assert captured.out == render_answer(result, width=100)
    assert captured.err == ""


def test_explicit_filters_and_output_allowance_reach_the_answer_operation(result, capsys):
    answer_question = Mock(return_value=result)
    argv = arguments(
        strategy="b", retrieval_path="vector", doc_id="fadp",
        source_language="fr", publisher="Example Publisher", max_output_tokens="512",
    )
    assert terminal_main(argv, answer_question=answer_question) == 0
    answer_question.assert_called_once_with(
        QUESTION, language="en", strategy="b", retrieval_path="vector",
        corpus_version="v2",
        doc_id="fadp", source_language="fr", publisher="Example Publisher",
        max_output_tokens=512,
    )
    assert capsys.readouterr().err == ""


@pytest.mark.parametrize("path", ["bm25", "vector", "rrf", "reranked"])
def test_all_existing_retrieval_paths_can_be_requested(result, capsys, path):
    answer_question = Mock(return_value=result)
    assert terminal_main(arguments(retrieval_path=path), answer_question=answer_question) == 0
    assert answer_question.call_args.kwargs["retrieval_path"] == path
    capsys.readouterr()


def test_frozen_v1_remains_an_explicit_terminal_option(result, capsys):
    answer_question = Mock(return_value=result)
    assert terminal_main(
        arguments(corpus_version="v1"), answer_question=answer_question
    ) == 0
    assert answer_question.call_args.kwargs["corpus_version"] == "v1"
    capsys.readouterr()


@pytest.mark.parametrize("language, source_language", [("en", "fr"), ("fr", "en")])
def test_answer_language_and_source_filter_remain_independent(
    result, capsys, language, source_language,
):
    result["language"] = result["answer"]["language"] = language
    answer_question = Mock(return_value=result)
    assert terminal_main(
        arguments(language=language, source_language=source_language),
        answer_question=answer_question,
    ) == 0
    assert answer_question.call_args.kwargs["language"] == language
    assert answer_question.call_args.kwargs["source_language"] == source_language
    # A valid Abstention is a successful application result, not an error exit.
    assert "Abstention" in capsys.readouterr().out


@pytest.mark.parametrize("missing", ["question", "language", "strategy", "retrieval_path"])
def test_question_language_strategy_and_retrieval_path_are_required(missing, capsys):
    argv = arguments()
    index = argv.index("--" + missing.replace("_", "-"))
    del argv[index:index + 2]
    answer_question = Mock()
    with pytest.raises(SystemExit) as exc:
        terminal_main(argv, answer_question=answer_question)
    assert exc.value.code == 2
    answer_question.assert_not_called()
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "usage:" in captured.err.lower()


@pytest.mark.parametrize(
    "flag, value",
    [("language", "de"), ("strategy", "c"), ("retrieval_path", "unknown"),
     ("source_language", "de"), ("width", "0"), ("width", "-1"), ("width", "wide"),
     ("max_output_tokens", "0"), ("max_output_tokens", "-1"),
     ("max_output_tokens", "128001"), ("max_output_tokens", "many"),
     ("question", ""), ("question", " \n\t")],
)
def test_invalid_arguments_are_rejected_before_answering(flag, value, capsys):
    answer_question = Mock()
    with pytest.raises(SystemExit) as exc:
        terminal_main(arguments(**{flag: value}), answer_question=answer_question)
    assert exc.value.code == 2
    answer_question.assert_not_called()
    assert capsys.readouterr().err


def test_help_never_starts_the_answer_operation(capsys):
    answer_question = Mock()
    with pytest.raises(SystemExit) as exc:
        terminal_main(["--help"], answer_question=answer_question)
    assert exc.value.code == 0
    answer_question.assert_not_called()
    captured = capsys.readouterr()
    assert "--question" in captured.out
    assert "--retrieval-path" in captured.out
    assert captured.err == ""


def test_an_empty_command_reports_usage_without_answering(capsys):
    answer_question = Mock()
    with pytest.raises(SystemExit) as exc:
        terminal_main([], answer_question=answer_question)
    assert exc.value.code == 2
    answer_question.assert_not_called()
    assert capsys.readouterr().err


@pytest.mark.parametrize(
    "error",
    [ValueError("Invalid source provenance"), RuntimeError("Budget unavailable"),
     OSError("Usage ledger unavailable"), OpenAIError("Provider unavailable")],
)
def test_operational_failures_go_to_stderr_and_never_become_abstentions(error, capsys):
    answer_question = Mock(side_effect=error)
    code = terminal_main(arguments(), answer_question=answer_question)
    assert code == 1
    assert answer_question.call_count == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert str(error) in captured.err
    assert "Abstention" not in captured.err


def test_width_only_controls_presentation(result, capsys):
    answer_question = Mock(return_value=result)
    assert terminal_main(arguments(width="48"), answer_question=answer_question) == 0
    assert "width" not in answer_question.call_args.kwargs
    captured = capsys.readouterr()
    assert captured.out == render_answer(result, width=48)
    assert all(len(line) <= 48 for line in captured.out.splitlines())


def test_question_whitespace_is_preserved_after_nonempty_validation(result, capsys):
    question = "  What does the corpus substantiate?  "
    result["question"] = question
    answer_question = Mock(return_value=result)
    assert terminal_main(arguments(question=question), answer_question=answer_question) == 0
    assert answer_question.call_args.args == (question,)
    capsys.readouterr()


def test_keyboard_interrupt_is_not_swallowed_as_an_operational_error():
    answer_question = Mock(side_effect=KeyboardInterrupt)
    with pytest.raises(KeyboardInterrupt):
        terminal_main(arguments(), answer_question=answer_question)
