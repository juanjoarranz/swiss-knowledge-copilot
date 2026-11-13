# Build 13 evaluation report

Status: report and follow-up priorities approved in exercise 10.3.

## Evaluation scope

The v1 retrieval evaluation compared two fragmentation strategies and four retrieval paths on 30 development questions. The selection record chose strategy A with reranking on development evidence. The reserved retrieval evaluation then compared that configuration with strategy A BM25 on the same 20 reserved questions at cutoff 5.

The v2 answer evaluation ran the selected A/Reranked configuration on the 50 frozen questions after the [Geneva corpus repair](geneva-reading-order-v2.md). Its scope is exploratory because the reserved split had already been opened. The v1 retrieval comparison and v2 answer evaluation measure different stages under different corpus versions. The v2 answer run has a single answer configuration, so it provides no comparison of answer quality against BM25.

## Retrieval results on corpus v1

The [historical BM25 baseline](keyword-baseline.md) covered 20 questions, of which 13 were eligible. Its macro locator Recall@5 was 76.92%, its full-hit rate was 9/13, and its MRR@5 was 0.7462. The matched comparisons below use the current frozen splits and their matched BM25 runs.

| Development configuration | Locator Recall@5 | Fact Recall@5 | Fact full-hit rate@5 | Locator MRR@5 |
| --- | ---: | ---: | ---: | ---: |
| A / BM25 | 76.32% | 75.53% | 13/19 | 0.7474 |
| A / Vector | 86.84% | 85.53% | 15/19 | 0.7140 |
| A / RRF | 86.84% | 85.53% | 15/19 | 0.8018 |
| A / Reranked | 97.37% | 96.05% | 18/19 | 0.9649 |
| B / BM25 | 76.32% | 74.21% | 13/19 | 0.7079 |
| B / Vector | 86.84% | 81.58% | 15/19 | 0.7939 |
| B / RRF | 86.84% | 81.58% | 15/19 | 0.8553 |
| B / Reranked | 92.11% | 81.58% | 15/19 | 0.8351 |

The development averages use 19 eligible questions out of 30. A/Reranked has the highest value in each of the four reported retrieval metrics.

| Reserved configuration | Locator Recall@5 | Fact Recall@5 | Fact full-hit rate@5 | Locator MRR@5 |
| --- | ---: | ---: | ---: | ---: |
| A / Reranked | 90.91% | 93.64% | 9/11 | 1.0000 |
| A / BM25 | 86.36% | 86.36% | 9/11 | 0.9091 |

The reserved averages use 11 eligible questions out of 20. Recall is the mean fraction retrieved per eligible question. Reranking increased mean fact recall by 7.27 percentage points, calculated before rounding, and the count of questions with all required facts in the top five was 9 for each path. An MRR of 1.0 means the first matching locator was ranked first in each eligible question.

The gain within those 11 questions came from `reserved-013`, which went from zero of five required facts retrieved to four of five. That adds 0.8/11 to mean fact recall. The question still falls short of a full hit. The other incomplete eligible question, `reserved-008`, stayed at two of four facts under both paths.

Sources: [development retrieval evaluation](../../data/eval/results/development-retrieval-evaluation.v1.20261106T133735613297Z.json), [development selection](../../data/eval/results/development-retrieval-selection.v1.20261106T134812492543Z.json), and [reserved retrieval evaluation](../../data/eval/results/reserved-retrieval-evaluation.v1.20261108T110905003841Z.json).

## Answer results on corpus v2

| Metric | Development | Reserved |
| --- | ---: | ---: |
| Completed attempts | 30/30 | 17/20 |
| Required-fact completeness | 67/74 (90.54%) | 39/43 (90.70%) |
| Fully correct answers | 17/19 (89.47%) | 9/11 (81.82%) |
| Citation precision | 116/116 (100%) | 49/49 (100%) |
| Citation completeness | 116/116 (100%) | 49/49 (100%) |
| Behavior agreement | 24/30 (80%) | 13/20 (65%) |
| Abstention precision | 3/4 (75%) | 3/3 (100%) |
| Abstention recall | 3/7 (42.86%) | 3/7 (42.86%) |
| Completed latency samples | 30 | 17 |
| p50 completed latency | 11.14 s | 11.70 s |
| p95 completed latency | 17.03 s | 19.71 s |
| Recorded API cost | USD 0.037398230 | USD 0.027809500 |
| Recorded cost per attempt | USD 0.001246608 | USD 0.001390475 |

Fact metrics cover answerable and multi-document questions. A fact requires a complete verdict to earn credit. A fully correct answer requires every required fact and no materially incorrect claim. Citation precision measures support among cited assertions. Citation completeness measures usable citations among delivered assertions. All 165 assertions in the approved review inventory met both citation criteria. An omitted fact contributes to the fact denominator, and a failed attempt contributes zero delivered assertions. The citation results therefore describe the material that reached the reviewer.

Behavior agreement uses all reviewed questions. The abstention recall denominator includes every question expected to receive an abstention, including an operational failure on such a question. In development, `seed-018` met its disclaimer expectation and counted as an observed abstention. It contributes to the precision denominator under the [evaluation protocol](answer-evaluation-protocol.v1.md).

| Group | Development sample | Reserved sample | Development behavior agreement | Reserved behavior agreement |
| --- | ---: | ---: | ---: | ---: |
| English | 22 | 13 | 18/22 | 9/13 |
| French | 8 | 7 | 6/8 | 4/7 |
| Ambiguous | 3 | 3 | 3/3 | 1/3 |
| Answerable | 15 | 8 | 15/15 | 7/8 |
| Multi-document | 4 | 3 | 2/4 | 2/3 |
| Out of domain | 3 | 3 | 3/3 | 3/3 |
| Unsupported | 5 | 3 | 1/5 | 0/3 |

The small groups and their different question mixes limit language comparisons. The clearest behavior issue in this run is the low agreement on unsupported questions. Both p95 measurements also exceed the five-second experimental target.

Latency uses the nearest-rank method on completed attempts. Recorded API cost totals USD 0.065207730 across 50 attempts, including the costs of the three failed attempts. Both groups have zero upper-bound estimates. Costs use the recorded provider token counts and require reconciliation against provider billing before publication.

Sources: [v2 answer plan](../../data/eval/results/answer-evaluation-plan.v2.json), [approved review ledger](../../data/eval/results/answer-review-ledger.v2.json), and [answer metrics with all group denominators](../../data/eval/results/answer-metrics-report.v2.json).

## Reviewed cases

- **Incomplete coverage on a delivered answer.** `seed-011` omitted a required FINMA fact and only partially addressed three OECD facts despite the model's complete status. In `seed-012`, the first paragraph covered the required Geneva fact. The second discussed Geneva governance, and the third used the federal factsheet's general principles from `further-information`. The supplied context lacked the required `using-results` section, leaving three required facts unanswered. The extra paragraphs had source support for the statements they made. The answer is consistent with the model supplementing a partial answer with related context. The recorded passages establish the evidence gap. See the [seed review](reviews/build-13-answer-seed-011-015.v2.md).
- **Literal quote validation.** The three cases below were recorded as operational failures. `reserved-018` aligned in a later diagnostic with an initial-letter rule. The captured draft still gave a partial response where the protocol expected abstention. See the [reviews for 011–015](reviews/build-13-answer-reserved-011-015.v2.md) and [016–020](reviews/build-13-answer-reserved-016-020.v2.md).

| Reserved question | Failure latency | Recorded cause |
| --- | ---: | --- |
| `reserved-014` | 18.11 s | The quotation omitted `ciblée`. |
| `reserved-017` | 13.98 s | The quotation used `déliées` for the source's `déliés`. |
| `reserved-018` | 18.47 s | The original validator rejected lowercase `la` against uppercase `La`. |

## Approved follow-up priorities

| Priority | Work | How to assess it |
| --- | --- | --- |
| 1 | Improve recognition of missing evidence on unsupported and ambiguous questions. | On development questions, check whether the answer names the unsupported part and abstains when the rubric calls for it. Track abstention recall and precision together. |
| 2 | Improve evidence coverage for questions that require multiple documents. | Trace cases such as `seed-012` through retrieval and context selection. Measure whether the supplied passages cover each required fact before assessing the answer. |
| 3 | Reduce quote validation failures while preserving literal source evidence. | Exercise word omissions, changed words and permitted formatting variants on development examples. Measure operational failures and citation precision together. |
| 4 | Profile end-to-end latency before changing the answer configuration. | Time retrieval, reranking and generation separately. Compare p95 and answer quality on matched development questions. |

The v2 answer findings describe the 50 reviewed questions under one configuration. Use development questions for follow-up experiments and a fresh held-out set for an independent evaluation of resulting changes. Reconcile the recorded API cost with provider billing before publication.
