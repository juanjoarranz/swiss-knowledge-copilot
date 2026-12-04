"""Download the pinned reranker tokenizer and weights into the local Hugging Face cache."""

import json
from pathlib import Path

from huggingface_hub import snapshot_download

CONFIG_PATH = Path("configs/reranker.v1.json")

ALLOW_PATTERNS = [
    "config.json",
    "model.safetensors",
    "sentencepiece.bpe.model",
    "special_tokens_map.json",
    "tokenizer.json",
    "tokenizer_config.json",
]


def main() -> None:
    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    snapshot_download(
        repo_id=config["model_id"],
        revision=config["revision"],
        allow_patterns=ALLOW_PATTERNS,
    )


if __name__ == "__main__":
    main()
