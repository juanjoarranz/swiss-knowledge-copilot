"""Compare two prompts on fixed, reviewed development inputs."""

import argparse
import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter
from uuid import uuid4

from openai import OpenAIError

from backend.app.main import MAX_OUTPUT_TOKENS
from knowledge_copilot.generation.prompt import answer_text_format, build_answer_input
from knowledge_copilot.generation.provider import MODEL, request_generation_once
from knowledge_copilot.generation.response import prepare_generation_response
from knowledge_copilot.retrieval.embeddings import create_embedding_client

ROOT = Path(__file__).resolve().parents[1]
CAPTURES = ROOT / "data/eval/results/answer-evaluation.v2"
BUNDLE = ROOT / "data/derived/vector-index.a.v2"
EVIDENCE = ROOT / ".scratch/flagship-v1-public-demo/quality-runs"
USAGE = ROOT / "data/eval/results/api-usage.v1.jsonl"
CASES = (
    ("dev-001", "complete", 1),
    ("dev-002", "complete", 1),
    ("dev-004", "partial", 1),
    ("dev-005", "abstention", 3),
    ("seed-017", "abstention", 3),
    ("dev-010", "abstention", 1),
)


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def fingerprint(value):
    canonical = json.dumps(value, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def make_plan(versions):
    baseline, candidate = versions
    rows = {row["retrieval_id"]: row for row in load_json(BUNDLE / "rows.json")}
    bundle_fingerprint = load_json(BUNDLE / "manifest.json")["input_fingerprint"]
    reranker = load_json(ROOT / "configs/reranker.v1.json")
    cases = []
    for question_id, expected, trials in CASES:
        capture = CAPTURES / question_id / "input.json"
        record = load_json(CAPTURES / f"{question_id}.result.json")
        retrieval = record["result"]["retrieval"]
        if (
            record["split"] != "development"
            or retrieval["corpus_version"] != "v2"
            or retrieval["strategy"] != "a"
            or retrieval["path"] != "reranked"
            or retrieval["reranker_config"] != reranker
        ):
            raise ValueError(f"Unexpected development configuration: {question_id}")

        _, user_message = load_json(capture)
        data = json.loads(user_message["content"])
        question = data["question"]
        language = data["answer_language"]
        passages = data["passages"]
        if not passages or not all(
            rows.get(p["retrieval_id"], {}).get("text") == p["text"] for p in passages
        ):
            raise ValueError(f"Captured passages differ from the bundle: {question_id}")

        messages = {
            version: build_answer_input(
                question, passages, language=language, prompt_version=version
            )
            for version in versions
        }
        if (
            messages[baseline][1] != messages[candidate][1]
            or messages[baseline][0] == messages[candidate][0]
        ):
            raise ValueError(f"Comparison inputs are not matched: {question_id}")
        if json.loads(messages[baseline][1]["content"]) != data:
            raise ValueError(f"Captured question or passages changed: {question_id}")

        cases.append(
            {
                "case": question_id,
                "expected": expected,
                "trials_per_version": trials,
                "capture": capture.relative_to(ROOT).as_posix(),
                "capture_bundle_fingerprint": retrieval["input_fingerprint"],
                "input_fingerprint": fingerprint(data),
                "language": language,
                "passages": passages,
                "messages": messages,
            }
        )
    return {
        "prompt_versions": versions,
        "model": MODEL,
        "reasoning_effort": "none",
        "max_output_tokens": MAX_OUTPUT_TOKENS,
        "text_format": answer_text_format(),
        "installed_bundle_fingerprint": bundle_fingerprint,
        "reranker": reranker,
        "cases": cases,
    }


def run_plan(plan, output_dir):
    env_path = ROOT / ".env"
    baseline, candidate = plan["prompt_versions"]
    with (
        create_embedding_client(env_path if env_path.is_file() else None) as client,
        (output_dir / "attempts.jsonl").open("x", encoding="utf-8") as attempts,
    ):
        assert client.max_retries == 0
        for case in plan["cases"]:
            for trial in range(1, case["trials_per_version"] + 1):
                versions = (baseline, candidate) if trial % 2 else (candidate, baseline)
                for version in versions:
                    record = {
                        "case": case["case"],
                        "trial": trial,
                        "prompt_version": version,
                        "expected": case["expected"],
                        "input_fingerprint": case["input_fingerprint"],
                        "messages_fingerprint": fingerprint(case["messages"][version]),
                    }
                    started = perf_counter()
                    try:
                        response = request_generation_once(
                            client,
                            case["messages"][version],
                            text_format=plan["text_format"],
                            usage_path=USAGE,
                            max_output_tokens=plan["max_output_tokens"],
                        )
                        record["response_model"] = response.model
                        record["response_id"] = response.id
                        prepared = prepare_generation_response(
                            response,
                            case["passages"],
                            language=case["language"],
                        )
                        record["answer"] = prepared["answer"]
                        record["observed"] = prepared["answer"]["status"]
                    except (OpenAIError, RuntimeError, ValueError, OSError) as error:
                        record["observed"] = "controlled_error"
                        record["error_type"] = type(error).__name__
                    record["elapsed_ms"] = round((perf_counter() - started) * 1_000)
                    attempts.write(json.dumps(record, ensure_ascii=False) + "\n")
                    attempts.flush()
                    print(
                        f"{case['case']} {version} {trial}: "
                        f"{record['observed']} (expected {case['expected']})"
                    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Make real provider calls and record the bounded comparison",
    )
    parser.add_argument(
        "--candidate-version",
        choices=("v2", "v3", "v4"),
        default="v2",
        help="Compare the candidate with the immediately previous version",
    )
    args = parser.parse_args()
    baseline = {"v2": "v1", "v3": "v2", "v4": "v3"}[args.candidate_version]
    plan = make_plan((baseline, args.candidate_version))
    total = sum(case["trials_per_version"] for case in plan["cases"]) * 2
    for case in plan["cases"]:
        print(
            f"{case['case']}: {len(case['passages'])} fixed passages, "
            f"{case['trials_per_version']} trial(s) per version"
        )

    print(
        f"Plan ({baseline} vs {args.candidate_version}): "
        f"{total} generations and up to {total} input-token counts"
    )
    if not args.execute:
        print("Dry run: no provider client created")
        return

    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    output_dir = EVIDENCE / f"{stamp}-{uuid4().hex[:8]}"
    output_dir.mkdir(parents=True, exist_ok=False)
    (output_dir / "plan.json").write_text(
        json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Evidence: {output_dir.relative_to(ROOT).as_posix()}", flush=True)
    run_plan(plan, output_dir)


if __name__ == "__main__":
    main()
