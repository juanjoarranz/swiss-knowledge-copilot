"""Read the frozen Corpus manifest."""

import hashlib
from pathlib import Path

COLUMNS = (
    "file",
    "doc_id",
    "lang",
    "format",
    "title",
    "publisher",
    "version",
    "canonical_url",
    "sha256",
    "size",
    "fetch_date",
    "authority",
    "license",
    "mode",
)


def _cells(line: str) -> list[str]:
    """Split one Markdown table row into trimmed cell values."""
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def read_manifest(path: Path) -> dict[str, dict[str, str]]:
    """Return the 15 registered source files, keyed by filename."""
    lines = path.read_text(encoding="utf-8").splitlines()
    table_start = next(
        (i for i, line in enumerate(lines) if line.startswith("| file |")),
        None,
    )
    if table_start is None:
        raise ValueError("Corpus manifest table not found")

    if tuple(_cells(lines[table_start])) != COLUMNS:
        raise ValueError("Unexpected Corpus manifest columns")

    entries: dict[str, dict[str, str]] = {}

    for line in lines[table_start + 2 :]:
        if not line.startswith("|"):
            break

        cells = _cells(line)
        if len(cells) != len(COLUMNS) or any(not cell for cell in cells):
            raise ValueError(f"Invalid Corpus manifest row: {line}")

        entry = dict(zip(COLUMNS, cells, strict=True))
        filename = entry["file"]
        if filename in entries:
            raise ValueError(f"Duplicate Corpus file: {filename}")
        entries[filename] = entry

    if len(entries) != 15:
        raise ValueError(f"Expected 15 Corpus files, found {len(entries)}")

    return entries


def verify_raw_files(
    entries: dict[str, dict[str, str]],
    raw_dir: Path,
) -> dict[str, str]:
    """Verify registered files and return their SHA-256 hashes."""
    if not raw_dir.is_dir():
        raise FileNotFoundError(f"Corpus directory not found: {raw_dir}")

    registered = set(entries)
    present = {path.name for path in raw_dir.iterdir() if path.is_file()}
    if registered != present:
        missing = sorted(registered - present)
        unexpected = sorted(present - registered)
        raise ValueError(
            f"Corpus file inventory differs: missing={missing}, unexpected={unexpected}"
        )

    hashes: dict[str, str] = {}
    for filename, entry in entries.items():
        data = (raw_dir / filename).read_bytes()
        expected_size = int(entry["size"].replace(",", ""))
        if len(data) != expected_size:
            raise ValueError(f"Size mismatch: {filename}")

        actual_hash = hashlib.sha256(data).hexdigest()
        if actual_hash != entry["sha256"].lower():
            raise ValueError(f"SHA-256 mismatch: {filename}")
        hashes[filename] = actual_hash

    return hashes
