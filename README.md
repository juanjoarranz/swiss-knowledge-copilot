# Swiss Knowledge Copilot

[![CI](https://github.com/juanjoarranz/swiss-knowledge-copilot/actions/workflows/ci.yml/badge.svg)](https://github.com/juanjoarranz/swiss-knowledge-copilot/actions/workflows/ci.yml)

An auditable **English / French Retrieval-Augmented Generation (RAG) system** over eight public AI governance and data-protection documents from Switzerland, the European Union, and the OECD. Readers can trace every claim to verbatim quotations in its original source language and see explicitly what the available evidence leaves unanswered.

**[Live Public Preview (EN)](https://copilot.juanjoarranz.info/)** · **[Version française (FR)](https://copilot.juanjoarranz.info/fr.html)** · **[Watch Walkthrough (4:52)](https://copilot.juanjoarranz.info/#walkthrough)** · **[Read Case Study 1](https://copilot.juanjoarranz.info/case-study.html)** · **[Author Portfolio](https://cv.juanjoarranz.info/)**

---

## Architecture Overview

![Bilingual RAG request flow in restricted staging: input validation, persistent Azure Table Storage spend gate, BM25 + FAISS hybrid search with local multilingual reranking, structured OpenAI generation, and fail-closed verbatim quote validation.](docs/case-studies/assets/case-study-1/bilingual-rag-architecture.png)

Each request crosses explicit validation, spend-control, and provenance boundaries:

1. **Input & Readiness Gates:** FastAPI validates payload size (`413`) and schema (`422`) and checks `/readyz` before any paid work starts.
2. **Atomic Spend & Rate Gate:** Global limits (**3 requests/min, 25/day UTC**) and atomic micro-USD spend reservations in **Azure Table Storage** using optimistic concurrency (`ETag`), failing closed if the store is unavailable or suspended.
3. **Cross-Lingual Hybrid Retrieval:** **BM25** lexical search + **FAISS** vector search (`text-embedding-3-small`) merged via Reciprocal Rank Fusion (**RRF**) and reranked locally on CPU with a multilingual cross-encoder across all 579 structural units (EN + FR).
4. **Structured Generation & Fail-Closed Quote Validation:** OpenAI Responses API structured JSON output (`complete`, `partial`, or `abstention`) validated locally against the retrieved passages. Unverified drafts are withheld (`HTTP 502`), never served as valid answers.
5. **Privacy-Safe Tracing:** Correlated `X-Request-ID` logs across `api_request_completed` and five `rag_stage_completed` stages (`embedding → retrieval → reranking → generation → validation`) without logging raw questions, prompts, or answers.

---

## Measured Engineering Highlights

| Area | Verified Result | Source |
| --- | --- | --- |
| **Bounded bilingual corpus** | 8 official documents / 15 EN & FR files (579 structural units), including the French-only City of Geneva AI Charter | [Corpus Manifest](docs/corpus-manifest.md) |
| **Retrieval selection (Corpus v1)** | Whole-unit hybrid + reranking lifted reserved **Fact Recall@5 from 86.36% to 93.64% (+7.27 pp vs. matched BM25)** across 11 eligible reserved questions | [Build 13 Report](docs/evaluation/build-13-final-report.md) |
| **Human answer audit (Corpus v2)** | **165/165 (100%)** delivered cited assertions supported across 50 reviewed queries; exposed **42.86% (3/7)** initial abstention recall on unsupported in-domain queries; prompt fix verified **3/3 abstentions** in staging | [Case Study 1](docs/case-studies/case-study-1.md) |
| **Cloud security & FinOps** | Restricted staging on **Azure Container Apps (Switzerland North)** behind **Microsoft Entra ID**, Managed Identity, Key Vault, ETag budget reservations, and a rehearsed **45.01 s** operator pause drill | [Staging Report](docs/evaluation/checkpoint-2-restricted-staging.md) · [Operator Runbook](docs/operations/operator-runbook.md) |
| **Release discipline (Alternative E)** | Forecasted **€15.85/mo** observed staging vs. **€35.65 Azure** under stress (exceeding the independent €35 Azure ceiling); shipped zero-compute static preview on **Azure Static Web Apps + Cloudflare** first, holding live inference behind checks `RC-01`–`RC-07` | [Release Decision](docs/operations/release-decision.md) · [Threat Model](docs/security/threat-model.md) |
| **Automated verification** | **2,113 Python tests + 19 React/Vitest tests**, Ruff linting, Oxlint/TypeScript/Vite build, offline container smoke tests, and Playwright static-preview checks | [CI Workflow](.github/workflows/ci.yml) |

---

## Quickstart (100% Offline — No API Key or Azure Subscription Required)

Evaluators can clone this repository, lint the entire codebase, run the offline automated test suites, and inspect the bilingual static preview locally at zero cost.

### 1. Python core, backend & offline tests

Requires Python 3.13 and [uv](https://docs.astral.sh/uv/).

```bash
uv sync --locked
uv run --locked ruff check src scripts tests backend
uv run --locked pytest -q
```

> Tests that require the locally fetched raw/derived corpus files (`data/raw/`, `data/derived/`, intentionally excluded from Git) skip cleanly on a fresh checkout while all **2,100+ unit and integration tests** execute offline with zero external API calls.

### 2. React / TypeScript frontend

Requires Node.js 22+ and [pnpm](https://pnpm.io/).

```bash
cd frontend
pnpm install --frozen-lockfile
pnpm lint
pnpm test
pnpm build
```

### 3. Browse the static public preview locally

The English and French preview in [preview/](preview/) runs independently of the FastAPI backend:

```bash
python -m http.server 4175 --bind 127.0.0.1 --directory preview
```

Open `http://127.0.0.1:4175/` (EN) or `http://127.0.0.1:4175/fr.html` (FR). *(The walkthrough MP4 is intentionally excluded from Git to keep the repository lightweight; the live hosted walkthrough is available at [copilot.juanjoarranz.info/#walkthrough](https://copilot.juanjoarranz.info/#walkthrough).)*

---

## Documentation & Engineering Artifacts

| Document | Focus |
| --- | --- |
| [Case Study 1](docs/case-studies/case-study-1.md) | Retrieval selection, human answer audit, partial vs. abstention rule, and why live access remains gated |
| [Architecture](docs/architecture.md) & [Glossary](GLOSSARY.md) | System boundaries, core pipeline stages, and domain definitions |
| [Architecture Decision Records (11 ADRs)](docs/adr/) | Corpus selection, direct-SDK core before frameworks, structural units, FAISS-first indexing |
| [Data Flow](docs/security/data-flow.md) & [Threat Model](docs/security/threat-model.md) | Trust boundaries (`TB-01`–`TB-04`), local checks (`TC-01`–`TC-02`), and 5 threat families |
| [Operator Runbook](docs/operations/operator-runbook.md) | Incident triage via `X-Request-ID`, cost-alert containment, admission pause/resume CLI, and 45 s drill record |
| [Release Decision](docs/operations/release-decision.md) & [Static Preview Report](docs/evaluation/checkpoint-3-static-preview.md) | Phased Alternative E release strategy and `RC-01`–`RC-07` live-access gates |
| [Build 13 Evaluation Report](docs/evaluation/build-13-final-report.md) & [Staging Report](docs/evaluation/checkpoint-2-restricted-staging.md) | Golden Set benchmarks, error diagnostics, rollback rehearsal, and monthly Azure FinOps model |

---

## Repository Structure

```text
src/knowledge_copilot/   # Direct-SDK RAG core (corpus ingestion, BM25, FAISS, RRF, reranker, generation, evaluation)
backend/                 # FastAPI service, HTTP contracts, readiness probes, Azure Table Storage ETag admission store
frontend/                # React 19 + TypeScript + Vite SPA for interactive staging
preview/                 # Zero-compute bilingual static preview deployed to Azure Static Web Apps
scripts/                 # Corpus fetch/build, evaluation runners, Docker provenance helper, operator admission CLI
tests/                   # 100+ test modules covering retrieval, generation, evaluation, API contracts, admission & smoke
configs/                 # Pinned embedding, FAISS index, and multilingual cross-encoder configurations
docs/                    # Case Study 1, 11 ADRs, evaluation reports, threat model, data flow, operator runbook
data/eval/               # Frozen 50-question Golden Set, evaluation plans, review ledgers, and audit captures
```

---

## Optional: Local Answering & Container Build

Running live queries or building the Docker container requires `OPENAI_API_KEY`, the optional reranker extra (`uv sync --locked --python 3.13.17 --extra reranking`), and locally fetched/derived Corpus v2 artifacts (`data/raw/` and `data/derived/`):

```powershell
# Inspect CLI options without paid calls
uv run --locked python scripts/answer_question.py --help

# Prepare verified Corpus v2 provenance context and build the single-origin container
$provenance = '.scratch/flagship-v1-public-demo/corpus-provenance'
uv run --locked python scripts/prepare_demo_corpus_provenance.py --output $provenance
docker build --build-context "corpus-provenance=$provenance" `
    --tag swiss-knowledge-copilot:local .
```

See the [Build 11 report](docs/evaluation/generation-build-11.md) and [Static preview operations](docs/operations/static-preview.md) for prerequisites and reproduction details.

---

## Disclaimers & License

- **Informational only:** Swiss Knowledge Copilot does not provide legal advice or certify regulatory compliance. Literal quote validation guarantees traceability to retrieved passages, not legal entailment.
- **License & corpus attribution:** Original source code and documentation are licensed under the [MIT License](LICENSE). Raw official corpus files are not redistributed; quoted excerpts in evaluation artifacts and saved examples remain the property of their respective Swiss, EU, and OECD publishers.
