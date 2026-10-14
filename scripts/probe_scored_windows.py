import json
import sys
from math import isclose, isfinite
from pathlib import Path
from time import perf_counter

from transformers import AutoModelForSequenceClassification, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    sys.path.insert(0, str(ROOT / "src"))
    from knowledge_copilot.retrieval.rerank_windows import prepare_rerank_windows
    from knowledge_copilot.retrieval.reranker import score_windows, select_best_window

    config = json.loads(
        (ROOT / "configs/reranker.v1.json").read_text(encoding="utf-8")
    )
    tokenizer = AutoTokenizer.from_pretrained(
        config["model_id"], revision=config["revision"],
        use_fast=True, trust_remote_code=False,
    )
    model = AutoModelForSequenceClassification.from_pretrained(
        config["model_id"], revision=config["revision"],
        use_safetensors=True, trust_remote_code=False,
    ).to("cpu")

    query = "Which planet is called the Red Planet?"
    passage = (
        "A telescope records objects in the night sky. " * 250
        + "Mars is called the Red Planet."
    )
    windows = prepare_rerank_windows(
        tokenizer, query, passage,
        max_sequence_tokens=config["max_sequence_tokens"],
        overlap_tokens=config["window_overlap_tokens"],
    )
    before = [dict(window) for window in windows]
    runs = []

    for batch_size in (1, config["batch_size"]):
        started = perf_counter()
        scored = score_windows(
            model, tokenizer, query, windows,
            batch_size=batch_size,
            max_sequence_tokens=config["max_sequence_tokens"],
        )
        elapsed_ms = (perf_counter() - started) * 1000

        assert len(scored) == len(windows)
        assert windows == before
        for original, result in zip(windows, scored, strict=True):
            assert result is not original
            assert {key: value for key, value in result.items() if key != "score"} == original
            assert isfinite(result["score"])
            assert result["text"] == passage[result["char_start"]:result["char_end"]]

        best = select_best_window(scored)
        assert best["score"] == max(window["score"] for window in scored)
        runs.append(scored)

        print(f"\nBatch size: {batch_size}")
        print(f"Scored windows: {len(scored)}")
        print(f"Scoring time (ms): {elapsed_ms:.3f}")
        for position, window in enumerate(scored, start=1):
            print(f"Window {position}: score={window['score']:.6f}, characters={window['char_start']}:{window['char_end']}")
        print(f"Best window characters: {best['char_start']}:{best['char_end']}")
        print(f"Best window preview: {best['text'][:100]!r}")

    for single, batched in zip(runs[0], runs[1], strict=True):
        assert isclose(single["score"], batched["score"], rel_tol=1e-4, abs_tol=1e-4)

    assert score_windows(model, tokenizer, query, []) == []
    print("\nScored window and batching checks passed.")


if __name__ == "__main__":
    main()
