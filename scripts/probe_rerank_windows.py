import json
import sys
from itertools import pairwise
from pathlib import Path

from transformers import AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    # Locate project source when running in the isolated tokenizer environment.
    sys.path.insert(0, str(ROOT / "src"))
    from knowledge_copilot.retrieval.rerank_windows import prepare_rerank_windows

    config = json.loads(
        (ROOT / "configs/reranker.v1.json").read_text(encoding="utf-8")
    )
    tokenizer = AutoTokenizer.from_pretrained(
        config["model_id"],
        revision=config["revision"],
        use_fast=True,
        trust_remote_code=False,
    )

    examples = [
        ("EN", "What information is required?", "The report describes information."),
        ("FR", "Quelles informations sont nécessaires ?", "Le rapport décrit les informations."),
        (
            "LONG",
            "What information is required?",
            "Information about public authorities and data protection. " * 300,
        ),
    ]

    for label, query, passage in examples:
        windows = prepare_rerank_windows(
            tokenizer,
            query,
            passage,
            max_sequence_tokens=config["max_sequence_tokens"],
            overlap_tokens=config["window_overlap_tokens"],
        )

        assert windows
        assert len(windows) == 1 if label != "LONG" else len(windows) > 1
        print(f"\n{label}: {len(windows)} windows")

        for position, window in enumerate(windows, start=1):
            start, end = window["char_start"], window["char_end"]
            assert window["text"] == passage[start:end]
            measured_tokens = len(tokenizer(
                query,
                window["text"],
                truncation=False,
                verbose=False,
            )["input_ids"])
            assert measured_tokens == window["pair_tokens"]
            assert measured_tokens <= config["max_sequence_tokens"]
            print(
                f"Window {position}: tokens {window['token_start']}:{window['token_end']}, "
                f"characters {start}:{end}, pair tokens {measured_tokens}"
            )

        if label != "LONG":
            assert windows[0]["text"] == passage
        else:
            token_count = len(tokenizer(
                passage, add_special_tokens=False, truncation=False, verbose=False
            )["input_ids"])
            assert windows[0]["token_start"] == 0
            assert windows[-1]["token_end"] == token_count
            for previous, current in pairwise(windows):
                assert current["token_start"] == previous["token_end"] - config["window_overlap_tokens"]

    print("\nReal reranking window checks passed.")


if __name__ == "__main__":
    main()
