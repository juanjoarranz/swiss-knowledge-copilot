"""Write derived Source Units in a deterministic local format."""

import hashlib
import json
from dataclasses import asdict
from pathlib import Path

from knowledge_copilot.corpus.schema import SourceUnit


def write_source_units(records: list[SourceUnit], path: Path) -> str:
    """Write JSONL atomically and return its SHA-256."""
    lines = [
        json.dumps(asdict(record), ensure_ascii=False, sort_keys=True)
        for record in records
    ]
    payload = ("\n".join(lines) + "\n").encode("utf-8")

    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_bytes(payload)
    temporary.replace(path)

    return hashlib.sha256(payload).hexdigest()


def read_source_units(path: Path) -> list[SourceUnit]:
    """Read locally generated Source Units from JSONL."""
    return [
        SourceUnit(**json.loads(line))
        for line in path.read_text(encoding="utf-8").splitlines()
    ]
