"""Check the paid-run capture harness using a synthetic terminal/runtime."""

import importlib.util
import json
import sys
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def app(monkeypatch, tmp_path):
    spec = importlib.util.spec_from_file_location(
        "generation_smoke_under_test", ROOT / "scripts/run_generation_smoke.py"
    )
    smoke = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(smoke)
    monkeypatch.setattr(smoke, "OUTPUT_PARENT", tmp_path)
    answer = {
        "status": "complete", "language": "fr",
        "claims": [{
            "text": "Les données sont protégées.",
            "evidence": [{"citation_id": "S1", "quote": "données personnelles"}],
        }],
        "unsupported_parts": [], "caveats": [], "abstention_reason": None,
        "needs_legal_disclaimer": False,
    }
    response = SimpleNamespace(
        status="completed",
        output=[SimpleNamespace(
            type="message", role="assistant", status="completed",
            content=[SimpleNamespace(type="output_text", text=json.dumps(answer))],
        )],
        model_dump=Mock(return_value={"status": "completed", "output_text": json.dumps(answer)}),
    )
    passages = [{"citation_id": "S1", "text": "Les données \npersonnelles sont protégées."}]
    original_prepare = smoke.pipeline.prepare_generation_response
    calls = []

    def fake_answer(question, **kwargs):
        calls.append((question, kwargs))
        smoke.pipeline.build_answer_input(question, passages, language="fr")
        prepared = smoke.pipeline.prepare_generation_response(response, passages, language="fr")
        return {"question": question, "language": "fr", **prepared, "passages": passages}

    def fake_entry(argv):
        result = smoke.runtime.answer_question(
            "Question française ?", language="fr", strategy="a", retrieval_path="bm25",
            doc_id=None, source_language=None, publisher=None, max_output_tokens=2048,
        )
        print("Synthetic terminal answer:", result["answer"]["status"])
        return 0

    entry = Mock(side_effect=fake_entry)
    monkeypatch.setattr(smoke.runtime, "answer_question", fake_answer)
    monkeypatch.setattr(smoke.runpy, "run_path", Mock(return_value={"main": entry}))
    return SimpleNamespace(
        smoke=smoke, entry=entry, response=response, passages=passages,
        output=tmp_path, calls=calls, prepare=original_prepare,
    )


def artifact_folder(app):
    [folder] = list(app.output.iterdir())
    return folder


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_success_captures_raw_response_prepared_result_input_and_terminal_output(app, capsys):
    before = deepcopy(app.passages)
    argv = ["--question", "Question française ?", "--language", "fr"]
    assert app.smoke.main(argv) == 0
    app.entry.assert_called_once_with(argv)
    folder = artifact_folder(app)
    capture = read(folder / "capture.json")
    result = read(folder / "result.json")
    assert capture["question"] == "Question française ?"
    raw = json.loads(capture["response"]["output_text"])
    assert raw["claims"][0]["evidence"][0]["quote"] == "données personnelles"
    assert result["answer"]["claims"][0]["evidence"][0]["quote"] == "données \npersonnelles"
    assert result["quote_alignments"][0]["method"] == "whitespace"
    assert read(folder / "input.json")[0]["role"] == "developer"
    assert "Synthetic terminal answer: complete" in (folder / "stdout.txt").read_text()
    assert (folder / "stderr.txt").read_text() == ""
    run = read(folder / "run.json")
    assert run["exit_code"] == 0
    assert run["response_captured"] is True
    assert run["result_captured"] is True
    assert run["end_to_end_latency_ms"] >= 0
    assert app.passages == before
    assert len(app.calls) == 1
    assert "Exit code: 0" in capsys.readouterr().out


def test_preparation_failure_preserves_the_raw_capture_and_failure_exit(app, monkeypatch, capsys):
    def fail_after_capture(*args, **kwargs):
        raise ValueError("Synthetic evidence failure")

    monkeypatch.setattr(app.smoke.pipeline, "prepare_generation_response", fail_after_capture)
    assert app.smoke.main(["--question", "Example"]) == 1
    folder = artifact_folder(app)
    assert (folder / "capture.json").is_file()
    assert not (folder / "result.json").exists()
    assert "Synthetic evidence failure" in (folder / "stderr.txt").read_text()
    assert read(folder / "run.json")["exit_code"] == 1
    assert len(app.calls) == 1
    assert "Synthetic evidence failure" in capsys.readouterr().err


@pytest.mark.parametrize("code", [0, 2])
def test_argument_parser_exits_do_not_start_runtime(app, capsys, code):
    app.entry.side_effect = SystemExit(code)
    assert app.smoke.main(["--help"] if code == 0 else []) == code
    folder = artifact_folder(app)
    run = read(folder / "run.json")
    assert run["exit_code"] == code
    assert run["response_captured"] is False
    assert run["result_captured"] is False
    assert app.calls == []
    capsys.readouterr()


def test_default_arguments_are_forwarded_from_sys_argv(app, monkeypatch, capsys):
    argv = ["--question", "Question française ?", "--language", "fr"]
    monkeypatch.setattr(sys, "argv", ["run_generation_smoke.py", *argv])
    assert app.smoke.main() == 0
    app.entry.assert_called_once_with(argv)
    assert len(app.calls) == 1
    capsys.readouterr()
