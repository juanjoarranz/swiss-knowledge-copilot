import hashlib
import json
from math import ceil
from pathlib import Path

import tiktoken

from knowledge_copilot.corpus.storage import read_source_units
from knowledge_copilot.retrieval.fragmentation import validate_retrieval_units
from knowledge_copilot.retrieval.storage import read_retrieval_units


def verify_hash(path: Path, expected: str) -> None:
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    if actual != expected:
        raise ValueError(f"SHA-256 mismatch for {path}: {actual} != {expected}")


def percentile(values: list[int], percent: int) -> int:
    if not values or not 0 < percent <= 100:
        raise ValueError("Expected nonempty values and 0 < percent <= 100")
    ordered = sorted(values)
    return ordered[ceil(percent * len(ordered) / 100) - 1]


def distribution(values: list[int]) -> str:
    return (
        f"{percentile(values, 50):,} / " f"{percentile(values, 95):,} / {max(values):,}"
    )


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    derived = root / "data/derived"
    manifest = json.loads(
        (derived / "retrieval-units.v1.manifest.json").read_text(encoding="utf-8")
    )
    source_path = derived / "source-units.v1.jsonl"
    verify_hash(source_path, manifest["inputs"]["source_units_sha256"])
    verify_hash(
        derived / "source-units.v1.manifest.json",
        manifest["inputs"]["source_units_manifest_sha256"],
    )
    sources = read_source_units(source_path)
    encoding = tiktoken.get_encoding("cl100k_base")
    totals: dict[str, tuple[int, int]] = {}
    rows: list[str] = []

    for strategy in ("a", "b"):
        output = manifest["outputs"][strategy]
        path = root / output["file"]
        verify_hash(path, output["sha256"])
        parts = read_retrieval_units(path)
        validate_retrieval_units(sources, parts)
        if not parts or len(parts) != output["retrieval_units"]:
            raise ValueError(f"Invalid Retrieval Unit count for strategy {strategy}")

        characters = [len(part.text) for part in parts]
        tokens = [len(encoding.encode(part.text)) for part in parts]
        totals[strategy] = (sum(characters), sum(tokens))
        rows.append(
            f"| {strategy.upper()} | {len(parts):,} | {totals[strategy][1]:,} | "
            f"{distribution(characters)} | {distribution(tokens)} |"
        )

    print(
        "| Strategy | Units | Total tokens | "
        "Characters P50 / P95 / max | Tokens P50 / P95 / max |"
    )
    print("| --- | ---: | ---: | ---: | ---: |")
    print("\n".join(rows))
    print("Repeated characters in B:", totals["b"][0] - totals["a"][0])
    print("Additional measured tokens in B:", totals["b"][1] - totals["a"][1])
    print("Persisted provenance and distribution checks passed")


if __name__ == "__main__":
    main()
