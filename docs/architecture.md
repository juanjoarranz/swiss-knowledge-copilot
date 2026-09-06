# Architecture

## Purpose

The Swiss Knowledge Copilot is built for the **Primary User** — a compliance analyst at a Swiss organisation who needs to consult Swiss and EU documents on AI, data protection, and responsible deployment covered by the **Corpus**. The copilot may only answer using information backed by the Corpus and must cite the supporting evidence, producing an **Auditable Answer**. At present, a BM25 search returns up to five **Retrieval Units** per question without generating any answer. Response generation with citations will be added in a later phase.

## Question flow

1. **User question:** the user states what they want to know.
2. **Document retrieval:** BM25 searches and ranks Retrieval Units from the Corpus according to the words in the question.
3. **Selected context:** the texts of the selected units are gathered to be provided to the model; the identifiers make it possible to locate those texts, but on their own they do not contain the evidence.
4. **Model answer:** the model will draft a response using only that context; if the context proves insufficient, it must state that limitation.
5. **Citations:** the references will make it possible to locate the passages that support the claims in the answer.

Currently, the search returns identifiers and scores; preparing the context for a model, generating an answer, and providing citations are future work.

## RAG pipeline diagram

```mermaid
flowchart TD
    Q["User question"] --> R["Document retrieval (current: BM25)"]
    C["Corpus"] --> R
    R --> S["Selected context (future)"]
    S --> M["Model answer (future)"]
    M --> T["Citations (future)"]
```

The arrow between the model answer and citations represents the conceptual flow: citations must support the claims while the answer is being built, and it will not be enough to attach references to a text without checking their relationship.

## Retrieval evaluation

The **Seed Evaluation Set** contains 20 questions, and each search returns up to five Retrieval Units. Retrieval metrics are computed over the 13 answerable questions. **Recall@5** measures what proportion of the expected evidence is recovered among those five results, averaged per question. **MRR@5** measures the position of the first expected result: finding it earlier yields a higher score, and a question contributes zero when no expected unit appears among the top five results. These metrics evaluate evidence retrieval; they do not evaluate generated answers.

See [Keyword Baseline v1](evaluation/keyword-baseline.md) for measured results and failure analysis.

## Boundaries and abstention

- The system must answer only with evidence from the **Corpus**; when that evidence is insufficient, it must say so explicitly rather than fill the gap with outside knowledge.
- Today, BM25 reports `no evidence` only when none of the question's terms appear in any Retrieval Unit — an *abstention proxy* that merely checks for word matches.
- Lexical matches, however, do not guarantee sufficient evidence: passages can share vocabulary with the question without supporting an answer. In the recorded evaluation, the proxy never triggered for any of the 20 questions, including those outside the domain.
- The system serves an informational purpose and does not provide legal advice; its current scope covers public documents in English and French, with no private or user-uploaded documents.