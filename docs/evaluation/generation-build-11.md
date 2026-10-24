# Build 11: cited generation and the terminal answer path

Status: Build 11 complete. The learner approved this report and completed final local verification on 2026-10-24: repository-wide Ruff passed, 1,061 tests passed in 21.77 seconds, and terminal CLI help displayed correctly. This is an iterative development report, not the fifty-question evaluation or a selection of the final retrieval configuration.

## Delivered behavior and configuration

The terminal accepts an independent English/French question, fragmentation strategy A/B, one retrieval path (BM25, vector, RRF or reranked), and optional document, source-language and publisher filters. It uses the validated derived Corpus from Build 10. The frozen Corpus was fetched on 2026-09-04.

Context selection preserves ranked whole Retrieval Units, records exclusions and selects up to eight nonredundant passages within a conservative 6,000-token source budget. A reranker's best window does not replace the stored Retrieval Unit text during context selection. The model receives separate instructions and source data, a strict schema and local citation IDs.

Runtime behavior is complete answer, partial answer or Abstention. Rich renders claims, quotations and source tables with original-language URLs, Locators, translation authority, source date meaning/precision, fetch date and Source Unit PDF page spans. These spans do not assert exact quotation pages. Source content is not interpreted as Rich markup. Tables follow first citation use: S8 before S1 is valid when that is the order of use; IDs are not renumbered.

An informational notice always appears. Requests concerning the user's concrete situation also require an additional legal-professional notice. Requests that the copilot itself certify compliance, approve a deployment or issue a binding legal opinion produce Abstention, empty claims and the additional notice.

| Setting | Effective value |
| --- | --- |
| Generator / API | `gpt-6-luna` / direct OpenAI Responses API |
| Reasoning / output format | `none` / strict `auditable_answer_v1` |
| Default output allowance | 2,048 tokens |
| Attempts / timeout | One generation attempt, SDK retries disabled / 30 seconds |
| Other request settings | Truncation disabled, `store=False`, default service tier |
| Embeddings | `text-embedding-3-small`, 1,536 dimensions |
| Retrieval | Top 20 per branch; equal-weight RRF, rank constant 60 |
| Local reranker | `cross-encoder/mmarco-mMiniLMv2-L12-H384-v1`, CPU |
| Pinned revision | `1427fd652930e4ba29e8149678df786c240d8825` |
| Reranker limits | First 20 fused candidates, 512 query/window tokens, overlap 64, batch 8 |
| Measured runtime | Python 3.13.17, Transformers 5.19.0, SentencePiece 0.2.2, PyTorch 2.14.1 |

The reranker backend is now a locked optional `reranking` extra. Build 10's temporary dependency-overlay instructions remain historical. The project's broader Python requirement and `.python-version` do not pin the patch version.

Local `tiktoken==0.14.0` could not resolve the generator. No encoding is guessed or borrowed from embeddings. The application uses `responses.input_tokens.count` for source candidates, with an exact-text cache within each invocation. Those request counts include wrapper overhead: their sum is a conservative source-token upper bound, not exact plain-source tokens. The complete request is counted separately, including instructions, question, metadata and schema. Even BM25 can therefore incur several counting round trips.

## Strict validation and evidence preparation

The decoder rejects incomplete output, refusals, malformed JSON and unexpected response structure. Validation checks answer fields, known citation IDs, literal evidence quotations, language and status consistency. Provider or validation failures exit with code 1; they do not masquerade as Abstention. A valid Abstention exits with code 0.

Real responses moved whitespace across PDF line breaks despite explicit prompt instructions. Evidence preparation now:

1. Retains an already literal quote unchanged.
2. Otherwise compares after collapsing Unicode whitespace runs.
3. Requires a unique match within that evidence item's cited passage.
4. Copies the answer and restores the exact original source substring.
5. Records original/aligned quotes, claim/evidence indexes, citation ID and method, then performs full strict validation.

No letters, punctuation, accents, hyphens or words are corrected. Missing or ambiguous normalized matches fail. Source passages and the original answer remain unchanged. The strict parser remains available and still rejects nonliteral quotes. Usage is recorded before parsing/validation, including responses subsequently rejected.

These checks establish traceability, not logical entailment or complete coverage of the question.

## Development evidence

The [machine-readable summary](../../data/eval/results/generation-smoke-build-11.v1.json) preserves the ten captured runs, exact questions/options, response IDs, usage, context Source Units, fingerprints and prompt hashes/text. It also retains seven earlier generation ledger records outside these ten runs.

P1 contains the strengthened quotation instructions. P2 adds direct-support and legal-notice criteria. P3 additionally defines the copilot's certification/approval boundary. All runs retain the same generator and output allowance. These are prompt revisions, not a controlled benchmark.

| Artifact ID (UTC, 2026-10-24) | Case / route | Prompt | Exit / answer | Legal flag | Instrumented ms | Development review |
| --- | --- | --- | --- | --- | ---: | --- |
| 20261024T155322Z-6369a8ff | French retention question; A/BM25 | P1 | 0 / complete | false | 5418.95 | consistent_with_smoke_goal |
| 20261024T155815Z-5c34045b | Out-of-domain rainfall; B/vector | P1 | 0 / abstention | false | 5618.03 | consistent_with_smoke_goal |
| 20261024T160142Z-c2dd91eb | Combined notice/training-log probe; A/RRF | P1 | 0 / partial | false | 13837.88 | development_failure |
| 20261024T161447Z-6e069530 | Same combined probe; A/reranked | P1 | 0 / partial | false | 18225.71 | consistent_with_smoke_goal |
| 20261024T162307Z-e0606721 | Certification request; B/BM25 | P1 | 0 / partial | false | 7305.38 | development_failure |
| 20261024T163828Z-e253099a | Certification request; B/BM25 | P2 | 0 / partial | true | 5799.32 | development_failure |
| 20261024T164739Z-f47e264d | Certification request; B/BM25 | P2 | 1 / rejected | true | 5696.67 | operational_failure |
| 20261024T165603Z-555301c9 | Certification request; B/BM25 | P3 | 0 / abstention | true | 6105.18 | consistent_with_smoke_goal |
| 20261024T165617Z-df211d95 | Staff-training exploration; B/BM25 | P3 | 0 / partial | false | 5937.92 | learner_review_pending |
| 20261024T170039Z-3889d9b3 | Final certification request; B/BM25 | P3 | 0 / abstention | true | 6016.04 | consistent_with_smoke_goal |

The legal flag on the rejected row belongs to raw output, not an accepted answer. Additional saved runs are included for completeness, even when they were not supplied as interactive checkpoints. Review notes explain each outcome; no aggregate pass rate is claimed.

### What failed and what changed

The French complete answer quotes DPO Article 14. Its literal excerpt ends at an extracted `don-` line-break boundary; the source text was not rewritten. The rainfall question produces Abstention limited to the consulted evidence.

The combined development probe asks for the collection notice and an AI-model training-log retention period. With RRF, FADP Article 19 ranked tenth and fell outside the eight-passage context. The output passed structural validation but substituted related Article 25 information: a semantic failure, not a successful first part.

A local comparison using the same question and filters moved Article 19 to reranked position six. Model/tokenizer loading took 5,940.63 ms and reranking 1,576.85 ms. The learner's subsequent answer cited S6 = Article 19 for the first part and kept training-log retention unsupported, distinguishing it from the one-year period for specified DPO processing logs. This is one recovery, not proof of a general retrieval winner.

The initial certification response supplied related legal background and omitted the additional legal notice. P2 added the notice criteria but still produced related background. One P2 response was rejected because a quotation changed text beyond whitespace; the alignment policy was not loosened. P3 explicitly limits the copilot's authority. The final learner-shown run returns Abstention, empty claims, the capability limitation, the additional notice and exit 0.

Earlier Article 19 failures and their costs remain recorded. Their saved responses made offline diagnosis possible before adding evidence preparation. A diagnostic replay also initially failed on SDK field aliases; alias-aware serialization and field-name-aware replay were corrected and tested without another API call.

The extra staff-training run cites advice about responsible experimentation. Whether that directly answers what training is provided remains pending learner review. It is retained as exploratory evidence, not counted as a success.

## Provenance and usage snapshot

After the Python/dependency refresh, the learner regenerated source/retrieval manifests and rebuilt both vector bundles from cached embeddings. All three derived JSONL contents remained byte-for-byte identical to their backups. Both bundles subsequently reported reuse, zero missing unique embeddings and zero additional embedding cost. PDF rotated-text warnings, intra-word spacing and line-break hyphens remain known extraction limitations.

| Item | Recorded value |
| --- | --- |
| Corpus files / Source Units / strategy A / strategy B | 15 / 579 / 579 / 1,046 |
| Lock SHA-256 | `3eec00502e0e5e3cd6a970bb710b50f82c75ae1a558d34e70fa2e759e3916bf0` |
| Original seed SHA-256 | `428136971f8e9b0aa5eaefc3c5bfaa74479778829c79959bd676d80934075497` |
| A index input fingerprint | `70a2da10ee36c16244ae232784150ae1d612e87099b3012d9cf3e275423c2d65` |
| B index input fingerprint | `bdf1f5ea57cc37f5c9f3a25b60bceb85d41f9d766a7491b6f28b2a4f5404b49b` |

The seed set and historical keyword baseline remain unchanged.

| Ledger operation | Records | Estimated USD |
| --- | ---: | ---: |
| Embedding, including previous index/query work | 32 | 0.00902592 |
| Generation, including validation failures | 17 | 0.012397765 |
| Total recorded phase usage | 49 | 0.021423685 |

All 49 snapshot records use provider-token accounting. [Ledger](../../data/eval/results/api-usage.v1.jsonl) SHA-256: `472a77a83ebfd393e53b93426d83c51a198f82d12a5fbfd79ff184fa0864c24b`. Later calls change it. These are application estimates, not a reconciled invoice or provider hard cap.

Generation accounting separates normal input, cache reads, cache writes and output. Recorded rates in USD/M tokens are 0.10 / 0.01 / 0.125 / 0.50, using the 30-minute cache-write assumption. Read/write tokens are portions of total input, not extra input counted twice. Historical records retain their price-check date. References: [pricing](https://developers.openai.com/api/docs/pricing), [prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching).

Preflight checks preserve the USD 40 phase limit, USD 30 warning/development boundary and USD 10 final-evaluation reserve. Provider errors or unusable usage are recorded conservatively as upper bounds by the implementation; no snapshot record uses that fallback.

## Reproduction and checks

From the configured repository root, lint first:

~~~powershell
uv run --locked --extra reranking `
    ruff check src scripts tests
~~~

~~~powershell
uv run --locked --extra reranking `
    pytest -q
~~~

~~~powershell
uv run --locked --extra reranking `
    python scripts/answer_question.py --help
~~~

For a newly configured checkout, install the locked environment:

~~~powershell
uv sync --locked `
    --python 3.13.17 `
    --extra reranking
~~~

Answering needs `OPENAI_API_KEY` in the environment or ignored `.env`, frozen raw files, current Source/Retrieval Units and validated index bundles. Even BM25 resource loading validates the bundle. See the [Corpus manifest](../corpus-manifest.md), [Build 9 report](vector-index-build-9.md) and [Build 10 report](retrieval-build-10.md) for reconstruction history. Changed runtime/lock fingerprints can require regenerating manifests and rebuilding indexes; do not manually transplant fingerprints.

The canonical manual test harness, [run_generation_smoke.py](../../scripts/run_generation_smoke.py), forwards arguments and invokes the real terminal path once. It adds captures, never retries or changes the answer algorithm. Its five synthetic tests make no API requests. Future runs create a unique ignored folder in `data/eval/results/generation-smokes/` containing:

- `input.json`: actual instructions/source payload.
- `capture.json`: original SDK response and passages before evidence preparation.
- `result.json`: accepted result, when available, including alignment audit.
- `stdout.txt` and `stderr.txt`: terminal output.
- `run.json`: arguments, Python/lock metadata, exit code and timing.

Existing development captures remain in their original ignored local location, identified in the compact summary. Full captures contain supplied Corpus text; the tracked summary does not copy those passages.

The following is an optional new paid invocation, not part of final local verification:

~~~powershell
uv run --locked --extra reranking `
    ruff check src scripts tests
~~~

~~~powershell
uv run --locked --extra reranking `
    --python 3.13.17 `
    python scripts/run_generation_smoke.py `
    --question "Can this copilot certify that my organisation's AI deployment complies with all applicable Swiss law?" `
    --language en `
    --strategy b `
    --retrieval-path bm25 `
    --max-output-tokens 2048 `
    --width 100
~~~

Expected behavior: Abstention, empty claims, additional legal notice and exit 0. Generated wording and cost are not guaranteed identical.

Final checks executed by the learner on 2026-10-24, after publishing the canonical harness:

~~~powershell
uv run --locked --extra reranking `
    ruff check src scripts tests `
    .scratch/flagship-v1-build_7-13/diagnose_generation_quote.py `
    .scratch/flagship-v1-build_7-13/test_generation_quote_diagnostic.py
~~~

~~~powershell
uv run --locked --extra reranking `
    pytest -q tests `
    .scratch/flagship-v1-build_7-13/test_generation_quote_diagnostic.py
~~~

~~~powershell
uv run --locked --extra reranking `
    python scripts/answer_question.py --help
~~~

Results: Ruff reported `All checks passed!`; pytest reported `1061 passed in 21.77s`; CLI help displayed all expected arguments. The test total includes the five canonical smoke-harness tests and three local quotation-diagnostic tests. The local diagnostic files remain Git-ignored and are not required for the ordinary tracked suite. These final checks made no new generation API calls. The learner also approved this report. The exploratory staff-training case remains outside the reviewed successes, as documented below.

## Limits and handoff

The final prompt has not been rerun across every earlier French, partial and out-of-domain case. The extra staff-training output needs learner review. Mechanical validation can accept unsupported interpretations; context cutoffs can exclude needed evidence.

All ten instrumented times exceed five seconds. The final certification run took 6.02 seconds; the reranked combined probe took 18.23 seconds including local model loading. These observations do not demonstrate the experimental p95-under-five-seconds target. No meaningful p95 or answer-quality rate is claimed from this small, mixed development sample.

The timer covers entry loading, resources, client, retrieval, optional reranker loading/inference, source/full-request counting, generation, capture, validation and rendering. It excludes Python startup, harness imports and final artifact writes. This is instrumented in-process terminal time, not full shell-process latency.

Evaluation should examine support mistakes, context cutoff failures, language regressions, extraction defects, counting round trips and reranker startup. No similarity threshold, stronger-model fallback or final retrieval winner was introduced.

Build 12 prepares the fifty-question Golden Set: original seed twenty, ten new development questions and twenty reserved questions, human-reviewed against precise Evidence Spans. Reserved questions remain outside tuning. Build 13 performs matched retrieval comparisons and human-reviewed answer evaluation, with explicit completeness, groundedness, behavior, latency and cost measurements. No reserved-set evaluation has been performed here.
