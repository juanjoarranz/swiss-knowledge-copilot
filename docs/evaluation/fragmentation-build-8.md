# Build 8 — Retrieval Unit fragmentation

## Method

Both strategies use the same 579 versioned Source Units from Build 7.

- **A — structure first:** one complete Retrieval Unit per Source Unit for this Corpus snapshot.
- **B — source-bounded windows:** up to 1,500 Python characters per window, with 200 characters of overlap. Short Source Units stay whole. Character-position cuts may split words, sentences, or paragraphs; windows respect Source Unit boundaries but not necessarily their internal structure.
- Retrieval IDs include the source variant, strategy, configuration and window number. Each record retains its parent Source Unit ID, language-independent Locator, language, and character offsets.
- Token counts use `cl100k_base`. P50 and P95 use the nearest-rank method.

## Size results

| Strategy | Units | Total tokens | Characters P50 / P95 / max | Tokens P50 / P95 / max |
| --- | ---: | ---: | ---: | ---: |
| A | 579 | 244,387 | 1,077 / 5,522 / 19,001 | 268 / 1,426 / 5,158 |
| B | 1,046 | 267,195 | 1,313 / 1,500 / 1,500 | 278 / 425 / 563 |

B adds 467 Retrieval Units, repeats 93,400 characters through overlap, and adds 22,808 measured tokens (about 9.3% over A). The 6,000-token figure is the project's initial **aggregate source-text budget for generation** in Build 11, not a model limit for an individual Retrieval Unit. A's maximum is 5,158 tokens under this `cl100k_base` measurement, so no technical split is needed under that reference for this snapshot. Later stages must check their actual model tokenizers and complete context budgets.

## Reproduction and integrity

To build the artifacts, run `uv run python scripts/build_retrieval_units.py` from the repository root. The builder checks the Source Unit JSONL against its Build 7 manifest, validates both strategies, writes deterministic JSONL files under `data/derived/`, and records input and output hashes in the local retrieval manifest.

- Input fingerprint: `7b73192428e37060a229248f162bba210317cffaff470646d32c02401aa73f3e`
- A JSONL SHA-256: `ae796b9918febee3c57e40b64b6fffa7db423202828c49c6d4ac7528f7679c88`
- B JSONL SHA-256: `9cec60dc25fc9b6e4f2ff120688a07482289808876e24c5b709645e58d5ab8f8`

The integrity validator rejects duplicate IDs, unresolved parents, mismatched metadata or source text, coverage gaps, and redundant windows. Every Retrieval Unit resolves to its parent Source Unit. For PDF sources, the parent provides the recorded source-level page span; HTML sources have no PDF pagination. The five focused fragmentation tests pass.

## Reproducing the statistics

To calculate the table from the saved artifacts, run from the repository root:

```powershell
uv run python scripts/report_fragmentation.py
```

This command reads the persisted Source Unit and Retrieval Unit JSONL files; it does not rebuild or modify them. It checks the SHA-256 hashes of the source JSONL, source manifest, and both retrieval JSONL files against `retrieval-units.v1.manifest.json`, validates Retrieval Unit provenance and coverage with `validate_retrieval_units`, and checks unit counts against the manifest before printing the table.

- **Units:** the number of persisted Retrieval Units for each strategy.
- **Characters per unit:** `len(part.text)`, counting Python characters, not bytes.
- **Tokens per unit:** `len(encoding.encode(part.text))`, using `tiktoken.get_encoding("cl100k_base")` independently for each Retrieval Unit, with no metadata.
- **Total tokens:** the sum of the per-unit token counts, not the token count of concatenated texts.
- **P50 / P95:** sort the per-unit sizes in ascending order and take the value at position `ceil(p * N / 100)`, counting from 1, where `N` is the number of units and `p` is 50 or 95. Apply this nearest-rank rule separately to character and token sizes.
- **Max:** the largest per-unit size, separately for characters and tokens.
- **Repeated characters in B:** `sum(characters_B) - sum(characters_A)`.
- **Additional measured tokens in B:** `sum(tokens_B) - sum(tokens_A)`.

## Interpretation and limits

These measurements describe size and provenance, not retrieval quality. The matched retrieval comparison will follow once the retrieval methods and development questions exist. `cl100k_base` counts do not replace the later embedding, reranker, and prompt-specific truncation checks. A window linked to a multi-page Source Unit does not yet identify an exact page within that source span.

The specification's earlier planning counts used the previous extractor. The Build 7 derived Source Units are the input for these measured Build 8 results.