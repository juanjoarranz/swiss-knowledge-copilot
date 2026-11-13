# Build 13 section 9 — Measure answer outcomes

Status: planned learning sequence. This plan uses the original exploratory Corpus v2 answer run and the completed section 8 human review. It does not replace the independent v1 evaluation or rewrite any recorded attempt.

![Section 9 exercise flow](build-13-section-9-flow.v1.png)

## Starting evidence

- Fifty original answer attempts: thirty development and twenty reserved.
- Forty-seven delivered answers and three original operational failures: `reserved-014`, `reserved-017`, and `reserved-018`.
- The section 8 review documents contain the learner's fact, claim, and behavior judgments. A rejected raw draft can inform diagnosis but cannot count as a delivered answer.
- The approved [answer evaluation protocol](answer-evaluation-protocol.v1.md) defines the published numerators, denominators, exclusions, latency, and cost treatment.

## Exact exercise sequence

| Exercise | Question answered | Input | Output |
| --- | --- | --- | --- |
| 9.1 — Review ledger | Which human judgments can be counted? | Frozen questions, original run records, approved review documents | Versioned, validated structured ledger for all 50 question IDs |
| 9.2 — Fact coverage | How many required facts and fully correct answers were delivered? | Review ledger and frozen required facts | Fact-completeness and fully-correct counts with eligible denominators |
| 9.3 — Citation quality | How many delivered factual claims have usable and entailing citations? | Reviewed claim inventory and original delivered answers | Citation precision and completeness with claim-level counts |
| 9.4 — Response behavior | When did the observed behavior fit the frozen expectation? | Reviewed behavior verdicts and original statuses | Behavior agreement, Abstention precision and recall; failures separate |
| 9.5 — Speed and cost | What latency and observed API cost did the attempts incur? | Original elapsed times and usage ledger | p50/p95 for completed attempts, failure latency, total and per-attempt USD |
| 9.6 — Splits and audit | Can readers reproduce every aggregate and compare like with like? | Outputs of 9.2–9.5 | Versioned metric artifact with development/reserved separation, EN/FR and category sample sizes, and explicit `n / N` |

Section 10 uses the section 9 artifact to explain findings, failure examples, limitations, and the remediation backlog. The v2 run remains exploratory because reserved results had already been opened during earlier work.

## Example guardrail

`reserved-018` is an original operational failure, even though a later diagnostic aligns its case-only quotation. Its raw `partial` draft does not become a delivered answer or an Abstention. Section 9 must count the original attempt and preserve that distinction in every denominator.
