import json
from importlib.metadata import version
from pathlib import Path
from time import perf_counter

import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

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
    model = AutoModelForSequenceClassification.from_pretrained(
        config["model_id"],
        revision=config["revision"],
        use_safetensors=True,
        trust_remote_code=False,
    )
    model.to("cpu")
    model.eval()
    load_ms = (perf_counter() - started) * 1000

    print(f"PyTorch: {version('torch')}")
    print(f"Transformers: {version('transformers')}")
    print(f"Device: {next(model.parameters()).device}")
    print(f"CPU threads: {torch.get_num_threads()}")
    print(f"Model load time (ms): {load_ms:.3f}")

    examples = [
        (
            "EN",
            "Which planet is called the Red Planet?",
            [
                "Mars is called the Red Planet.",
                "Jupiter is a giant planet.",
            ],
        ),
        (
            "FR",
            "Quelle planète est appelée la planète rouge ?",
            [
                "Mars est surnommée la planète rouge.",
                "Jupiter est une planète géante.",
            ],
        ),
    ]

    for language, query, passages in examples:
        features = tokenizer(
            [query] * len(passages),
            passages,
            add_special_tokens=True,
            padding=True,
            truncation=False,
            return_tensors="pt",
        )

        assert features["input_ids"].shape[1] <= config["max_sequence_tokens"]

        started = perf_counter()
        with torch.inference_mode():
            logits = model(**features).logits
        inference_ms = (perf_counter() - started) * 1000

        assert tuple(logits.shape) == (len(passages), 1)
        assert torch.isfinite(logits).all().item()
        scores = logits[:, 0].tolist()

        print(f"\nLanguage: {language}")
        print(f"Batch inference time (ms): {inference_ms:.3f}")
        for position, (passage, score) in enumerate(
            zip(passages, scores, strict=True),
            start=1,
        ):
            print(f"{position}. score={score:.6f} | {passage}")

        ranked_positions = sorted(
            range(len(scores)),
            key=lambda position: (-scores[position], position),
        )
        print(
            f"Ranked passage positions: {[position + 1 for position in ranked_positions]}"
        )

    print("\nLocal reranker inference checks passed.")


if __name__ == "__main__":
    main()
