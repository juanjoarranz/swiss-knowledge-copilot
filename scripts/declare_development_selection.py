"""Declare and record one human-approved development retrieval selection."""

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path

from knowledge_copilot.evaluation.development_selection import (
    declare_development_selection,
)

ROOT = Path(__file__).resolve().parents[1]


def main(argv: list[str] | None = None) -> None:
    """Read a real comparison and exclusively write its approved selection."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evaluation", type=Path)
    parser.add_argument("--experiment", required=True)
    parser.add_argument("--rationale", required=True)
    args = parser.parse_args(argv)

    evaluation_path = args.evaluation.resolve()
    evaluation = json.loads(evaluation_path.read_text(encoding="utf-8"))
    if evaluation.get("schema_version") != "development-retrieval-evaluation.v1":
        parser.error("evaluation must use development-retrieval-evaluation.v1")

    decided_at = datetime.now(UTC)
    selection = declare_development_selection(
        evaluation["comparison"],
        selected_experiment_id=args.experiment,
        rationale=args.rationale,
        decided_at_utc=decided_at.isoformat(timespec="seconds"),
    )
    output_path = evaluation_path.with_name(
        "development-retrieval-selection.v1."
        f"{decided_at.strftime('%Y%m%dT%H%M%S%fZ')}.json"
    )
    with output_path.open("x", encoding="utf-8") as stream:
        stream.write(
            json.dumps(
                selection,
                ensure_ascii=False,
                indent=2,
                allow_nan=False,
            )
            + "\n"
        )

    print(f"Selection: {selection['selected_experiment_id']}")
    print(f"Artifact: {output_path.relative_to(ROOT)}")
    print(f"Fingerprint: {selection['selection_fingerprint']}")
    print(f"Reserved status: {selection['reserved_status']}")


if __name__ == "__main__":
    main()
