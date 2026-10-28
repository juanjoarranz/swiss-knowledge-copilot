"""Audit or freeze the human-reviewed Golden Set without running the system."""

import argparse
import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

from knowledge_copilot.corpus.manifest import read_manifest, verify_raw_files
from knowledge_copilot.corpus.storage import read_source_units
from knowledge_copilot.evaluation.golden import load_golden_batch
from knowledge_copilot.evaluation.golden_set import assemble_golden_set
from knowledge_copilot.evaluation.seed import load_seed

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = "data/eval/golden-set.v1.manifest.json"
SCHEMA_VERSION = "golden-set-freeze.v1"
SOURCE_PATH = "data/derived/source-units.v1.jsonl"
SOURCE_MANIFEST = "data/derived/source-units.v1.manifest.json"
HISTORICAL_SHA256 = {
    "data/eval/seed-questions.yaml": "428136971f8e9b0aa5eaefc3c5bfaa74479778829c79959bd676d80934075497",
    "data/eval/results/keyword-baseline.v1.yaml": "d3727c73b7209b524941b16f1e5a90e74a1463149e4eddd4006a6ca85285feaf",
    "docs/evaluation/keyword-baseline.md": "a0fc535863d6734cd7348ce55d812e926751a23039f2063d8d721485f33cc149",
}
SOURCE_SHA256 = "2d1f7161a32eeb569ef4307471e3fedfe053d93f5b0c6c45534fe92c6caed96f"
BATCHES = {
    "seed-annotations-001-010.v1.yaml": "development",
    "seed-annotations-011-020.v1.yaml": "development",
    "development-questions.v1.yaml": "development",
    "reserved-questions.v1.yaml": "reserved",
}
REVIEW_GROUPS = (
    ("seed", 1, 10), ("seed", 11, 20),
    ("development", 1, 5), ("development", 6, 10),
    ("reserved", 1, 5), ("reserved", 6, 10),
    ("reserved", 11, 15), ("reserved", 16, 20),
)
VALIDATION_PATHS = (
    ".gitattributes", "scripts/audit_golden_set.py",
    "src/knowledge_copilot/evaluation/golden.py",
    "src/knowledge_copilot/evaluation/golden_annotations.py",
    "src/knowledge_copilot/evaluation/golden_composition.py",
    "src/knowledge_copilot/evaluation/golden_evidence.py",
    "src/knowledge_copilot/evaluation/golden_set.py",
    "src/knowledge_copilot/evaluation/seed.py",
    "src/knowledge_copilot/corpus/manifest.py",
    "src/knowledge_copilot/corpus/schema.py",
    "src/knowledge_copilot/corpus/storage.py",
    "src/knowledge_copilot/utils/validations.py",
)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha256(value: dict) -> str:
    """Fingerprint parsed content independently of YAML anchors or formatting."""
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def read_approvals(path: Path, expected_ids: set[str]) -> list[str]:
    """Require one approved ledger entry per expected ID and checked review items."""
    text = path.read_text(encoding="utf-8")
    section = text.split("## Review ledger\n", 1)
    if len(section) != 2:
        raise ValueError(f"Review ledger not found: {path.name}")
    ledger = section[1].split("\n## ", 1)[0]
    table = [line for line in ledger.splitlines() if line.startswith("|")]
    if len(table) < 3:
        raise ValueError(f"Incomplete review ledger: {path.name}")
    headers = [cell.strip() for cell in table[0].strip("|").split("|")]
    if "Question" not in headers or "Status" not in headers:
        raise ValueError(f"Unexpected review columns: {path.name}")
    seen = set()
    for line in table[2:]:
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) != len(headers):
            raise ValueError(f"Malformed review row: {path.name}")
        question_id = cells[headers.index("Question")]
        status = cells[headers.index("Status")]
        if question_id in seen or status != "approved":
            raise ValueError(f"Duplicate or unapproved review: {question_id}")
        seen.add(question_id)
    if seen != expected_ids or "- [ ]" in text:
        raise ValueError(f"Review coverage or checklist is incomplete: {path.name}")
    return sorted(seen)


def audit_golden_set(root: Path) -> dict:
    """Verify the real files and return a deterministic, read-only audit record."""
    for relative, expected in HISTORICAL_SHA256.items():
        if sha256_file(root / relative) != expected:
            raise ValueError(f"Historical file changed: {relative}")
    if sha256_file(root / SOURCE_PATH) != SOURCE_SHA256:
        raise ValueError("Frozen Source Units changed.")
    source_manifest = json.loads((root / SOURCE_MANIFEST).read_text(encoding="utf-8"))
    if source_manifest["output"]["sha256"] != SOURCE_SHA256:
        raise ValueError("Source manifest output fingerprint mismatch.")
    corpus_path = root / "docs/corpus-manifest.md"
    if sha256_file(corpus_path) != source_manifest["inputs"]["corpus_manifest_sha256"]:
        raise ValueError("The Corpus registry differs from the derived snapshot.")
    entries = read_manifest(corpus_path)
    raw_hashes = verify_raw_files(entries, root / "data/raw")
    if raw_hashes != source_manifest["inputs"]["raw_sha256"]:
        raise ValueError("Raw file hashes differ from the derived snapshot.")
    records = read_source_units(root / SOURCE_PATH)
    sources = {source.unit_id: source for source in records}
    if len(records) != len(sources) or len(records) != 579:
        raise ValueError("Expected 579 unique frozen Source Units.")
    if len({source.doc_id for source in records}) != 8:
        raise ValueError("Expected eight logical Corpus documents.")
    if {source.raw_file for source in records} != set(raw_hashes):
        raise ValueError("Source Units do not cover the fifteen registered files.")
    for source in records:
        entry = entries[source.raw_file]
        if (source.raw_sha256 != raw_hashes[source.raw_file]
                or source.doc_id != entry["doc_id"] or source.language != entry["lang"]
                or source.fetch_date != "2026-09-04"):
            raise ValueError(f"Source provenance mismatch: {source.unit_id}")
    batches = {}
    for filename, split in BATCHES.items():
        batch = load_golden_batch(root / "data/eval" / filename)
        if batch["split"] != split:
            raise ValueError(f"Unexpected split in {filename}")
        batches[filename] = batch["questions"]
    assembled = assemble_golden_set(
        load_seed(root / "data/eval/seed-questions.yaml")["questions"],
        batches["seed-annotations-001-010.v1.yaml"] + batches["seed-annotations-011-020.v1.yaml"],
        batches["development-questions.v1.yaml"], batches["reserved-questions.v1.yaml"], sources,
    )
    reviews = {}
    for group, first, last in REVIEW_GROUPS:
        relative = f"docs/evaluation/reviews/build-12-{group}-{first:03d}-{last:03d}.v1.md"
        prefix = "dev" if group == "development" else group
        ids = {f"{prefix}-{index:03d}" for index in range(first, last + 1)}
        reviews[relative] = read_approvals(root / relative, ids)
    rows = assembled["development"] + assembled["reserved"]
    if {question_id for ids in reviews.values() for question_id in ids} != {row["id"] for row in rows}:
        raise ValueError("Human review coverage differs from the assembled Golden Set.")
    totals = {}
    for split in ("development", "reserved"):
        facts = [fact for row in assembled[split] for fact in row["required_facts"]]
        totals[split] = {"required_facts": len(facts),
            "evidence_entries": sum(len(fact["evidence"]) for fact in facts)}
    input_paths = sorted({*HISTORICAL_SHA256, SOURCE_PATH, SOURCE_MANIFEST,
        "docs/corpus-manifest.md", *reviews,
        *(f"data/eval/{filename}" for filename in BATCHES)})
    result = {
        "dataset_version": assembled["version"],
        "assembled_sha256": canonical_sha256(assembled),
        "composition": assembled["composition"], "annotations": totals,
        "source_units": len(records), "source_files": len(raw_hashes),
        "logical_documents": 8, "corpus_fetch_date": "2026-09-04",
        "input_sha256": {relative: sha256_file(root / relative) for relative in input_paths},
        "raw_sha256": dict(sorted(raw_hashes.items())), "human_approvals": reviews,
        "validation_source_sha256_lf": {
            relative: hashlib.sha256((root / relative).read_text(encoding="utf-8").encode("utf-8")).hexdigest()
            for relative in VALIDATION_PATHS
        },
    }
    result["fingerprint"] = canonical_sha256(result)
    return result


def write_freeze(audit: dict, path: Path) -> None:
    """Create a manifest once; an existing freeze is never overwritten."""
    payload = {"schema_version": SCHEMA_VERSION,
        "frozen_at_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "audit": audit}
    data = (json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
    with path.open("xb") as stream:
        stream.write(data)


def check_freeze(audit: dict, path: Path) -> None:
    """Refuse drift in data, provenance, review decisions or validation sources."""
    frozen = json.loads(path.read_text(encoding="utf-8"))
    if frozen.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("Unsupported Golden Set freeze schema.")
    timestamp = datetime.fromisoformat(frozen["frozen_at_utc"])
    if timestamp.tzinfo is None or timestamp.utcoffset().total_seconds() != 0:
        raise ValueError("Freeze timestamp must identify UTC.")
    if frozen.get("audit") != audit:
        raise ValueError("Golden Set freeze mismatch; preserve v1 and version any correction.")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--freeze", action="store_true", help="Create the v1 freeze; never overwrite it.")
    mode.add_argument("--check", action="store_true", help="Verify the existing freeze against current inputs.")
    args = parser.parse_args(argv)
    try:
        audit = audit_golden_set(ROOT)
        path = ROOT / MANIFEST_PATH
        if args.freeze:
            write_freeze(audit, path)
        elif args.check:
            check_freeze(audit, path)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"Golden Set audit failed: {error}\n")
    print("Golden Set audit passed: 50 questions, 35 EN / 15 FR.")
    print("Development: 30 questions; reserved: 20 questions.")
    print("Human approvals: 50; Source Units: 579; raw files: 15; logical documents: 8.")
    for split, counts in audit["annotations"].items():
        print(f"{split}: {counts['required_facts']} required facts; {counts['evidence_entries']} evidence entries.")
    print(f"Audit fingerprint: {audit['fingerprint']}")
    if args.freeze:
        print(f"Freeze created: {MANIFEST_PATH}")
    elif args.check:
        print(f"Freeze verified: {MANIFEST_PATH}")
    else:
        print("Read-only audit: no manifest written.")


if __name__ == "__main__":
    main()
