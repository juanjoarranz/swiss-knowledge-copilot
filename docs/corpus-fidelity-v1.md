# Corpus Source Unit fidelity — v1

## Rebuild and identity

Run `uv run python scripts/build_source_units.py` to verify the 15 frozen
raw files and rebuild `data/derived/source-units.v1.jsonl` and its local
manifest. Run `uv run python scripts/audit_source_units.py` for the
source-to-derived review view.

The schema is `source-units.v1` in
`src/knowledge_copilot/corpus/schema.py`. The derived output contains
579 Source Units (577 PDF, 2 HTML) and 1,013,267 text characters.
The separately runnable historical loader remains unchanged and also
yields 579 structural IDs.

At this review:

- Input fingerprint: `b5f3058c171938f93f24b6ad45b6b86eba24ac0acf96f3fd4735b12ec72de05c`
- JSONL SHA-256: `2d1f7161a32eeb569ef4307471e3fedfe053d93f5b0c6c45534fe92c6caed96f`
- Focused integrity tests: 14 passed.

The local manifest records the raw hashes, Corpus manifest hash, extractor
file hashes, lockfile hash, Python and pypdf versions, output count and
output SHA-256. Rebuild after changing any extractor file.

## Manual source comparison

Each sample was compared with its frozen raw PDF or HTML file. PDF pages
below are original, 1-based positions in the file.

| Source Unit | PDF pages | Review |
| --- | --- | --- |
| `fadp.en#art-19` | 8–9 | Correct after running header removal |
| `fadp.fr#art-19` | 9 | Correct |
| `dpo.en#art-7` | 4 | Correct after excluding the following section |
| `dpo.fr#art-7` | 4 | Correct after header and following-section removal |
| `ai-act.en#annex-iii` | 127–129 | Correct after editorial ELI removal |
| `ai-act.fr#annex-iii` | 127–129 | Correct after editorial ELI removal |
| `oecd-ai-principles.en#principle-1-3` | 8–9 | Correct across the page break |
| `oecd-ai-principles.fr#principle-1-3` | 9 | Correct |
| `finma-guidance-08-2024.en#section-2-2` | 4–5 | Correct; notes 5–7 follow the body |
| `finma-guidance-08-2024.fr#section-2-2` | 4–5 | Correct; notes 5–7 follow the body |
| `bk-generative-ai-factsheet.en#entering-information` | 1–2 | Correct; notes 4–7 follow the body |
| `bk-generative-ai-factsheet.fr#entering-information` | 2 | Correct; notes 4–7 follow the body |
| `fdpic-ai-statement.en#statement` | HTML | Correct; no PDF page |
| `fdpic-ai-statement.fr#statement` | HTML | Correct; no PDF page |
| `geneva-ai-charter.fr#formation-accompagnement-6` | 8–9 | Correct title, page break and section boundary |

The review included long and awkward examples: the AI Act annex, FADP
article spanning pages, OECD principle spanning pages, FINMA footnotes,
BK footnotes and Geneva's section heading and page footer.

## Extraction decisions and limits

- Raw files remain frozen. Their sizes and SHA-256 hashes are checked
  before extraction. The derived representation does not replace the
  historical keyword baseline.
- Source dates retain their recorded meaning and precision. In
  particular, the Geneva charter's `2025` remains a year-only value.
  English Fedlex translations retain their unofficial status.
- Editorial page headers, footers and following-section headings found
  during review were removed. Substantive footnotes in FINMA and BK were
  placed after their corresponding Source Unit body. BK note 1 describes
  document revision rather than a retrieval section; it is not copied
  into `entering-information`.
- The Geneva PDF itself has a visible gap between “une” and “afin” in
  section 6. No missing word was inferred.
- `pypdf` reports rotated text as potentially incomplete. The manual
  comparison covers the listed samples, not every passage in all 579
  units. Other PDF layout and line-wrap artifacts may remain.
- Golden Set Evidence Spans require their own source comparison when
  their annotations are drafted; this sample audit does not establish
  passage-level support for future questions.