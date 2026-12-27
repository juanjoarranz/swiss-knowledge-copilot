# Swiss Knowledge Copilot

Swiss Knowledge Copilot answers questions in English and French about AI governance and data protection. Readers can check each claim against quoted passages in eight public documents from Switzerland, the EU and the OECD.

**[Try the public preview](https://copilot.juanjoarranz.info/)** · [Watch the walkthrough](https://copilot.juanjoarranz.info/#walkthrough) · [Français](https://copilot.juanjoarranz.info/fr.html)

**[Case Study 1 · Building and evaluating a bilingual RAG system](docs/case-studies/case-study-1.md)** explores how I chose the retrieval pipeline and why a well-cited response can still leave a question unanswered.

The local terminal application supports independent English and French questions, BM25/vector/RRF retrieval, optional local multilingual reranking and structured cited generation. It returns a complete answer, a partial answer or Abstention. The [Build 13 evaluation](docs/evaluation/build-13-final-report.md) records the retrieval selection and exploratory answer-quality results.

The React and FastAPI demo remains restricted to approved users. The [release plan](docs/operations/release-decision.md) records the published self-guided preview and keeps live questions on hold until the release checks pass and the owner approves access. The [staging report](docs/evaluation/checkpoint-2-restricted-staging.md) covers the tested releases, rollback rehearsal and cost scenarios.

## Local checks

From a configured repository checkout, lint before other checks:

```powershell
uv run --locked --extra reranking `
    ruff check src scripts tests
```

```powershell
uv run --locked --extra reranking `
    pytest -q
```

```powershell
uv run --locked --extra reranking `
    python scripts/answer_question.py --help
```

## Review the static preview locally

Serve only [preview/](preview/) from the repository root. The English and French pages include five saved examples and an English case study. They run independently of the React and FastAPI application. The walkthrough is hosted on the same site. Its MP4 is intentionally excluded from Git, so local playback and deployment require the retained web copy. See [static preview operations](docs/operations/static-preview.md) and the [Checkpoint 3 report](docs/evaluation/checkpoint-3-static-preview.md).

```powershell
python -m http.server 4175 --bind 127.0.0.1 --directory preview
```

Open [the local preview](http://127.0.0.1:4175/). To check both languages, citation navigation and local-only requests, run `python tests/check_static_preview.py` with a Python installation that has Playwright and its Chromium browser. This optional check starts a separate local server and applies the headers from `staticwebapp.config.json`. The basic HTTP server above serves files only.

## Build the demo container

With the frozen raw and derived Corpus v2 files available locally, prepare the
named Docker context from the recorded build inputs in Git history:

```powershell
$provenance = '.scratch/flagship-v1-public-demo/corpus-provenance'

uv run --locked python scripts/prepare_demo_corpus_provenance.py --output $provenance

docker build --build-context "corpus-provenance=$provenance" `
    --tag swiss-knowledge-copilot:local .
```

The image installs the current application dependencies with the root lockfile.
Its separate Corpus directory contains the frozen artifacts and the exact build
inputs required to verify their original hashes.

## Environment and answering

The measured development runtime is Python 3.13.17. Install the locked project, development tools and optional reranker backend with:

```powershell
uv sync --locked `
    --python 3.13.17 `
    --extra reranking
```

Actual answering requires `OPENAI_API_KEY` in the environment or an ignored local `.env`, frozen raw Corpus files, current derived records and validated vector bundles. Generation uses `gpt-6-luna` with `reasoning.effort="none"`; embeddings use `text-embedding-3-small`. Normal answer commands make API requests; ordinary tests and CLI help do not.

The [Build 11 report](docs/evaluation/generation-build-11.md) documents prerequisites, provenance, paid-run reproduction, failures and limits. The compact [smoke summary](data/eval/results/generation-smoke-build-11.v1.json) preserves prompt revisions and development outcomes. Full smoke captures remain local and ignored.

The application is informational and cannot certify legal compliance. Literal evidence checks establish traceability; human evaluation must still assess whether evidence supports the claims.

See [GLOSSARY.md](GLOSSARY.md) for domain terms, [docs/adr](docs/adr/) for decisions and the [Build 10 report](docs/evaluation/retrieval-build-10.md) for the preceding retrieval experiment.
