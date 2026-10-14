# Build 10: matched retrieval and local reranking

Status: Build 10 complete. Implementation, seed run and three learner-reviewed cases recorded. The learner ran repository-wide Ruff successfully and all 195 ordinary tests passed in 25.35 seconds. No final retrieval configuration has been selected.

## Experiment and implementation

The original twenty seed questions were run on both validated local index bundles: A has 579 Retrieval Units; B has 1,046. Each run uses the same text and cached query embedding for both strategies. Document, language and publisher filters are supported and shared between BM25 and FAISS before their candidate cutoffs. The seed comparison uses no filters, allowing English and French sources for every question.

Each search branch returns up to 20 candidates. Equal-weight reciprocal rank fusion uses rank constant 60. The local reranker processes the first 20 fused candidates and orders them by their maximum window score, with Retrieval Unit ID as the tie-breaker. RRF scores and original ranks remain available separately.

The embedding model remains `text-embedding-3-small`, with 1,536 dimensions and the existing normalized exact FAISS inner-product indexes. The reranker configuration is [reranker.v1.json](../../configs/reranker.v1.json):

- Model: `cross-encoder/mmarco-mMiniLMv2-L12-H384-v1`, Apache-2.0.
- Revision: `1427fd652930e4ba29e8149678df786c240d8825`.
- Device: CPU; batch size 8.
- Combined query/passage limit: 512 model tokens, using the model's own tokenizer.
- Passage-window overlap: 64 tokens. Each actual query/window pair is checked without truncation; window size is reduced and replanned if retokenization exceeds the limit.

Internal scoring windows do not create a new indexed fragmentation strategy. Winning windows retain offsets within their Retrieval Unit and Source Unit. Original Retrieval Unit text is also retained. Live checks verified batch-size consistency and exact winning-text correspondence with the original Source Units.

## Recorded artifacts

- [Original seed rankings](../../data/eval/results/seed-retrieval.build-10.20261012T220652365419Z.json): 40 question/strategy cases, four rankings each, provenance, winning windows, stage timings, configuration, runtime versions and input fingerprints.
- [Locator summary](../../data/eval/results/seed-retrieval.build-10.20261012T220652365419Z.locator-summary.json): per-question positions, overall and language-slice metrics, and latency percentiles.
- Seed SHA-256: `428136971f8e9b0aa5eaefc3c5bfaa74479778829c79959bd676d80934075497`.
- Raw-run SHA-256: `50a55d2ef847d24b2a2e454fdeb60cade627cf4794e79a05f9e7f2730c8ccb39`.

The twenty seed-query embeddings were initially missing. Their recorded cost increment was USD `0.00000964`; a repeat execution reused all twenty. The 40-case retrieval run made no API requests and left the usage ledger unchanged. Raw text, vectors and reconstructed indexes remain governed by the existing derived-artifact paths and validation rules; this experiment did not rebuild the Corpus indexes.

## Locator results

The eligible denominator is 13 questions in categories `answerable` and `multi-document`: nine English and four French. The other seven questions are retained for behavior analysis and excluded from these aggregates.

Recall is the macro average of expected Locators found among the first five Retrieval Units. Full-hit rate requires all expected Locators for a question. MRR uses the first expected Locator's reciprocal rank, or zero when none occurs in the first five. Duplicate Locators still occupy their original Retrieval Unit positions. These are Locator metrics, not passage/fact recall or verified answer quality.

| Strategy | Method | N | Locator Recall@5 | Full-hit rate@5 | MRR@5 |
| --- | --- | ---: | ---: | ---: | ---: |
| A | BM25 | 13 | 0.7692 | 0.6923 | 0.7077 |
| A | Vector | 13 | 0.9615 | 0.9231 | 0.7205 |
| A | RRF | 13 | 0.8846 | 0.8462 | 0.7718 |
| A | Reranked | 13 | 0.9615 | 0.9231 | 0.9487 |
| B | BM25 | 13 | 0.7692 | 0.6923 | 0.6885 |
| B | Vector | 13 | 0.9231 | 0.9231 | 0.7756 |
| B | RRF | 13 | 0.9231 | 0.9231 | 0.8654 |
| B | Reranked | 13 | 0.9615 | 0.9231 | 0.9487 |

For reranking on both strategies, the English slice has Locator Recall@5/full-hit rate/MRR of 1.0/1.0/1.0 (N=9); the French slice has 0.8750/0.7500/0.8333 (N=4). These slices are small. The sole reranked incomplete-Locator case is the French multi-document question `seed-012`.

The matched BM25 reruns above use the current extraction and Retrieval Units. They are separate from the preserved historical keyword baseline; that historical result must not be overwritten or treated as this experiment's matched comparator.

## CPU latency

The recorded incremental reranker timings include window preparation, tokenization, inference, best-window selection and candidate sorting. Percentiles use linear interpolation over all twenty questions per strategy, including questions outside the answerable categories. Model/tokenizer loading is recorded separately and excluded.

| Strategy | Cases | Reranker p50 (ms) | Reranker p95 (ms) |
| --- | ---: | ---: | ---: |
| A | 20 | 2977.1 | 4997.7 |
| B | 20 | 1384.9 | 1738.7 |

B is faster in this one recorded run. Both strategies were measured in fixed order, not in a randomized repeated benchmark. No general speed guarantee or final quality/latency tradeoff is established.

## Learner-reviewed cases

### Multi-document coverage and winning-window limits

[seed-012 review](build-10-seed-012-review.md): In A, the Chancellery passage containing facts 1-3 is reranked at position 16, below the top-five measurement cutoff. The Geneva expected Locator is at position 3, but its winning window excludes the specific automated-decision prohibition required by fact 4. That clause remains in the complete Source Unit and stored Retrieval Unit text. The learner verified all four supporting clauses and confirmed that the two winning windows alone are insufficient.

This separates a ranking/cutoff limitation from a winning-window coverage limitation. A Locator match cannot establish fact coverage. Build 11 must explicitly choose source text under its context budget; it must not assume that every maximum-score window contains every needed fact.

### Related retention periods without exact support

[seed-016 review](build-10-seed-016-review.md): A's first three reranked passages mention six months for certain automatically generated high-risk-system logs, ten years for specified technical documentation, and one year for specified personal-data processing logs. The learner identified those periods and then confirmed that none specifically substantiates the requested retention period for AI-model training logs. Shared vocabulary and a numerical period do not justify transferring an obligation to another object or set of conditions.

This is a limitation in consulted evidence, not proof of absence throughout the Corpus. Raw scores, including negative logits, do not establish an automatic support or Abstention decision. No generated answer has been evaluated.

### English question with a French-only source

[seed-013 review](build-10-seed-013-review.md): Both strategies rank the expected French Geneva training section first. The learner matched all five English required facts to French quotations in both winning windows, including the productivity-tools clause. An English-only metadata filter would remove this source before retrieval. Preserve independent question/source languages when building the answer path.

## Reproduction and checks

The extra backend dependencies are supplied through a temporary `uv run --with` environment; they are not added to the project lockfile, whose hash participates in existing derived/index validation. Direct versions are pinned below; transitive runtime versions are recorded in the raw run. This overlay is not a separately locked dependency environment.

```powershell
uv run --locked --python 3.13 `
    --with "transformers==5.19.0" `
    --with "sentencepiece==0.2.2" `
    --with "torch==2.14.1" `
    python scripts/run_seed_retrieval.py
```

Each inference run writes a new timestamped artifact. Summarize an explicit artifact with:

```powershell
uv run --locked python scripts/summarize_seed_retrieval.py `
    --input "data/eval/results/seed-retrieval.build-10.20261012T220652365419Z.json"
```

The summarizer refuses to overwrite an existing summary. The recorded summary already exists; read it to inspect this run without repeating computation. Ordinary unit tests exercise filtering, RRF, window planning/materialization, preparation with test tokenizers, candidate orchestration, best-window selection and Locator ranks. Real tokenizer/model and batch-invariance checks are explicit separate probes, outside ordinary offline tests.

Final checks executed successfully by the learner:

```powershell
uv run --locked ruff check src scripts tests
```

```powershell
uv run --locked pytest -q
```

Results: Ruff reported `All checks passed!`; pytest reported `195 passed in 25.35s`. Real tokenizer/model probes and the 40-case seed run were verified separately during the guided exercises. These ordinary checks did not repeat the inference experiment.

## Handoff limits

No exhaustive fact-level annotation or passage/fact Recall@5 aggregate has been produced. The three targeted reviews establish specific successes and failures, not all-question support. No generation, citation-output validation, Abstention precision/recall, context-selection implementation or reserved-set evaluation is part of this milestone's measured result.

Do not select the final retrieval path from these twenty seed questions. Keep the models and starting settings identifiable for the development-thirty comparison in Build 13. Build 11 is a separate session and must address source selection (up to eight nonredundant Retrieval Units / 6,000 source-text tokens), inspectable provenance, cited generation and explicit insufficient-support behavior.
