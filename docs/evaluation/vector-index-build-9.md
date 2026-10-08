# Build 9 — OpenAI embeddings and persistent FAISS indexes

Verification date: 2026-10-08.

## Configuration

- Direct OpenAI SDK with `text-embedding-3-small`.
- 1,536 embedding dimensions.
- Exact FAISS `IndexFlatIP` search over L2-normalized vectors.
- Strategy A: 579 indexed Retrieval Units.
- Strategy B: 1,046 indexed Retrieval Units.
- Embedding cache keyed by model, dimensions and exact UTF-8 text hash.
- Reconstruction settings: `configs/vector-index.v1.json`.

Each bundle contains `index.faiss`, `rows.json` and `manifest.json`.
Rows retain Retrieval Unit text, deterministic IDs, offsets and Source Unit
provenance. Input fingerprints cover raw sources, derived inputs, relevant
code, dependencies, embedding configuration and index settings.

## Commands

Run from the repository root.

Inspect the build plan without API requests:

```powershell
uv run python scripts/build_vector_indexes.py --strategy both --dry-run
```

Build missing indexes, explicitly permitting paid embeddings:

```powershell
uv run python scripts/build_vector_indexes.py --strategy both --allow-paid
```

Reuse valid existing indexes without re-embedding:

```powershell
uv run python scripts/build_vector_indexes.py --strategy both
```

Explicitly rebuild indexes using cached embeddings where available:

```powershell
uv run python scripts/build_vector_indexes.py --strategy both --rebuild
```

A cache miss requires `--allow-paid`. Stale derived inputs must first be
regenerated with the source and retrieval build scripts; rebuilding only
the vector indexes does not repair stale upstream artifacts.

Run a cached query with both metadata filters:

```powershell
uv run python scripts/search_vector_indexes.py --strategy both --query "Public information about Swiss organizations." --language en --doc-id fadp --k 3
```

Queries absent from the cache require explicit `--allow-paid` permission
and valid credentials.

## Verification

- Full test suite: 98 passed in 18.86 seconds.
- `uv run ruff check src scripts tests`: all checks passed.
- Ordinary unit tests use offline fixtures and mocks.
- Bundle reload preserves search results and source provenance.
- Modified bundle files and stale fingerprints are rejected.
- Existing indexes were reused without credentials or embedding calls.
- Cached full rebuild preserved identical index and row bytes.
- Rebuild manifests correctly updated the changed code fingerprint.
- English and French searches were repeatable for both strategies.
- Language and document filters selected the correct eligible rows.
- An absent document produced zero eligible rows and no results.
- Returned IDs, offsets and source metadata matched the stored rows.
- Cached query verification left the usage ledger unchanged.
- `.env`, raw documents, embedding caches and generated indexes are
  Git-ignored.

## Recorded usage and evidence

- Initial two-text embedding smoke: USD 0.00000032.
- Initial full index build: USD 0.00901488 additional recorded usage.
- Cached full rebuild: USD 0 additional recorded usage.
- Ledger total at the verified rebuild: USD 0.00901530.

These are locally recorded usage costs, not a provider billing hard cap.

Evidence files:

- `data/eval/results/api-usage.v1.jsonl`
- `data/eval/results/embedding-smoke.v1.json`
- `data/eval/results/vector-build.initial.v1.json`
- `data/eval/results/vector-build.v1.json`
- `data/eval/results/vector-search-smoke.v1.json`

The latest build report describes the cached rebuild. The separate initial
report preserves the original paid build evidence.

## Limits and handoff

This milestone verifies indexing, caching, filtering, persistence and
traceability. It does not establish retrieval quality or compare the
effectiveness of fragmentation strategies.

Existing extraction limitations remain documented in the ingestion audit.
Rebuild backups remain local and Git-ignored.

Build 10 will compare BM25, vector, RRF and reranked retrieval under matched
questions, filters and settings.