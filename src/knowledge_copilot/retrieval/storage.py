"""Write derived Retrieval Units in a deterministic local format."""

import hashlib
import json
import os
import time
from dataclasses import asdict
from pathlib import Path

from knowledge_copilot.retrieval.fragmentation import RetrievalUnit


def _atomic_replace(
    source: Path, target: Path, attempts: int = 5, delay: float = 0.05
) -> None:
    """Replace ``target`` with ``source``, retrying on transient Windows locks.

    On Windows, antivirus or the Search Indexer can briefly hold a handle on
    the destination file right after a write, causing ``os.replace`` to fail
    with ``PermissionError`` (WinError 5). A short retry loop is the standard
    workaround for atomic file replacement on Windows.
    """

    last_error: PermissionError | None = None
    for _ in range(attempts):
        try:
            os.replace(source, target)
            return
        except PermissionError as exc:
            last_error = exc
            time.sleep(delay)
    assert last_error is not None  # only reachable after a failed attempt
    raise last_error


def write_retrieval_units(records: list[RetrievalUnit], path: Path) -> str:
    """Write JSONL atomically and return its SHA-256."""

    ordered_records = sorted(records, key=lambda p: p.retrieval_id)

    lines = [
        json.dumps(asdict(record), ensure_ascii=False, sort_keys=True)
        for record in ordered_records
    ]
    payload = ("\n".join(lines) + "\n").encode("utf-8")

    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_bytes(payload)
    try:
        _atomic_replace(temporary, path)
    except PermissionError:
        # Leave a clean slate so the next run can rebuild the .tmp file.
        temporary.unlink(missing_ok=True)
        raise

    return hashlib.sha256(payload).hexdigest()


def read_retrieval_units(path: Path) -> list[RetrievalUnit]:
    """Read locally generated Retrieval Units from JSONL."""
    return [
        RetrievalUnit(**json.loads(line))
        for line in path.read_text(encoding="utf-8").splitlines()
    ]
