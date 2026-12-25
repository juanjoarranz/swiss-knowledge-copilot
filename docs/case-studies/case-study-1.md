# Swiss Knowledge Copilot: Building and evaluating a bilingual RAG system

I built Swiss Knowledge Copilot to help readers verify claims about AI governance and data protection against [eight public documents](../corpus-manifest.md). Readers can ask an independent question in English or French, trace every claim to original wording in its source language and see which parts of the question the evidence leaves open. The application is informational and does not provide legal advice.

The [request flow](../security/data-flow.md#what-happens-to-a-question) routes each question through input validation, a persistent spend gate, local search and reranking, external model calls and local citation checks. The hardest design decision was when to answer. **A passage can support every word of a response and still leave the reader’s question unanswered.**

**At a glance**

- **Corpus:** Eight frozen public documents from Switzerland, the EU and the OECD (15 English and French files, including the French-only City of Geneva AI Charter).
- **Architecture:** Python RAG core (BM25 + FAISS hybrid search, reciprocal rank fusion, local multilingual reranking, structured JSON output and literal quote validation) behind FastAPI and React on Azure Container Apps.
- **Evaluation:** Separate retrieval comparison on Corpus v1 (30 development and 20 reserved questions) and exploratory human-reviewed answer evaluation on Corpus v2 (50 questions).
- **Cost & abuse controls:** Global rate limits (3 requests/minute, 25/day), atomic monthly spend reservations in Azure Table Storage and a rehearsed manual pause control.
- **Release status:** Restricted staging behind Microsoft Entra ID; static preview planned first, with live public questions on hold until infrastructure spend is bounded under public traffic.

![In restricted staging, the app reserves budget, retrieves and reranks passages, requests a draft and checks quotations. It can return a complete or partial answer, abstain or report a controlled error.](assets/case-study-1/bilingual-rag-architecture.png)

## One question, two different levels of support

One English test asked what federal staff should check before reusing generative AI output and how much each department must budget for training each year.

| What the reader asked for | What the system returned in staging |
| --- | --- |
| Checks before reuse | Verify accuracy, check completeness and compare the results with other sources. |
| Annual training budget in CHF | The retrieved passages gave no amount. The system left this part unanswered. |

Under the evaluation rubric, this counted as a **correct partial answer**. The structured response paired supported claims and verbatim quotations with an explicit list of unanswered parts. Withholding the whole answer would have lost useful guidance; supplying a figure would have gone beyond the evidence. The [earlier review of this question](../evaluation/reviews/build-13-answer-dev-001-005.v2.md#dev-004--federal-results-checking-and-unsupported-training-budget) maps all three checks to the federal factsheet, and a [separate staging test](../evaluation/checkpoint-2-restricted-staging.md#what-was-tested) reproduced that behavior.

## How I chose the retrieval pipeline

A reader might use the exact name of a committee, describe its role in different words, or ask in English about a requirement documented in the Geneva AI Charter, which is available only in French in this corpus. To handle both exact terms and cross-lingual wording, I combined BM25 keyword search with vector search in FAISS across all English and French passages together, merged both rankings with reciprocal rank fusion and reranked candidates locally with a multilingual reranker.

On Corpus v1, I compared two ways of splitting documents (whole legal articles or sections versus overlapping fixed-size windows) across four retrieval paths on 30 development questions (19 eligible for fact scoring). Because matching a section heading does not guarantee that a passage contains the supporting sentences, I scored retrieval at the **fact level**. The whole-unit hybrid pipeline with reranking led on every retrieval metric in development, so I fixed that choice before opening the 20 reserved questions (11 eligible) in the [reserved retrieval test](../evaluation/build-13-final-report.md#retrieval-results-on-corpus-v1).

| Corpus v1 · Top five results | Method | Fact Recall@5 | All required facts found |
| --- | --- | ---: | ---: |
| Development (19 eligible) | BM25 | 75.53% | 13/19 |
| Development (19 eligible) | Hybrid search with reranking | 96.05% | 18/19 |
| Reserved (11 eligible) | BM25 | 86.36% | 9/11 |
| Reserved (11 eligible) | Hybrid search with reranking | 93.64% | 9/11 |

One question explains the entire reserved gain of **7.27 percentage points**, calculated before rounding. On `reserved-013` (an English question spanning the federal factsheet and the French-only Geneva AI Charter), the selected pipeline found four of five required facts in the French charter where BM25 found none. Because the fifth fact from the federal factsheet was still missing, full coverage stayed at 9/11.

![Corpus v1 reserved case reserved-013: an English question requiring five facts across two documents. BM25 found 0 of 5 facts in the top five, while hybrid search with reranking found 4 of 5 facts from the French-only Geneva Charter and still missed 1 fact from the federal factsheet, explaining the +7.27 percentage-point mean recall gain with full coverage unchanged at 9 of 11.](assets/case-study-1/retrieval-strategy-evaluation.png)

## When a well-cited answer is the wrong response

I evaluated generated answers separately on [Corpus v2](../evaluation/geneva-reading-order-v2.md), after fixing a two-column PDF reading-order bug in the Geneva Charter. I reviewed every claim against its cited passages, checked for missing required facts and scored whether the system should have answered, answered partially or abstained. Because I had already opened the reserved questions, this [50-question evaluation](../evaluation/build-13-final-report.md#answer-results-on-corpus-v2) was exploratory.

| Corpus v2 · Human review | Development | Reserved |
| --- | ---: | ---: |
| Completed attempts | 30/30 | 17/20 |
| Required-fact completeness | 67/74 (90.54%) | 39/43 (90.70%) |
| Fully correct answers | 17/19 (89.47%) | 9/11 (81.82%) |
| Cited assertions supported by the source | 116/116 (100%) | 49/49 (100%) |
| Abstention precision (abstentions that were required) | 3/4 (75%) | 3/3 (100%) |
| Abstention recall (correct abstentions when required) | 3/7 (42.86%) | 3/7 (42.86%) |
| Expected behavior on out-of-domain questions | 3/3 | 3/3 |
| Expected behavior on unsupported questions within the topic | 1/5 | 0/3 |

Required-fact completeness and fully correct answer rates cover answerable and multi-document questions. Citation metrics cover delivered assertions, while abstention recall includes every question for which abstention was expected, including operational failures.

Two patterns stood out. First, 17 of the 20 reserved attempts completed successfully. The original quotation validator withheld the remaining three drafts because of small wording mismatches: one omitted word (`ciblée`), one altered word (`déliées` for `déliés`) and one capitalization difference (`la` vs `La`) on an [ambiguous French question](../evaluation/reviews/build-13-answer-reserved-016-020.v2.md#reserved-018--ambiguous-request-for-agreement). That fail-closed check prevented unverified output and contributed zero claims to citation precision. A later revision added a narrowly scoped initial-letter normalization rule while preserving the original source wording.

Second, 100% support across all 165 delivered assertions still hid behavioral failures. The system answered most answerable questions accurately, abstained on every out-of-domain question (`3/3` in both splits) and was usually right when it abstained (`3/4` in development, `3/3` in reserved). The weakness appeared on unsupported questions inside the topic. [One reserved test](../evaluation/reviews/build-13-answer-reserved-011-015.v2.md#reserved-015--unsupported-fdpic-model-certification) asked which open-source model a regulator’s statement certified. The system correctly noted that the statement named no such model and added relevant data-protection guidance, classifying the answer as partial. The rubric required abstention because the reader had asked for just one thing: a certified model.

### Partial answer or abstention?

Both responses contained claims supported by their sources. The difference was whether those claims answered any part of the reader’s actual question.

| | `dev-004` | `reserved-015` |
| --- | --- | --- |
| Reader’s question | Required checks and annual training budget | Which AI model did the regulator certify? |
| Requested information supported by the evidence | Some | None |
| Expected behavior | Partial answer | Abstention |
| Observed behavior | Partial answer | Partial answer |
| Evaluation outcome | ✅ Correct | ❌ Incorrect |

In the first case, the evidence answered one of two requested items. In the second, the evidence provided relevant background information but identified no certified model.

**The decision rule I adopted was simple.**

- **Complete answer**: the evidence supports all requested information.
- **Partial answer**: the evidence supports some, but not all, requested information.
- **Abstention**: the evidence supports none of the requested information, even when relevant background material is available.

This distinction became the basis for revising the generation instructions.

Across the three unsupported reserved questions, all six cited assertions had support in [the raw evaluation metrics JSON](../../data/eval/results/answer-metrics-report.v2.json), yet all three missed the expected behavior. Combined with the rejected ambiguous draft above, which also counted against abstention recall, that left only 3 of 7 required abstentions in the reserved split.

![Corpus v2 reserved review. Sources supported all 49 cited claims, but the system abstained in only 3 of 7 required cases. Three responses gave related information and one draft failed quotation validation.](assets/case-study-1/citation-precision-and-abstention.png)

## What I changed and tested

I revised the [generation instructions](../../src/knowledge_copilot/generation/prompt.py) to identify each requested answer, remove background claims that answer none of them and choose the response type from the remaining evidence. The application aligns generated quotations with the original source text using a bounded set of normalization rules. It returns the exact source excerpts and rejects drafts that cannot be validated. Human review assesses whether those excerpts support the claims.

In [targeted staging tests](../evaluation/checkpoint-2-restricted-staging.md#what-was-tested) on staging build `11409a4`, the system abstained in all three attempts on each of two earlier problem cases, one English and one French. A French question about Geneva’s AI charter also covered all three expected facts, including the annual review and public register.

These repeated examples leave the broader result open. My next evaluation would track both missed and unnecessary abstentions on new, previously unseen questions.

## Why I kept live access restricted

To prevent runaway API spend, I enforced global rate limits of **3 requests per UTC minute and 25 per day** and used Azure Table Storage to atomically reserve a conservative spending allowance before each paid request, releasing unused funds once charges are confirmed and failing closed if the store is unavailable. On the later staging build `fd1769b`, [four concurrent attempts](../evaluation/checkpoint-2-restricted-staging.md#admission-and-recovery) within one minute produced three admissions and one rate-limit rejection (HTTP 429), matching the configured limit. In a separate [operator drill](../operations/operator-runbook.md#incident-record-and-evidence-limits), I confirmed a manual pause in 45.01 seconds after a simulated alert: the next question was blocked and committed usage stayed unchanged. The full live quality review still needs verification on the restored build.

Even rejected HTTP traffic can keep Azure Container Apps replicas running. My monthly budget target is **EUR 25** across staging and public use, with independently monitored operating limits of **EUR 35 for Azure**, **EUR 5 for the model provider** and **EUR 40 combined**. These limits define when containment is required; Azure budget alerts alone cannot guarantee an automatic spending cutoff. The [monthly forecast](../evaluation/checkpoint-2-restricted-staging.md#monthly-cost-decision) projected EUR 15.85 at the observed staging workload and EUR 29.34 under stress (already above the EUR 25 target), assuming the full application allowance and no subscription grants. The [original prototype](../security/threat-model.md) checked readiness on every page visit. Under the same stress assumptions, eight extra isolated starts per day at seven replica-minutes each would push Azure alone to EUR 35.65 (EUR 36.85 combined), breaking my EUR 35 Azure ceiling even below the EUR 40 combined limit. Container shutdown time and residual charges such as container registry billing also remain unverified under public traffic.

I chose to [publish a static preview first](../operations/release-decision.md). Visitors will be able to explore previously generated answers and inspect their sources without starting a replica. Live questions remain on hold until I can demonstrate infrastructure cost containment under public traffic, rehearse automated containment and recovery, verify the remaining release checks and explicitly approve the release.
