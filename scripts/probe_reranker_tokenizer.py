import json
import platform
from importlib.metadata import version
from pathlib import Path
from time import perf_counter

from transformers import AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    config = json.loads((ROOT / "configs/reranker.v1.json").read_text(encoding="utf-8"))

    started = perf_counter()
    tokenizer = AutoTokenizer.from_pretrained(
        config["model_id"],
        revision=config["revision"],
        use_fast=True,
        trust_remote_code=False,
    )
    load_ms = (perf_counter() - started) * 1000

    assert tokenizer.is_fast
    assert tokenizer.model_max_length == config["max_sequence_tokens"]

    print(f"Python: {platform.python_version()}")
    print(f"Transformers: {version('transformers')}")
    print(f"Tokenizers: {version('tokenizers')}")
    print(f"Tokenizer class: {type(tokenizer).__name__}")
    print(f"Tokenizer load time (ms): {load_ms:.3f}")

    examples = [
        (
            "EN",
            "What information is required?",
            "The report describes information provided to public authorities.",
        ),
        (
            "FR",
            "Quelles informations sont nécessaires ?",
            "Le rapport décrit les informations fournies aux autorités publiques.",
        ),
        (
            "LONG",
            "What information is required?",
            "Information about public authorities and data protection. " * 300,
        ),
    ]

    special_tokens = tokenizer.num_special_tokens_to_add(pair=True)

    for label, query, passage in examples:
        query_ids = tokenizer(
            query,
            add_special_tokens=False,
            truncation=False,
            verbose=False,
        )["input_ids"]

        passage_encoding = tokenizer(
            passage,
            add_special_tokens=False,
            truncation=False,
            return_offsets_mapping=True,
            verbose=False,
        )

        pair_ids = tokenizer(
            query,
            passage,
            add_special_tokens=True,
            truncation=False,
            verbose=False,
        )["input_ids"]

        passage_ids = passage_encoding["input_ids"]
        offsets = passage_encoding["offset_mapping"]

        assert len(offsets) == len(passage_ids)
        assert all(0 <= start <= end <= len(passage) for start, end in offsets)
        assert len(pair_ids) == len(query_ids) + len(passage_ids) + special_tokens

        fits = len(pair_ids) <= config["max_sequence_tokens"]

        print(f"\nExample: {label}")
        print(f"Query tokens: {len(query_ids)}")
        print(f"Passage tokens: {len(passage_ids)}")
        print(f"Special tokens: {special_tokens}")
        print(f"Combined tokens: {len(pair_ids)}")
        print(f"Fits model limit: {fits}")
        print(
            f"First passage tokens: {tokenizer.convert_ids_to_tokens(passage_ids[:8])}"
        )
        print(f"First passage offsets: {offsets[:8]}")

        assert fits == (label != "LONG")

    print("\nReal tokenizer checks passed.")


if __name__ == "__main__":
    main()
