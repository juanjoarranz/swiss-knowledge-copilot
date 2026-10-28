# Golden Set v1 — Build 12 audit and freeze

Status: Build 12 complete. All fifty question annotations are human-reviewed.
The learner passed the final audit, created the freeze and verified it on
2026-10-28. Build 13 evaluation has not started.

## Dataset contract

The historical [twenty-question seed](../../data/eval/seed-questions.yaml) stays
byte-identical to the local snapshot used throughout Build 12. Its supplemental
annotations add precise Evidence Spans without replacing historical question
metadata, fact wording/order or expected Locators.

| Group | Questions | EN | FR | Answerable | Multi-document | Ambiguous | Unsupported | Out-of-domain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Historical seed | 20 | 15 | 5 | 11 | 2 | 2 | 3 | 2 |
| New development | 10 | 7 | 3 | 4 | 2 | 1 | 2 | 1 |
| Development total | 30 | 22 | 8 | 15 | 4 | 3 | 5 | 3 |
| Reserved | 20 | 13 | 7 | 8 | 3 | 3 | 3 | 3 |
| Overall | 50 | 35 | 15 | 23 | 7 | 6 | 8 | 6 |

| Split | Required facts | Accepted evidence entries |
| --- | ---: | ---: |
| Development | 85 | 154 |
| Reserved | 47 | 86 |
| Overall | 132 | 240 |

Every required fact must be covered. Multiple accepted evidence entries within one
fact are alternatives; they do not require an answer to cite both languages.
Multi-document completion still requires the facts from each required document.
Offsets are Python character positions relative to the complete Source Unit, with
an exclusive end. Source Unit PDF spans retain original 1-based pagination; they
are not separately asserted exact quotation pages. HTML has no PDF page.

## Inputs and human review

| Annotated data | Review decisions |
| --- | --- |
| [Seed supplement 001–010](../../data/eval/seed-annotations-001-010.v1.yaml) | [Seed 001–010](reviews/build-12-seed-001-010.v1.md) |
| [Seed supplement 011–020](../../data/eval/seed-annotations-011-020.v1.yaml) | [Seed 011–020](reviews/build-12-seed-011-020.v1.md) |
| [New development 001–010](../../data/eval/development-questions.v1.yaml) | [001–005](reviews/build-12-development-001-005.v1.md), [006–010](reviews/build-12-development-006-010.v1.md) |
| [Reserved 001–020](../../data/eval/reserved-questions.v1.yaml) | [001–005](reviews/build-12-reserved-001-005.v1.md), [006–010](reviews/build-12-reserved-006-010.v1.md), [011–015](reviews/build-12-reserved-011-015.v1.md), [016–020](reviews/build-12-reserved-016-020.v1.md) |

The frozen Corpus comprises 579 Source Units, fifteen EN/FR files and eight
logical documents, fetched on 2026-09-04. Its registry is the
[Corpus manifest](../corpus-manifest.md); raw files and derived full text remain
local and Git-ignored. EN Fedlex translations are unofficial. Source date meaning,
precision and language authority remain visible in the review ledgers.

Human approval predates new-question system results. Neither the new development
questions nor the reserved questions were run through RAG retrieval or answer
generation during Build 12. Mechanical checks verify traceability and contracts;
the learner's recorded source review establishes the accepted semantic rubric.

Historical review qualifications remain part of v1, including seed-002's English
context qualification and seed-012 f3's French-only accepted evidence. An
unsupported or out-of-domain question has no fabricated Evidence Span. Partial
answers separate supported facts from unsupported requested parts. The ambiguous
consent question requires clarification; it does not assume a missing scenario.

## Read, audit and freeze

The learner implemented
[`assemble_golden_set`](../../src/knowledge_copilot/evaluation/golden_set.py).
It validates the composition, every annotation and seed correspondence, returning
an independent in-memory view with `version`, `development`, `reserved` and
`composition`. It follows historical seed order, then new-development order;
reserved order is retained. It performs no file or network operations.

The [audit script](../../scripts/audit_golden_set.py) loads the five YAML inputs,
uses the assembler, verifies the frozen Source Units and all fifteen raw hashes,
and checks exact approved-ID coverage across the eight review ledgers. It also
pins the historical seed and keyword baseline. No retrieval or generation is run.

Run Ruff before tests or executable verification after code changes:

```powershell
uv run --locked ruff check `
    scripts/audit_golden_set.py `
    src/knowledge_copilot/evaluation `
    src/knowledge_copilot/utils/validations.py `
    tests/test_golden_batch.py `
    tests/test_golden_evidence.py `
    tests/test_golden_annotations.py `
    tests/test_golden_composition.py `
    tests/test_golden_set.py `
    tests/test_golden_audit_cli.py `
    tests/test_validations.py
```

The focused synthetic suite requires no frozen Corpus, API access or model calls:

```powershell
uv run --locked pytest -q `
    tests/test_golden_batch.py `
    tests/test_golden_evidence.py `
    tests/test_golden_annotations.py `
    tests/test_golden_composition.py `
    tests/test_golden_set.py `
    tests/test_golden_audit_cli.py `
    tests/test_validations.py
```

Final learner execution on 2026-10-28: Ruff passed; all 398 focused tests passed
in 1.34 seconds. Both `--freeze` and `--check` passed with fifty approvals,
132 facts and 240 accepted evidence entries, reporting the same audit fingerprint.
The historical seed and keyword baseline remain unchanged. All twelve Build 12
exercises are complete.

- Freeze timestamp: `2026-10-28T20:09:52+00:00`.
- Audit fingerprint: `8a34f0490a47356f0773ea5d48216a1fdba8925a652e2c251f9f703a31dca3ce`.
- Manifest SHA-256: `56aada8e85c5097bd0fcec8532ddfea6b30affacf667ebbdeece1b147af31247`.
- Freeze artifact: [golden-set.v1.manifest.json](../../data/eval/golden-set.v1.manifest.json).

This report records final completion. The hashed batch-review ledgers retain
their historical pre-freeze checkpoint wording as part of the frozen provenance.
No code or frozen input was changed while recording this completion checkpoint.

Audit without writing a manifest:

```powershell
uv run --locked python `
    scripts/audit_golden_set.py
```

Create the manifest once, after successful validation and human review:

```powershell
uv run --locked python `
    scripts/audit_golden_set.py `
    --freeze
```

Verify that current inputs still match the frozen version:

```powershell
uv run --locked python `
    scripts/audit_golden_set.py `
    --check
```

The manifest is `data/eval/golden-set.v1.manifest.json`. It records the UTC freeze
time, exact input and raw-file hashes, review coverage, composition, annotation
counts, assembled-content hash and validation-source hashes. The audit itself is
deterministic; the timestamp is added only when the manifest is first created.
Exclusive file creation refuses to overwrite an existing freeze. A mismatch
requires preserving v1 and explicitly versioning a correction.

Exact file hashes include line endings. The repository's
[Git attributes](../../.gitattributes) retain existing CRLF working-file bytes for
the YAML inputs and review ledgers, and LF for the generated JSON manifest.
Validation-source hashes normalize line endings to LF. The assembled-content hash
uses sorted-key compact UTF-8 JSON, preserving list order and source text.

## Build 13 handoff

Begin by running `--check` against the frozen manifest and using the same versioned
Source Units. Select retrieval/fragmentation/reranking settings on development
questions only. Then evaluate the declared final configuration and matched
keyword comparator on the reserved twenty. Preserve original-seed, development
and reserved results separately, with explicit metric denominators.

For the selected answer path, the learner remains the final reviewer of the
fifty-answer rubric. Record actual model/settings, prompts, fingerprints, cost,
latency and per-question outputs. A matching Locator alone does not establish a
fact hit: a retrieved passage must contain accepted Evidence Span support.
Reserved results must stay outside tuning; any later change influenced by them
makes subsequent runs exploratory. Build 12 freezes the questions and rubric; it
does not establish retrieval or answer-quality scores.
