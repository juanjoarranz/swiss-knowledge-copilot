"""Exercise the executable terminal boundary without API or model access."""

import importlib.util
import runpy
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from knowledge_copilot.generation import rerank_backend, runtime
from knowledge_copilot.retrieval import embeddings

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = PROJECT_ROOT / "scripts/answer_question.py"
QUESTION = "What do the consulted passages substantiate?"


def arguments(path="bm25"):
    return [
        "--question", QUESTION,
        "--language", "en",
        "--strategy", "a",
        "--retrieval-path", path,
    ]


@pytest.fixture
def result():
    return {
        "question": QUESTION,
        "language": "en",
        "answer": {
            "status": "abstention",
            "language": "en",
            "claims": [],
            "unsupported_parts": [],
            "caveats": [],
            "abstention_reason": "The consulted passages provide insufficient evidence.",
            "needs_legal_disclaimer": False,
        },
        "passages": [],
    }


@pytest.fixture
def wiring(monkeypatch, result):
    answer = Mock(return_value=result)
    client_factory = Mock(side_effect=AssertionError("Unexpected real client creation"))
    rerank_factory = Mock(side_effect=AssertionError("Unexpected model loading"))
    monkeypatch.setattr(runtime, "answer_question", answer)
    monkeypatch.setattr(embeddings, "create_embedding_client", client_factory)
    monkeypatch.setattr(rerank_backend, "load_rerank_operation", rerank_factory)
    return SimpleNamespace(
        answer=answer,
        client_factory=client_factory,
        rerank_factory=rerank_factory,
    )


@pytest.fixture
def entry(wiring):
    spec = importlib.util.spec_from_file_location("generation_entrypoint_under_test", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_import_does_not_answer_load_models_or_create_clients(entry, wiring, capsys):
    assert callable(entry.main)
    wiring.answer.assert_not_called()
    wiring.client_factory.assert_not_called()
    wiring.rerank_factory.assert_not_called()
    assert capsys.readouterr() == ("", "")


@pytest.mark.parametrize("path", ["bm25", "vector", "rrf", "reranked"])
def test_terminal_routes_reach_runtime_with_the_real_factories(entry, wiring, capsys, path):
    assert entry.main(arguments(path)) == 0
    wiring.answer.assert_called_once_with(
        QUESTION,
        root=PROJECT_ROOT,
        client_factory=wiring.client_factory,
        rerank_factory=wiring.rerank_factory,
        language="en",
        strategy="a",
        corpus_version="v2",
        retrieval_path=path,
        doc_id=None,
        source_language=None,
        publisher=None,
        max_output_tokens=2048,
    )
    wiring.client_factory.assert_not_called()
    wiring.rerank_factory.assert_not_called()
    captured = capsys.readouterr()
    assert "Abstention" in captured.out
    assert QUESTION in captured.out
    assert captured.err == ""


def test_explicit_options_reach_runtime_and_width_stays_in_the_terminal(
    entry, wiring, result, capsys,
):
    result["language"] = result["answer"]["language"] = "fr"
    argv = [
        "--question", QUESTION,
        "--language", "fr",
        "--strategy", "b",
        "--retrieval-path", "reranked",
        "--doc-id", "fadp",
        "--source-language", "en",
        "--publisher", "Example Publisher",
        "--max-output-tokens", "512",
        "--width", "48",
    ]
    assert entry.main(argv) == 0
    wiring.answer.assert_called_once_with(
        QUESTION,
        root=PROJECT_ROOT,
        client_factory=wiring.client_factory,
        rerank_factory=wiring.rerank_factory,
        language="fr",
        strategy="b",
        corpus_version="v2",
        retrieval_path="reranked",
        doc_id="fadp",
        source_language="en",
        publisher="Example Publisher",
        max_output_tokens=512,
    )
    captured = capsys.readouterr()
    assert "Statut: Abstention" in captured.out
    assert all(len(line) <= 48 for line in captured.out.splitlines())
    assert captured.err == ""


def test_main_without_argv_uses_the_process_arguments(entry, wiring, monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", [str(SCRIPT), *arguments("vector")])
    assert entry.main() == 0
    assert wiring.answer.call_args.kwargs["retrieval_path"] == "vector"
    assert capsys.readouterr().err == ""


def test_project_root_is_independent_of_the_working_directory(
    entry, wiring, monkeypatch, tmp_path, capsys,
):
    monkeypatch.chdir(tmp_path)
    assert entry.main(arguments()) == 0
    assert wiring.answer.call_args.kwargs["root"] == PROJECT_ROOT
    assert capsys.readouterr().err == ""


def test_help_never_starts_runtime_or_factories(entry, wiring, capsys):
    with pytest.raises(SystemExit) as exc:
        entry.main(["--help"])
    assert exc.value.code == 0
    wiring.answer.assert_not_called()
    wiring.client_factory.assert_not_called()
    wiring.rerank_factory.assert_not_called()
    captured = capsys.readouterr()
    assert "--question" in captured.out
    assert "--retrieval-path" in captured.out
    assert captured.err == ""


def test_missing_arguments_exit_before_runtime(entry, wiring, capsys):
    with pytest.raises(SystemExit) as exc:
        entry.main([])
    assert exc.value.code == 2
    wiring.answer.assert_not_called()
    assert capsys.readouterr().err


@pytest.mark.parametrize("error_type", [ValueError, RuntimeError, OSError])
def test_runtime_failures_preserve_the_terminal_error_exit(
    entry, wiring, capsys, error_type,
):
    wiring.answer.side_effect = error_type("Synthetic operational failure")
    assert entry.main(arguments()) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "Synthetic operational failure" in captured.err


def test_executable_guard_exits_successfully_for_help(wiring, monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", [str(SCRIPT), "--help"])
    with pytest.raises(SystemExit) as exc:
        runpy.run_path(str(SCRIPT), run_name="__main__")
    assert exc.value.code == 0
    wiring.answer.assert_not_called()
    assert "--question" in capsys.readouterr().out


def test_executable_guard_returns_a_nonzero_process_exit_on_failure(
    wiring, monkeypatch, capsys,
):
    wiring.answer.side_effect = RuntimeError("Synthetic operational failure")
    monkeypatch.setattr(sys, "argv", [str(SCRIPT), *arguments()])
    with pytest.raises(SystemExit) as exc:
        runpy.run_path(str(SCRIPT), run_name="__main__")
    assert exc.value.code == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "Synthetic operational failure" in captured.err
