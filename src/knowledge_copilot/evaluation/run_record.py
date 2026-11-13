"""Build and persist reproducible retrieval-evaluation run records."""

import hashlib
import json
from copy import deepcopy
from pathlib import Path

from knowledge_copilot.utils.validations import validate_int_notboolean_positive


def build_run_record(
    batch_report: dict,
    *,
    split: str,
    strategy: str,
    retrieval_path: str,
    top_k: int,
    input_fingerprints: dict[str, str],
    timings_ms: dict[str, float],
    created_at_utc: str,
    settings: dict,
) -> dict:
    """Return a versioned run record with a deterministic content fingerprint.

    The record bundles the full context of an evaluation run: the dataset
    split, the retrieval strategy and path, the number of documents retrieved
    per query (``top_k``), the fingerprints of the inputs that were used, the
    measured timings and the batch results together with their summary.

    The ``run_fingerprint`` is the SHA-256 digest of the canonical JSON
    serialization of the ``run`` payload (sorted keys, no whitespace, UTF-8).
    Two runs that produced the same content therefore share the same
    fingerprint, independently of the insertion order of the mappings, while
    any change to the payload yields a different digest.

    Args:
        batch_report: Mapping produced by an evaluation batch. Must contain
            the ``results``, ``summary`` and ``slices`` entries.
        split: Name of the dataset split that was evaluated.
        strategy: Identifier of the retrieval strategy used for the run.
        retrieval_path: Path or identifier of the retrieval artifacts/index
            used during the run.
        top_k: Number of documents retrieved per query. Must be a positive
            integer; booleans are rejected.
        input_fingerprints: Mapping of input names to their content
            fingerprints, e.g. ``{"corpus": "9f2c..."}``.
        timings_ms: Mapping of stage names to the elapsed time in
            milliseconds.
        created_at_utc: ISO-8601 UTC timestamp describing when the record was
            created.
        settings: Mapping with the additional run settings, e.g. the embedding
            model, the retrieval parameters or any other knob that
            characterizes the run. The mapping is stored verbatim inside the
            ``run`` payload, so any change to it changes the
            ``run_fingerprint`` as well.

    Returns:
        A new dictionary with the ``schema_version``, ``created_at_utc``,
        ``run_fingerprint`` and ``run`` keys. The nested payloads are deep
        copies, so mutating the result never affects the inputs.

    Raises:
        TypeError: If ``top_k`` is not an integer.
        ValueError: If ``top_k`` is not positive, or if the run payload
            contains non-finite floats (``NaN``/``inf``), which are not valid
            JSON.
        KeyError: If ``batch_report`` does not contain ``results`` or
            ``summary``.
    """
    validate_int_notboolean_positive(top_k)

    run = {
        "split": split,
        "strategy": strategy,
        "retrieval_path": retrieval_path,
        "top_k": top_k,
        "input_fingerprints": deepcopy(input_fingerprints),
        "timings_ms": deepcopy(timings_ms),
        "results": deepcopy(batch_report["results"]),
        "summary": deepcopy(batch_report["summary"]),
        "slices": deepcopy(batch_report["slices"]),
        "settings": deepcopy(settings),
    }

    canonical = json.dumps(
        run,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")

    return {
        "schema_version": "retrieval-evaluation-run.v1",
        "created_at_utc": created_at_utc,
        "run_fingerprint": hashlib.sha256(canonical).hexdigest(),
        "run": run,
    }


def write_run_record(record: dict, path: Path) -> None:
    """Persist a run record to disk as pretty-printed UTF-8 JSON.

    The payload is written with sorted keys, two-space indentation and a
    trailing newline, so that two records with the same content always
    produce byte-identical files. The target file is created exclusively:
    an existing result is never overwritten.

    Args:
        record: Run record to persist, typically produced by
            :func:`build_run_record`.
        path: Destination file. Missing parent directories are created.

    Raises:
        TypeError: If ``record`` is not JSON-serializable.
        ValueError: If ``record`` contains non-finite floats (``NaN``/``inf``),
            which are not valid JSON.
        FileExistsError: If ``path`` already exists.
        OSError: If the file cannot be created or written.
    """
    # Serialize BEFORE opening the file: if the record cannot be converted to
    # JSON, no empty file is left behind on disk.
    payload = (
        json.dumps(
            record,
            ensure_ascii=False,
            indent=2,
            sort_keys=True,
            allow_nan=False,
        )
        + "\n"
    )

    # The parent directory is created before opening the file.
    path.parent.mkdir(parents=True, exist_ok=True)

    # The "x" mode is exclusive: it raises FileExistsError if the result already exists.
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(payload)
