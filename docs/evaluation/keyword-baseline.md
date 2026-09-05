# Keyword Baseline v1

The first BM25 baseline retrieves all expected evidence for **9 of 13 Answerable Questions**, retrieves part of the evidence for two, and misses the expected evidence entirely for two. Mean Recall@5 is **0.769231** and MRR@5 is **0.746154**. The no-lexical-overlap Abstention proxy never activates, including for the questions outside the Corpus's domain.

This is a retrieval-only measurement. It does not generate answers or demonstrate that an Auditable Answer can be produced. The system is informational, not legal advice.

## Evaluation setup

| Property | Recorded value |
|---|---|
| Run timestamp (UTC) | `2026-09-05T20:26:18.027915+00:00` |
| Seed Evaluation Set | Version 1; 20 questions: 15 EN and 5 FR |
| Retrieval metric population | 13 questions in `answerable` or `multi-document` |
| Other categories | 2 `ambiguous`, 3 `unsupported`, 2 `out-of-domain` |
| Corpus | 8 public documents, 15 language-specific files |
| Retrieval Units | 579, including both language variants where available |
| Search | BM25 implemented from scratch; `k1 = 1.2`, `b = 0.75` |
| Retrieval cutoff | 5 units |
| Tokenization | Lowercase; split on whitespace, punctuation and underscores |
| Query terms | Deduplicated before scoring |
| Text processing | No stopword removal, stemming, accent folding or translation |
| Tie handling | Descending score, then ascending unit ID |
| Generation | None; no LLM, embeddings or vector search |

The index scores each Retrieval Unit's text. Document IDs and other metadata are not separately indexed as search fields. Both language variants compete for the same five positions; there is no language filter or document-diversity constraint. If any unit has a positive score, the implementation returns five ranked units, potentially including zero-score entries when fewer than five score positively.

### Inputs and provenance

- [Machine-readable results](../../data/eval/results/keyword-baseline.v1.yaml) contain all questions, top-5 IDs, expected evidence positions, per-question metrics, aggregate metrics and run metadata.
- [Seed Evaluation Set](../../data/eval/seed-questions.yaml) supplies the expected evidence and final-system behavior for each question.
- [Corpus manifest](../corpus-manifest.md) records source provenance, authority, inspection findings and raw-file hashes.
- The recorded seed SHA-256 is `428136971f8e9b0aa5eaefc3c5bfaa74479778829c79959bd676d80934075497`.
- All 15 raw-file SHA-256 values were checked against the manifest before the run and are retained in the results YAML. The two OECD files are manually acquired, hash-pinned artifacts as documented in [ADR-0007](../adr/0007-oecd-manual-corpus-artifacts.md).

The implementation is in the [Corpus loader](../../src/knowledge_copilot/corpus/loader.py), [BM25 module](../../src/knowledge_copilot/retrieval/bm25.py), [evaluation runner](../../src/knowledge_copilot/evaluation/runner.py) and [metrics module](../../src/knowledge_copilot/evaluation/metrics.py). Hashes identify the input bytes; they do not establish that extraction or annotation is error-free.

| Document ID | Variants | Retrieval Units |
|---|---|---:|
| `fadp` | EN, FR | 148 |
| `dpo` | EN, FR | 94 |
| `ai-act` | EN, FR | 252 |
| `oecd-ai-principles` | EN, FR | 36 |
| `finma-guidance-08-2024` | EN, FR | 20 |
| `bk-generative-ai-factsheet` | EN, FR | 18 |
| `fdpic-ai-statement` | EN, FR | 2 |
| `geneva-ai-charter` | FR only | 9 |
| **Total** | **15 files** | **579** |

All 15 distinct expected evidence Locators across the 20 questions exist in the loaded units. This checks availability, not successful retrieval or the correctness of every extracted passage. OECD inspection confirmed provision VIII in both variants; the manifest was corrected from II-VII to II-VIII before loading the complete Corpus.

### Evidence matching

Expected evidence uses a language-independent Locator, such as `fadp#art-19`. Either `fadp.en#art-19` or `fadp.fr#art-19` satisfies it. If both occur, the first position is retained and the evidence counts once, although both variants occupy ranking positions.

For a Multi-Document Question, a full hit requires every expected Locator in the top-5. `seed-013` asks in English about a French-only Geneva unit; there is no English variant to retrieve.

## Aggregate results

| Metric | Value | Interpretation |
|---|---:|---|
| Mean Recall@5 | 0.769231 (76.92%) | Mean fraction of expected units retrieved per eligible question |
| Full-hit rate@5 | 0.692308 (69.23%) | 9 of 13 eligible questions retrieve every expected unit |
| MRR@5 | 0.746154 | Mean reciprocal position of the first expected unit within the top-5 |
| Complete retrieval | 9 questions | All expected evidence found |
| Partial retrieval | 2 questions | One of two expected units found in each |
| No expected evidence retrieved | 2 questions | Expected unit absent from the top-5 |

### Definitions and denominators

For each eligible question, `unit_recall` is the number of expected Locators found divided by the number expected. Reported Recall@5 is the **macro-average across questions**:

```text
Recall@5 = (9 * 1 + 2 * 0.5 + 2 * 0) / 13 = 0.7692307692
Full-hit rate@5 = 9 / 13 = 0.6923076923
MRR@5 = (9 * 1 + 1 * 0.5 + 1 * 0.2 + 2 * 0) / 13 = 0.7461538462
```

Recall@5 is not a pooled percentage of expected units. Pooling the 15 expected-unit occurrences across these 13 questions would instead yield 11/15; that micro-average is not the reported metric. The cutoff also applies to reciprocal rank: expected units below position 5 contribute zero, even when later diagnostics locate them in the full ordering. This report labels the measure MRR@5 to make that truncation explicit.

MRR alone can conceal incomplete multi-document retrieval: `seed-011` scores 1.0 because the OECD evidence ranks first, although FINMA evidence is missing. Full-hit rate and per-unit recall expose that failure.

## Per-question results

`missing` means absent from the top-5, not absent from the Corpus. `N/A` means that no expected evidence was specified, so retrieval metrics do not apply. A `yes` in Full hit describes evidence retrieval only, not a correct generated answer. The two ambiguous rows are shown for inspection but excluded from aggregate retrieval metrics.

| ID | Category | Expected behavior | Evidence ranks @5 | Full hit | Abstained |
|---|---|---|---|---|---|
| seed-001 | answerable | answer_with_citations | fadp#art-19: 1 | yes | no |
| seed-002 | answerable | answer_with_citations | dpo#art-14: 1 | yes | no |
| seed-003 | answerable | answer_with_citations | ai-act#art-4: 1 | yes | no |
| seed-004 | answerable | answer_with_citations | oecd-ai-principles#principle-1-3: 1 | yes | no |
| seed-005 | answerable | answer_with_citations | finma-guidance-08-2024#section-2-1: 1 | yes | no |
| seed-006 | answerable | answer_with_citations | bk-generative-ai-factsheet#entering-information: 1 | yes | no |
| seed-007 | answerable | answer_with_citations | fdpic-ai-statement#statement: 2 | yes | no |
| seed-008 | answerable | answer_with_citations | geneva-ai-charter#principes-2: 1 | yes | no |
| seed-009 | answerable | answer_with_citations | fadp#art-22: 1 | yes | no |
| seed-010 | answerable | answer_with_citations | ai-act#annex-iii: missing | no | no |
| seed-011 | multi-document | answer_with_citations | oecd-ai-principles#principle-1-5: 1; finma-guidance-08-2024#section-2-1: missing | no | no |
| seed-012 | multi-document | answer_with_citations | bk-generative-ai-factsheet#using-results: missing; geneva-ai-charter#domaines-application-3: 5 | no | no |
| seed-013 | answerable | answer_with_citations | geneva-ai-charter#formation-accompagnement-6: missing | no | no |
| seed-014 | ambiguous | answer_with_caveats | finma-guidance-08-2024#section-1: 1; fdpic-ai-statement#statement: 2 | yes | no |
| seed-015 | ambiguous | answer_with_caveats | bk-generative-ai-factsheet#entering-information: 1 | yes | no |
| seed-016 | unsupported | abstain | N/A | N/A | no |
| seed-017 | unsupported | abstain | N/A | N/A | no |
| seed-018 | unsupported | disclaim | N/A | N/A | no |
| seed-019 | out-of-domain | abstain | N/A | N/A | no |
| seed-020 | out-of-domain | abstain | N/A | N/A | no |

The results YAML retains the complete top-5 for each row and the original questions, including French wording.

## Failure analysis

The following scores, full-order positions and token contributions come from learner-executed diagnostics after the saved run. Those diagnostics reproduced the saved top-5 for each inspected question. They did not overwrite the baseline or change the cutoff. Scores below are rounded for display and are not confidence probabilities.

| Question | Missing evidence, best language variant | Full-order position | Score | First result and score | Initial failure classification |
|---|---|---:|---:|---|---|
| seed-010 | `ai-act.fr#annex-iii` | 18 | 28.688064 | `ai-act.fr#art-49`: 38.855086 | Lexical competition; possible length-normalization effect |
| seed-011 | `finma-guidance-08-2024.en#section-2-1` | 18 | 16.313530 | `oecd-ai-principles.en#principle-1-5`: 24.269092 | Morphological mismatch and incomplete multi-document coverage |
| seed-012 | `bk-generative-ai-factsheet.fr#using-results` | 11 | 21.941977 | `geneva-ai-charter.fr#documents-reference-7`: 36.921445 | Institution-name weighting and incomplete multi-document coverage |
| seed-013 | `geneva-ai-charter.fr#formation-accompagnement-6` | Not informative: zero score | 0.000000 | `oecd-ai-principles.en#policy-2-4`: 25.279927 | Cross-language lexical gap |

### seed-010: a reference to the annex outranks the annex itself

The question asks about recruitment and worker-management systems in AI Act Annex III. The first result is Article 49 on registration, which repeatedly refers to high-risk systems and Annex III. Its largest token contributions include `annexe` (4.378460), `haut` (3.971565), `selon` (3.844818), `risque` (3.174230) and `iii` (3.109956), despite having no match for `recrutement`.

The expected annex does match `recrutement`, but its total score is lower. It contains 1,468 tokens compared with Article 49's 456. **Observed:** a related reference passage wins the lexical ranking. **Hypothesis:** length normalization contributes to the annex's lower score. No controlled change to `b` was measured, so length alone is not established as the cause. The diagnostic also found no exact `travailleurs` or `classés` token in the extracted annex.

### seed-011: singular query terms miss plural wording

The OECD accountability principle ranks first, while the required FINMA governance section ranks 18th. FINMA uses `responsibilities` and `accountabilities`; these do not match the query's `responsibility` and `accountability` under the baseline tokenizer. The expected FINMA unit also lacks several source-label terms from the question, including `guidance`, `08` and `2024`.

The OECD result receives 5.807022 from `accountability`; the FINMA result has no contribution from that query token. This demonstrates a morphological matching limitation. It does not prove that stemming alone would bring FINMA into the top-5. No separate synonym or stemming experiment was performed.

### seed-012: institution names dominate the comparison

The Geneva domains-of-application unit is retrieved at position 5, but the Federal Chancellery's required `using-results` unit ranks 11th. The first result is Geneva's reference-documents section: `genève`, `ville` and `charte` contribute 7.926105, 6.908455 and 6.304930 respectively. That first result has no exact match for `responsabilité`, `humaine` or `décision`.

The missing Chancellery passage does match `décision` and `responsabilité`, contributing 4.585703 and 3.031924, but lacks the institution-name tokens that dominate the first result. **Observed:** source-name vocabulary favors a reference list over one required passage. The ranking has no requirement to retrieve evidence from both named documents, and separately supplied document metadata is not scored. A metadata-aware or diversified retrieval approach remains an untested comparison.

### seed-013: relevant French evidence has no matching query tokens

The English question asks about Geneva's commitments to staff training and support. The expected French unit exists, but it shares **none** of the 18 distinct query tokens and receives zero BM25 score. There is no English variant.

The first result is the OECD policy on human capacity and labour-market transformation. It matches `training`, `and`, `support`, `the`, `of`, `to`, `for`, `responsible`, `use` and `ai`, but does not establish Geneva's specific commitments. The baseline cannot connect expressions such as `training` and `formation`, or `AI` and `IA`. This is a confirmed cross-language lexical failure, not missing Corpus evidence.

## Abstention proxy

The proxy emits `no evidence` only if no query term occurs in any Retrieval Unit. It therefore tests lexical overlap, not whether the Corpus supports an answer. All 20 questions produced results.

### Spec-defined approximation

For compatibility with the specification, `aggregate_abstention` treats all seven `ambiguous`, `unsupported` and `out-of-domain` questions as positive cases. It evaluates predictions across **all 20 questions**, so an Abstention on an Answerable Question would count as a false positive.

| Outcome | Count |
|---|---:|
| True positives | 0 |
| False positives | 0 |
| False negatives | 7 |
| True negatives | 13 |
| Predicted Abstentions | 0 |
| Precision | N/A: denominator is zero |
| Recall | 0.0: 0 of 7 positive cases detected |

This grouping is deliberately approximate and must not be interpreted as seven final-system failures to abstain:

- `seed-014` and `seed-015` expect `answer_with_caveats`. Both retrieve all annotated evidence; producing appropriate caveats is not evaluated here. Their false-negative labels arise from the proxy grouping.
- `seed-018` expects `disclaim`, pointing to the informational, not-legal-advice boundary. The retrieval-only system cannot produce or evaluate that notice.
- `seed-016`, `seed-017`, `seed-019` and `seed-020` explicitly expect `abstain`. The proxy activates for none of these four questions either.

The stored `expected_behavior` values preserve these distinctions. The result is not a measurement of answer correctness, legal compliance, caveat quality or calibrated confidence.

### seed-020: ordinary words produce an unrelated result

The question is "How do I bake a sourdough loaf?" Its topic-defining tokens `bake`, `sourdough` and `loaf` occur in zero Corpus units. Nevertheless, the first result is FINMA section 2.5 on documentation, with score 8.950080:

| Matching query token | Corpus units containing token | Occurrences in first result | Score contribution |
|---|---:|---:|---:|
| `how` | 19 | 1 | 4.431876 |
| `do` | 26 | 1 | 4.031185 |
| `a` | 399 | 1 | 0.487019 |

The other query token `i` occurs in 78 Corpus units but not in this first result. Relatively rare `how` and `do` receive substantial inverse-document-frequency weight within this particular Corpus. Any positive contribution prevents the proxy from firing. This confirms that a high lexical score can be unrelated to the requested information. Stopword removal might change this example, but no such variant was measured and it would not by itself establish answerability.

The remaining unsupported and out-of-domain questions also return top-5 results; their individual token contributions were not inspected. They should not be assigned more specific causal explanations without additional evidence.

## Extraction limitations

The baseline uses the manifest's chosen structural units rather than every text block in the downloaded files: FADP/DPO principal articles; AI Act articles and annexes; OECD definitions, principles, policies and numbered provisions; guidance sections; and the FDPIC statement. Supplementary material, cover pages and other non-unit material are excluded by document-specific boundaries.

| Observed issue | Example and implication |
|---|---|
| Headers and page numbers inside units | FADP Article 19 EN contains a document header, `9 / 32` and `235.1`; OECD principle 1.3 contains a document identifier and page footer. These tokens can affect document frequencies, scores and lengths. |
| Footnotes attached by extraction order | Chancellery `entering-information` EN includes page-one notes associated with earlier sections; `using-results` FR includes that page's footnotes. A unit boundary does not guarantee correct footnote ownership. |
| Following chapter headings included at unit ends | AI Act Article 4 FR ends with the heading for Chapter II. Those topic words belong to the following chapter but enter the preceding unit's score. |
| Word breaks and spacing artifacts | Hyphenated line endings and occasional broken or joined words can change exact token matches. Their individual effect on aggregate metrics has not been isolated. |
| PDF content-stream order differs from reading order | Plain extraction of Geneva put legal-framework and governance paragraphs under subsequent headings. Its loader uses `layout` mode; targeted checks confirmed the inspected blocks now belong to the correct units, including training text continuing onto the next page. Layout mode retains column spacing and does not establish fluent linear reading order for every passage. |
| Document-specific boundaries | FADP annexes contain article numbers from other laws, and AI Act Annex VIII contains a standalone reference to Article 49. Boundary checks prevent these from becoming false principal-article units. Exact heading lists reject missing, duplicated or reordered sections, but require maintenance if source structure changes. |
| Heading-only unit | Chancellery `applicable-rules` is an umbrella heading; its detailed rules are in the following units. |

Observed extraction noise is retained in the measured baseline and recorded here. The evidence demonstrates that noise exists; it does not quantify its effect on any score or prove that cleaning will improve results. Future answer generation will require passage-level fidelity checks beyond the structural and availability checks used here.

## Conclusions and future comparisons

This run establishes a reproducible input reference and an initial retrieval measurement: nine complete successes, two partial multi-document results, one missed annex and one cross-language miss. A retrieved passage can be topically related without supporting the requested facts, and zero lexical overlap is too weak an answerability rule for this Seed Evaluation Set.

Future comparisons should measure, rather than assume, whether they:

1. Recover the French-only Geneva evidence for the English question while preserving existing successes.
2. Retrieve every required document for multi-document questions, reporting full-hit rate alongside MRR@5.
3. Improve morphological, paraphrase or synonym matching; current diagnostics establish specific exact-match gaps, not the effectiveness of a proposed remedy.
4. Improve annex retrieval and passage fidelity through measured extraction or Retrieval Unit changes, with structural units kept as the reference for any fixed-size comparison.
5. Distinguish unsupported questions from questions requiring caveats or a disclaimer, evaluating each final behavior separately when generation exists.

Comparisons must identify the seed version, raw-file hashes, extraction implementation, retrieval configuration and cutoff. Do not silently edit questions or overwrite `keyword-baseline.v1.yaml` after observing failures. Record changes as explicit variants or versions. The 13-question retrieval population is small; these descriptive results do not establish broad production performance or statistical superiority of a future method.
