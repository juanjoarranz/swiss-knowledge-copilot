"""Prepare the Docker build context for the original Corpus v2 build inputs."""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
CORPUS_REVISION = "4c044a3605d6e9c1538ce8b599e2686b9177a2dc"
DEFAULT_OUTPUT = ROOT / ".scratch/flagship-v1-public-demo/corpus-provenance"


def provenance_hashes(root: Path) -> dict[str, str]:
    """Collect the recorded hashes of the build inputs stored in Git."""
    derived = root / "data/derived"
    source = read_inputs(derived / "source-units.v1.manifest.json")
    retrieval = read_inputs(derived / "retrieval-units.v1.manifest.json")
    geneva = read_inputs(derived / "geneva-reading-order.v2.manifest.json")
    vector = read_inputs(derived / "vector-index.a.v2/manifest.json")
    tracked_vector_inputs = {
        path: digest
        for path, digest in vector["files_sha256"].items()
        if not path.startswith("data/")
    }
    groups = (
        {"uv.lock": source["uv_lock_sha256"]},
        {"uv.lock": retrieval["uv_lock_sha256"]},
        {"docs/corpus-manifest.md": source["corpus_manifest_sha256"]},
        source["extractor_sha256"],
        retrieval["extractor_sha256"],
        geneva["code_sha256"],
        tracked_vector_inputs,
    )

    expected: dict[str, str] = {}
    for group in groups:
        for relative, digest in group.items():
            path = PurePosixPath(relative)
            if (
                path.is_absolute()
                or ".." in path.parts
                or any(char in relative for char in ("\\", ":"))
            ):
                raise ValueError(f"Invalid Corpus provenance path: {relative}")
            if expected.setdefault(relative, digest) != digest:
                raise ValueError(f"Conflicting Corpus provenance hashes: {relative}")
    return expected


def read_inputs(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))["inputs"]


def historical_bytes(root: Path, relative: str, expected: str) -> bytes:
    """Recover the exact recorded bytes independently of Git's checkout settings."""
    blob = subprocess.check_output(
        ["git", "show", f"{CORPUS_REVISION}:{relative}"], cwd=root
    )
    lf = blob.replace(b"\r\n", b"\n")
    for candidate in (blob, lf, lf.replace(b"\n", b"\r\n")):
        if hashlib.sha256(candidate).hexdigest() == expected:
            return candidate
    raise ValueError(f"Historical bytes do not match the Corpus manifest: {relative}")


def prepare_provenance(root: Path, output: Path) -> int:
    """Write the verified historical inputs and return their file count."""
    output = output.resolve()
    expected = provenance_hashes(root)
    for path in output.rglob("*"):
        if path.is_file() and path.relative_to(output).as_posix() not in expected:
            raise ValueError(f"Unexpected file in the provenance context: {path}")
    files = {
        relative: historical_bytes(root, relative, digest)
        for relative, digest in expected.items()
    }

    for relative, payload in files.items():
        target = output / relative
        if not target.resolve().is_relative_to(output):
            raise ValueError(f"Provenance output escapes the context: {target}")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(payload)
    return len(files)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    output = parser.parse_args().output.resolve()
    file_count = prepare_provenance(ROOT, output)
    print(f"Prepared {file_count} verified Corpus provenance files at {output}")


if __name__ == "__main__":
    main()
