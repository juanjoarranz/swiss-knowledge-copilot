import hashlib
import json
from pathlib import Path


def file_fingerprint(path: Path) -> str:
    """Return the SHA-256 fingerprint of a file."""

    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha256(value: dict) -> str:
    """Fingerprint parsed content independently of YAML anchors or formatting."""
    payload = json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()
