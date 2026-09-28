"""Create a local audit view with one Source Unit per Corpus variant."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data/derived/source-units.v1.jsonl"
OUTPUT = ROOT / "data/derived/source-audit.v1.md"

SAMPLE_IDS = (
    "fadp.en#art-19",
    "fadp.fr#art-19",
    "dpo.en#art-7",
    "dpo.fr#art-7",
    "ai-act.en#annex-iii",
    "ai-act.fr#annex-iii",
    "oecd-ai-principles.en#principle-1-3",
    "oecd-ai-principles.fr#principle-1-3",
    "finma-guidance-08-2024.en#section-2-2",
    "finma-guidance-08-2024.fr#section-2-2",
    "bk-generative-ai-factsheet.en#entering-information",
    "bk-generative-ai-factsheet.fr#entering-information",
    "fdpic-ai-statement.en#statement",
    "fdpic-ai-statement.fr#statement",
    "geneva-ai-charter.fr#formation-accompagnement-6",
)

records = {}
for line in INPUT.read_text(encoding="utf-8").splitlines():
    record = json.loads(line)
    unit_id = record["unit_id"]
    if unit_id in records:
        raise ValueError(f"Duplicate Source Unit: {unit_id}")
    records[unit_id] = record

missing = sorted(set(SAMPLE_IDS) - set(records))
if missing:
    raise ValueError(f"Audit samples missing: {missing}")

sections = ["# Source Unit fidelity audit view", ""]

for unit_id in SAMPLE_IDS:
    record = records[unit_id]
    pages = (
        f"{record['pdf_page_start']}–{record['pdf_page_end']}"
        if record["pdf_page_start"] is not None
        else "HTML; no PDF page"
    )
    sections.extend(
        [
            f"## {unit_id}",
            "",
            f"- Raw file: `data/raw/{record['raw_file']}`",
            f"- Raw SHA-256: `{record['raw_sha256']}`",
            f"- Locator: `{record['locator']}`",
            f"- PDF pages: {pages}",
            f"- Source URL: {record['canonical_url']}",
            f"- Authority: {record['authority']}",
            (
                f"- Source date: {record['source_date_kind']} "
                f"{record['source_date_value']} "
                f"({record['source_date_precision']})"
            ),
            f"- Text characters: {len(record['text'])}",
            "",
            "```text",
            record["text"],
            "```",
            "",
        ]
    )

OUTPUT.write_text("\n".join(sections), encoding="utf-8")
print(f"Audit samples: {len(SAMPLE_IDS)}")
print(f"Audit view: {OUTPUT}")
