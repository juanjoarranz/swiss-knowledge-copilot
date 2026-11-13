# Build 13 answer evaluation protocol v1

Status: learner approved on 2026-11-08, before the fifty-question answer run.

## Scope and frozen inputs

Evaluate the selected strategy A / reranked answer path on the fifty frozen Golden Set questions: twenty seed questions, ten additional development questions, and twenty reserved questions. Preserve their original order, IDs, language, category, expected behavior, required facts, and accepted Evidence Spans. Record the Golden Set audit fingerprint, the approved development selection fingerprint, the reserved retrieval plan fingerprint, and the answer runtime configuration with the run. Keep development and reserved results separate in every aggregate.

The reserved retrieval comparison is an already completed measurement. Its results do not authorize changing the selected answer path, prompts, model, context limits, or evaluation rules before the answer run. Any later change informed by reserved results must be labeled exploratory.

## Per-question capture

Store the question ID and split, exact question and language, category, expected behavior, required fact IDs, generated answer payload, response status, response and citation identifiers, cited Source Units and Evidence Spans, retrieval configuration and input fingerprint, requested and returned model IDs, effective generation settings and prompt version, provider usage, retry count, observed USD, and end-to-end elapsed milliseconds. Record operational failures explicitly, including the stage and error class; never silently omit a question or treat a failed request as Abstention.

## Human review record

The agent may prepare a source-and-answer side-by-side draft. The learner is the final reviewer. For each question, record:

1. One verdict for every required fact: `complete`, `partial`, `missing`, or `incorrect`, with a brief reason and supporting or contradicting source reference. A fact is `complete` only when the answer states all material conditions correctly. A partial fact does not count as complete.
2. An inventory of independently checkable factual claims in the answer. For each claim, record whether it carries a usable citation and whether the cited passage actually entails the claim. Mechanical citation validity alone does not establish entailment. Unsupported claims, invented conditions and citations to merely related passages fail support.
3. The observed response behavior: `complete_answer`, `partial_answer`, `caveated_answer`, `abstention`, or `operational_failure`; whether the behavior fits the frozen expectation; and whether any required legal-information disclaimer or caveat is present and accurate.
4. A concise error note and likely cause when any verdict fails. Mark the reviewer's identity or approval marker and review date. Preserve the original generated output; corrections belong in the review record, not in the answer artifact.

For every question in a human review packet, include a mapping table with one row per frozen required fact. Link each fact to the numbered displayed answer paragraph and zero-based `claims[n]` entry that addresses it, or state that no answer paragraph addresses it. Give the draft coverage (`complete`, `partial`, `missing`, or `incorrect`) and the material reason for any non-complete verdict. A generated paragraph may address several facts, and a fact may span several paragraphs. For an operational failure, identify any relevant raw, rejected claims only for diagnosis; mark all facts as missing from the validated answer and never present the rejected output as delivered evidence. Include the same mapping in every subsequent review packet.

## Metric definitions

Report integer numerators and denominators beside every rate, separately for development and reserved, and show EN/FR and category sample sizes. Exclude a group with zero eligible denominator from its rate; display `null` with denominator zero rather than zero percent. Report operational failures and missing reviews as counts and do not silently remove them from the fifty-question coverage table.

| Metric | Numerator | Denominator |
| --- | --- | --- |
| Required-fact completeness | Required facts judged `complete` | All required facts on answerable and multi-document questions |
| Fully correct answer rate | Eligible questions whose every required fact is `complete`, with no material incorrect claim | All answerable and multi-document questions |
| Citation precision / groundedness | Factual claims entailed by their cited passage | Factual claims carrying a citation |
| Citation completeness | Factual claims carrying a usable citation | All factual claims in generated answers |
| Behavior agreement | Questions whose observed behavior fits the frozen expected behavior, including necessary caveats and disclaimers | All reviewed questions |
| Abstention precision | Correctly abstained questions whose frozen behavior requires Abstention | All questions on which the system abstained |
| Abstention recall | Correctly abstained questions whose frozen behavior requires Abstention | All questions whose frozen behavior requires Abstention |

For an `answer_with_citations` question, an incomplete multi-part answer fails the fully correct answer rate even when some facts are correct. A `partial_answer` expectation requires stating supported content with its limits and avoiding an invented completion; an explicit Abstention may be appropriate only if the evidence is insufficient for a defensible partial answer. For `abstain`, an unsupported substantive answer is incorrect. Record these judgments before computing aggregates.

Report p50 and p95 end-to-end elapsed milliseconds for completed answer attempts, with sample count and a separate operational-failure latency table. Report total observed USD and mean observed USD per attempted question; include all billed retries and embedding or generation calls attributable to the run. Distinguish observed ledger-based cost from estimates and reconcile the ledger with provider billing before publication.

## Review and publication gate

Before the paid run, verify the frozen Golden Set and selected configuration, confirm the effective model and prompt/settings, check that the usage ledger can record each call, and run a small recorded development probe covering EN/FR and supported/unsupported behavior. Review that probe and the projected remaining budget before the fifty-question run. Do not rerun reserved answers to tune failures. Publish the fifty-question coverage, human review decisions, retrieval and answer metrics separately, failure examples, limitations, and a remediation backlog.
