# ============================================================
# STAGE 1: Build the React frontend (Node 24 + pnpm 10.33.0)
# ============================================================
FROM node:24-slim AS frontend-builder

WORKDIR /frontend

# Activate the exact pnpm version declared in frontend/package.json
RUN corepack enable && corepack prepare pnpm@10.33.0 --activate

# Copy dependency manifests first to leverage Docker layer caching
COPY frontend/package.json frontend/pnpm-lock.yaml ./
RUN pnpm install --frozen-lockfile

# Copy the rest of the frontend source and build (/frontend/dist)
COPY frontend/ ./
RUN pnpm run build

# ============================================================
# STAGE 2: Shared Python 3.13.17 + uv third-party dependencies
# ============================================================
FROM python:3.13.17-slim AS python-deps

WORKDIR /app

# Tooling and third-party Python dependencies (heavy, rarely change)
COPY --from=ghcr.io/astral-sh/uv:0.13.5 /uv /uvx /bin/
COPY pyproject.toml uv.lock README.md ./
RUN --mount=type=cache,target=/root/.cache/uv \
  uv sync --locked --no-dev --extra reranking --no-install-project

ENV PATH="/app/.venv/bin:$PATH"

# ============================================================
# STAGE 3: Download pinned reranker files from Hugging Face
# ============================================================
FROM python-deps AS reranker-artifacts

COPY configs/reranker.v1.json ./configs/reranker.v1.json
COPY scripts/download_demo_reranker.py ./scripts/download_demo_reranker.py

ENV HF_HOME=/app/.cache/huggingface
RUN python scripts/download_demo_reranker.py

# ============================================================
# STAGE 4: Final Linux image with Python 3.13.17 + FastAPI
# ============================================================
FROM python-deps

# 1. Preloaded reranker cache from reranker-artifacts (offline at runtime)
ENV HF_HOME=/app/.cache/huggingface
COPY --from=reranker-artifacts /app/.cache/huggingface/hub /app/.cache/huggingface/hub
ENV HF_HUB_OFFLINE=1

# 2. Preload the tiktoken encoding used for query embeddings
ENV TIKTOKEN_CACHE_DIR=/app/.cache/tiktoken
RUN python -c "import tiktoken; tiktoken.encoding_for_model('text-embedding-3-small')"

# 3. Frozen Corpus v2 and its original build inputs.
# Prepare the named corpus-provenance context with scripts/prepare_demo_corpus_provenance.py.
ENV DEMO_CORPUS_ROOT=/app/corpus-build
COPY --from=corpus-provenance / /app/corpus-build/
COPY data/raw /app/corpus-build/data/raw
COPY data/derived/source-units.v1.jsonl \
  data/derived/source-units.v1.manifest.json \
  data/derived/retrieval-units.v1.manifest.json \
  data/derived/retrieval-units.a.v1.jsonl \
  data/derived/retrieval-units.b.v1.jsonl \
  data/derived/geneva-reading-order.v2.manifest.json \
  data/derived/source-units.v2.jsonl \
  data/derived/retrieval-units.a.v2.jsonl \
  data/derived/retrieval-units.b.v2.jsonl \
  /app/corpus-build/data/derived/
COPY data/derived/vector-index.a.v2 /app/corpus-build/data/derived/vector-index.a.v2
RUN mkdir -p /app/data/eval/results

# 4. Runtime configs and project package installation (changes more often than models/corpus)
COPY configs ./configs
COPY src ./src
RUN --mount=type=cache,target=/root/.cache/uv \
  uv sync --locked --no-dev --extra reranking

# 5. Application code and compiled frontend (changes most often -> placed last)
COPY backend ./backend
COPY --from=frontend-builder /frontend/dist ./frontend/dist

EXPOSE 8000

# --no-access-log disables Uvicorn's access log while preserving application traces.
CMD ["python", "-m", "uvicorn", "backend.app.main:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
