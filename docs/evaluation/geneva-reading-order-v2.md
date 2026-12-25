# Geneva Charter two-column reading-order repair

## Finding

The frozen v1 extraction uses `pypdf` layout mode for the City of Geneva AI Charter. On PDF pages 4 (`about`) and 10 (`glossaire-8`), layout mode interleaves the left and right columns by visual row. That order makes a continuous right-column quotation from page 4 non-contiguous in the `about` Source Unit. The plain extraction follows each column in reading order, but it emits the page-4 heading after the body and the page-10 introduction after the glossary entries. Switching extraction modes globally would therefore break section boundaries or paragraph order.

## Versioned correction

`src/knowledge_copilot/corpus_v2/geneva.py` repairs only these two Source Units. It takes the plain text of the two pinned PDF pages, moves their late-drawn heading or introduction into reading order, and copies every other field from the verified v1 record. It checks the raw PDF hash and the expected page spans before changing any text. The raw PDF, stable Source Unit IDs, Locators and page provenance stay the same.

Run the offline build from the repository root:

```powershell
uv run --locked ruff check src/knowledge_copilot/corpus_v2/geneva.py scripts/build_geneva_reading_order_v2.py tests/test_geneva_reading_order_v2.py
uv run --locked pytest -q tests/test_geneva_reading_order_v2.py
uv run --locked python scripts/build_geneva_reading_order_v2.py
```

The builder validates the frozen v1 inputs, then writes three new local files: `data/derived/source-units.v2.jsonl`, `data/derived/retrieval-units.a.v2.jsonl`, and `data/derived/retrieval-units.b.v2.jsonl`. Their hashes, changed Source Unit IDs, raw PDF hash, dependency versions and code hashes are recorded in `data/derived/geneva-reading-order.v2.manifest.json`. Retrieval IDs carry `v2` so they cannot be confused with the frozen v1 units. These generated files are Git-ignored, like the existing derived Corpus.

## Evaluation boundary

The recorded answer evaluation and its v1 vector indexes still use the frozen v1 representation. They are not rewritten or relabeled. In a read-only diagnostic replay, the original `seed-013` raw model response validates mechanically when its `S3` passage is replaced with the corrected v2 `about` text. This demonstrates that the recorded `QuoteAlignmentError` arose from reading order. It does not turn the original operational failure into a delivered answer or establish human fact-level correctness.

## Connected v2 execution path

The v2 source and Retrieval Units have separately fingerprinted A and B FAISS indexes. The index builder reuses the existing embedding cache and accounts for any new embeddings in the shared API usage ledger. The v2 answer loader checks the source, retrieval and vector fingerprints before answering. The terminal question command defaults to v2; `--corpus-version v1` remains available for historical reproduction.

The existing approved A/Reranked selection is carried forward to a new `answer-evaluation-plan.v2` over the same fifty frozen questions. This is an **exploratory evaluation after a Corpus repair**, not a new independent final test: the v1 development selection did not compare all paths on v2, and the reserved split has already been opened. Its captures go to `data/eval/results/answer-evaluation.v2/`, while the original v1 attempts stay in `data/eval/results/answer-evaluation.v1/`. Do not merge the two result sets or reuse a v1 human verdict as an automatic v2 verdict.

From the repository root, check the current v2 state without generating an answer:

```powershell
uv run --locked ruff check src/knowledge_copilot/corpus_v2/geneva.py src/knowledge_copilot/retrieval/vector_manifest_v2.py src/knowledge_copilot/generation/resources.py src/knowledge_copilot/generation/runtime.py src/knowledge_copilot/generation/terminal.py src/knowledge_copilot/evaluation/answer_plan.py src/knowledge_copilot/evaluation/answer_tasks.py scripts/build_geneva_reading_order_v2.py scripts/build_vector_indexes_v2.py scripts/declare_answer_evaluation_v2.py scripts/run_answer_evaluation.py
uv run --locked python scripts/build_vector_indexes_v2.py
uv run --locked python scripts/declare_answer_evaluation_v2.py
uv run --locked python scripts/run_answer_evaluation.py --corpus-version v2
```

The check should report `recorded_count: 0` and `next_question_id: seed-001` before the first v2 answer. When the learner is ready to start the separate paid run, execute an explicitly bounded batch:

```powershell
uv run --locked ruff check src/knowledge_copilot/generation/resources.py src/knowledge_copilot/generation/runtime.py src/knowledge_copilot/evaluation/answer_plan.py src/knowledge_copilot/evaluation/answer_tasks.py scripts/run_answer_evaluation.py
uv run --locked python scripts/run_answer_evaluation.py --corpus-version v2 --execute --max-new-attempts 5
```

If a recorded attempt fails, inspect its capture and continue with `--acknowledge-recorded-failures`; that flag skips the recorded failure and never repeats its paid call. Review all fifty v2 outcomes separately, including the twenty reserved questions, before computing v2 metrics.

## Archived first v2 attempt

The first `seed-001` v2 attempt was recorded as an `operational_failure` because the model quoted `exception` while the pinned FADP PDF extraction has `ex-` followed by a line break and `ception`. Six other quotations in the captured response aligned. The quote aligner now accepts this specific PDF line-wrap pattern as a last fallback, returning the literal source excerpt and recording a `whitespace+apostrophe+line-wrap` adjustment. A read-only replay of the captured response passes mechanical validation with four claims. This does not rewrite the original attempt, assert fact-level correctness, or make another paid request. Because this was the only recorded v2 attempt when the validator changed, its immutable capture was moved to `data/eval/results/answer-evaluation.v2.pre-linewrap/`. The active `answer-evaluation.v2/` run starts again at `seed-001` with the updated validator. The archived response remains available for audit and must not be counted as a delivered answer in the new run.
