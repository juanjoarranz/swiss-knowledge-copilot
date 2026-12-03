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
# STAGE 2: Final Linux image with Python 3.13.17 + FastAPI
# ============================================================
FROM python:3.13.17-slim

WORKDIR /app

# 1. Tooling and Python dependencies (heavy, rarely change)
COPY --from=ghcr.io/astral-sh/uv:0.13.5 /uv /uvx /bin/
COPY pyproject.toml uv.lock README.md ./
RUN --mount=type=cache,target=/root/.cache/uv \
  uv sync --locked --no-dev --extra reranking --no-install-project

COPY src ./src
RUN uv sync --locked --no-dev --extra reranking

ENV PATH="/app/.venv/bin:$PATH"

# 2. Preload the reranker model (downloads ~1 GB, depends only on src and configs/reranker.v1.json)
COPY configs ./configs
ENV HF_HOME=/app/.cache/huggingface
RUN python -c "import json; from pathlib import Path; from knowledge_copilot.generation.rerank_backend import load_rerank_operation; config = json.loads(Path('configs/reranker.v1.json').read_text(encoding='utf-8')); load_rerank_operation(config)"
ENV HF_HUB_OFFLINE=1

# 3. Preload the tiktoken encoding used for query embeddings
ENV TIKTOKEN_CACHE_DIR=/app/.cache/tiktoken
RUN python -c "import tiktoken; tiktoken.encoding_for_model('text-embedding-3-small')"

# 4. Corpus v2 integrity chain (frozen artifacts, rarely change)
COPY docs/corpus-manifest.md ./docs/corpus-manifest.md
COPY scripts/build_source_units.py \
  scripts/build_retrieval_units.py \
  scripts/build_geneva_reading_order_v2.py \
  scripts/build_vector_indexes_v2.py \
  ./scripts/
COPY data/raw ./data/raw
COPY data/derived/source-units.v1.jsonl \
  data/derived/source-units.v1.manifest.json \
  data/derived/retrieval-units.v1.manifest.json \
  data/derived/retrieval-units.a.v1.jsonl \
  data/derived/retrieval-units.b.v1.jsonl \
  data/derived/geneva-reading-order.v2.manifest.json \
  data/derived/source-units.v2.jsonl \
  data/derived/retrieval-units.a.v2.jsonl \
  data/derived/retrieval-units.b.v2.jsonl \
  ./data/derived/
COPY data/derived/vector-index.a.v2 ./data/derived/vector-index.a.v2
RUN mkdir -p /app/data/eval/results

# 5. Application code and compiled frontend (changes most often -> placed last)
COPY backend ./backend
COPY --from=frontend-builder /frontend/dist ./frontend/dist

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "backend.app.main:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000"]