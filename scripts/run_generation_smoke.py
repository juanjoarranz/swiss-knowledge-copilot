"""Run the learner's terminal entry point once and retain development evidence.

Arguments are forwarded unchanged to scripts/answer_question.py. A valid
question makes real API calls. This harness adds captures, never retries.
"""

import hashlib
import json
import runpy
import sys
import traceback
from contextlib import redirect_stderr, redirect_stdout
from datetime import UTC, datetime
from io import StringIO
from pathlib import Path
from time import perf_counter
from unittest.mock import patch
from uuid import uuid4

from knowledge_copilot.generation import pipeline, runtime

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_PARENT = ROOT / "data/eval/results/generation-smokes"


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    started_at = datetime.now(UTC)
    folder = OUTPUT_PARENT / (
        started_at.strftime("%Y%m%dT%H%M%SZ") + "-" + uuid4().hex[:8]
    )
    folder.mkdir(parents=True, exist_ok=False)

    def save(name, value):
        with (folder / name).open("x", encoding="utf-8") as stream:
            json.dump(value, stream, ensure_ascii=False, indent=2)
            stream.write("\n")

    original_answer = runtime.answer_question
    original_input = pipeline.build_answer_input
    original_prepare = pipeline.prepare_generation_response
    options = {}
    result = None

    def capture_input(*args, **kwargs):
        messages = original_input(*args, **kwargs)
        save("input.json", messages)
        return messages

    def capture_response(response, passages, *, language):
        save("capture.json", {
            "schema_version": "generation-quote-diagnostic.v1",
            "created_at_utc": datetime.now(UTC).isoformat(),
            **options,
            "language": language,
            "response": response.model_dump(mode="json", by_alias=True),
            "passages": passages,
        })
        return original_prepare(response, passages, language=language)

    def capture_answer(question, **kwargs):
        nonlocal result
        options.update(question=question)
        for key in (
            "language", "strategy", "corpus_version", "retrieval_path", "doc_id",
            "source_language", "publisher", "max_output_tokens",
        ):
            options[key] = kwargs.get(key)
        result = original_answer(question, **kwargs)
        return result

    stdout = StringIO()
    stderr = StringIO()
    code = 1
    started = perf_counter()
    print("Mode: one terminal run; API usage is recorded by the application.")
    print("Artifacts:", folder)
    with (
        patch.object(runtime, "answer_question", side_effect=capture_answer),
        patch.object(pipeline, "build_answer_input", side_effect=capture_input),
        patch.object(pipeline, "prepare_generation_response", side_effect=capture_response),
        redirect_stdout(stdout),
        redirect_stderr(stderr),
    ):
        try:
            entry = runpy.run_path(str(ROOT / "scripts/answer_question.py"))
            code = entry["main"](argv)
        except SystemExit as error:
            code = error.code if isinstance(error.code, int) else 0
        except (ValueError, RuntimeError, OSError):
            traceback.print_exc()
            code = 1
        finally:
            elapsed_ms = (perf_counter() - started) * 1000
            (folder / "stdout.txt").write_text(stdout.getvalue(), encoding="utf-8")
            (folder / "stderr.txt").write_text(stderr.getvalue(), encoding="utf-8")
            if result is not None:
                save("result.json", result)
            save("run.json", {
                "schema_version": "generation-smoke.v1",
                "started_at_utc": started_at.isoformat(),
                "argv": argv,
                "python_version": sys.version.split()[0],
                "uv_lock_sha256": hashlib.sha256((ROOT / "uv.lock").read_bytes()).hexdigest(),
                "exit_code": code,
                "end_to_end_latency_ms": elapsed_ms,
                "response_captured": (folder / "capture.json").is_file(),
                "result_captured": result is not None,
            })

    print(stdout.getvalue(), end="")
    print(stderr.getvalue(), end="", file=sys.stderr)
    print("Exit code:", code)
    print("End-to-end latency (ms):", round(elapsed_ms, 2))
    print("Artifacts:", folder)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
