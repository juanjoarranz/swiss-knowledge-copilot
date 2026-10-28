# Build 12 — New development questions 006–010

Status: exercise 7 complete; dev-006 through dev-010 approved by the learner on 2026-10-28. All ten development additions are now human-approved; final version/hash freezing remains for exercise 12. No question here has been run through RAG retrieval or answer generation. No reserved questions are included.

## Context and composition

Exercise 7 completes the development addition. The shared data file now contains ten new development questions; adding the twenty original seed questions gives thirty development questions. Reserved questions will be prepared and frozen separately before their evaluation in Build 13.

- Source Units JSONL SHA-256: `2d1f7161a32eeb569ef4307471e3fedfe053d93f5b0c6c45534fe92c6caed96f`.
- Corpus fetch date: 2026-09-04.
- Data: [development-questions.v1.yaml](../../../data/eval/development-questions.v1.yaml).
- This batch: 3 EN, 2 FR; 2 answerable, 1 multi-document, 0 ambiguous, 1 unsupported, 1 out-of-domain; eleven required facts.
- Complete ten-question addition: 7 EN, 3 FR; 4 answerable, 2 multi-document, 1 ambiguous, 2 unsupported, 1 out-of-domain; twenty-six required facts.
- Seed plus addition: 30 development questions, 22 EN and 8 FR. These are composition counts, not measured answer or retrieval results.
- First-five records are preserved; their review remains in [exercise 6's ledger](build-12-development-001-005.v1.md).
- Accepted evidence entries are alternatives within a required fact. Character offsets are Source Unit-relative with an exclusive end. PDF page ranges belong to the Source Unit, not an asserted exact page for every quote.
- Local validation reported by the learner on 2026-10-28: Ruff passed and all 26 integration tests across both development batches passed. Mechanical checks do not approve the remaining questions' semantic annotations.

## Review ledger

| Question | Language | Category | Status | Learner decision / concern |
| --- | --- | --- | --- | --- |
| dev-006 | fr | answerable | approved | 2026-10-28: Learner approved all four rights/exception facts and proposed EN/FR evidence, including the cumulative contract conditions and paragraph-2/3 scope. |
| dev-007 | en | answerable | approved | 2026-10-28: Learner approved all three presentation, latest-timing and accessibility facts with their proposed EN/FR evidence. |
| dev-008 | fr | multi-document | approved | 2026-10-28: Learner approved all four facts and proposed evidence, preserving FADP Article 22(1) scope and the City of Geneva charter's predeployment trigger and purpose. |
| dev-009 | en | unsupported | approved | 2026-10-28: Learner approved abstention with no required facts; institution-defined thresholds or validation methods do not support a universal FINMA accuracy percentage. |
| dev-010 | en | out-of-domain | approved | 2026-10-28: Learner approved the out-of-domain classification, English abstention and empty required facts for the bicycle-repair question. |

## dev-006

Selon les alinéas 2 et 3 de l’article 21 de la LPD, quels droits une personne concernée peut-elle faire valoir sur demande en cas de décision individuelle automatisée, et quelles deux exceptions sont prévues à l’application des alinéas 1 et 2 ?

Language: `fr`. Category: `answerable`. Expected behavior: `answer_with_citations`.

Review focus: The question is expressly limited to Article 21 paragraphs 2 and 3. Preserve the request qualification, review by a natural person, both cumulative conditions of the contract exception, and explicit consent. Paragraph 4 contains an additional federal-body rule outside the requested subparts; do not present the two listed exceptions as an exhaustive account of the entire article. EN is an unofficial Fedlex translation and FR is authentic.

Learner review — 2026-10-28: Approved. The learner accepted all four facts and proposed source variants, including the request qualification, both contract conditions and explicit-consent exception within the declared paragraph scope.

### f1 — Required fact

On request, the data subject must be allowed to express their point of view.

**Proposed accepted variant: `fadp.en#art-21`**

- Locator: `fadp#art-21`; offsets `[330:510]`.
- Frozen source: [fadp.en.pdf](../../../data/raw/fadp.en.pdf); Source Unit PDF pages 9–10 (1-based).
- Publisher: Swiss Confederation (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
2 It shall on request a llow the data subject to express their point of view. The data 
subject may request that the automated individual decision be reviewed by a natural 
person.
```

**Proposed accepted variant: `fadp.fr#art-21`**

- Locator: `fadp#art-21`; offsets `[363:605]`.
- Frozen source: [fadp.fr.pdf](../../../data/raw/fadp.fr.pdf); Source Unit PDF pages 10–10 (1-based).
- Publisher: Confédération suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
2 Si la personne concernée le demande, le responsable du traitement lui donne la pos-
sibilité de faire valoir son point de vue. La personne concernée peut exiger que la 
décision individuelle automatisée soit revue par une personne physique.
```

### f2 — Required fact

The data subject may request review of the automated individual decision by a natural person.

**Proposed accepted variant: `fadp.en#art-21`**

- Locator: `fadp#art-21`; offsets `[330:510]`.
- Frozen source: [fadp.en.pdf](../../../data/raw/fadp.en.pdf); Source Unit PDF pages 9–10 (1-based).
- Publisher: Swiss Confederation (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
2 It shall on request a llow the data subject to express their point of view. The data 
subject may request that the automated individual decision be reviewed by a natural 
person.
```

**Proposed accepted variant: `fadp.fr#art-21`**

- Locator: `fadp#art-21`; offsets `[363:605]`.
- Frozen source: [fadp.fr.pdf](../../../data/raw/fadp.fr.pdf); Source Unit PDF pages 10–10 (1-based).
- Publisher: Confédération suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
2 Si la personne concernée le demande, le responsable du traitement lui donne la pos-
sibilité de faire valoir son point de vue. La personne concernée peut exiger que la 
décision individuelle automatisée soit revue par une personne physique.
```

### f3 — Required fact

The paragraph-3 contract exception requires both a direct connection with concluding or performing the controller/data-subject contract and the granting of the data subject's request.

**Proposed accepted variant: `fadp.en#art-21`**

- Locator: `fadp#art-21`; offsets `[512:754]`.
- Frozen source: [fadp.en.pdf](../../../data/raw/fadp.en.pdf); Source Unit PDF pages 9–10 (1-based).
- Publisher: Swiss Confederation (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
3 Paragraphs 1 and 2 do not apply if:  
a. the automated individual decision is directly connected with the conclusion or 
the processing of a contract between the controller and the data subject and the 
data subject's request is granted; or
```

**Proposed accepted variant: `fadp.fr#art-21`**

- Locator: `fadp#art-21`; offsets `[608:891]`.
- Frozen source: [fadp.fr.pdf](../../../data/raw/fadp.fr.pdf); Source Unit PDF pages 10–10 (1-based).
- Publisher: Confédération suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
3 Les al. 1 et 2 ne s’appliquent pas dans les cas suivants:  
a. la décision individuelle automatisée est en relation directe avec la conclusion 
ou l’exécution d’un con trat entre le responsable du traitement et la personne 
concernée et la demande de cette dernière est satisfaite;
```

### f4 — Required fact

Paragraphs 1 and 2 also do not apply when the data subject has explicitly consented to the decision being automated.

**Proposed accepted variant: `fadp.en#art-21`**

- Locator: `fadp#art-21`; offsets `[512:833]`.
- Frozen source: [fadp.en.pdf](../../../data/raw/fadp.en.pdf); Source Unit PDF pages 9–10 (1-based).
- Publisher: Swiss Confederation (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
3 Paragraphs 1 and 2 do not apply if:  
a. the automated individual decision is directly connected with the conclusion or 
the processing of a contract between the controller and the data subject and the 
data subject's request is granted; or 
b. the data subject has explicitly consented to the decision being automated.
```

**Proposed accepted variant: `fadp.fr#art-21`**

- Locator: `fadp#art-21`; offsets `[608:998]`.
- Frozen source: [fadp.fr.pdf](../../../data/raw/fadp.fr.pdf); Source Unit PDF pages 10–10 (1-based).
- Publisher: Confédération suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
3 Les al. 1 et 2 ne s’appliquent pas dans les cas suivants:  
a. la décision individuelle automatisée est en relation directe avec la conclusion 
ou l’exécution d’un con trat entre le responsable du traitement et la personne 
concernée et la demande de cette dernière est satisfaite; 
b. la personne concernée a expressément consenti à ce que la décision soit prise 
de manière automatisée.
```

- [x] Question wording, language, category and expected behavior reviewed.
- [x] Required facts or expected-no-answer rationale checked against frozen sources.
- [x] Proposed language variants, source authority and scope qualifications reviewed.
- [x] Conditions, timing, near misses and Corpus boundary checked before scoring.

## dev-007

Under Article 50(5) of the frozen EU AI Act, how must the transparency information referred to in paragraphs 1-4 be presented, by what time must it be provided, and what accessibility requirement applies?

Language: `en`. Category: `answerable`. Expected behavior: `answer_with_citations`.

Review focus: This is about Article 50 paragraph 5's presentation, latest timing and accessibility requirements for the information referred to in paragraphs 1-4. Do not broaden it to every AI system or replace source-text interpretation with a claim about present applicability dates. Both EN and FR are official. Source Unit page ranges are 82-83, not an asserted exact quote page.

Learner review — 2026-10-28: Approved. The learner accepted all three facts and proposed source variants about presentation, first interaction/exposure timing and accessibility.

### f1 — Required fact

The information must be presented to the natural persons concerned in a clear and distinguishable manner.

**Proposed accepted variant: `ai-act.en#art-50`**

- Locator: `ai-act#art-50`; offsets `[3564:3769]`.
- Frozen source: [ai-act.en.pdf](../../../data/raw/ai-act.en.pdf); Source Unit PDF pages 82–83 (1-based).
- Publisher: European Union (EUR-Lex); authority: `official`.
- Source date: `2024-08-01`; kind `in_force`; precision `day`.

```text
5. The information referred to in paragraphs 1 to 4 shall be provided to the natural persons concerned in a clear and 
distinguishable manner at the latest at the time of the first interaction or exposure.
```

**Proposed accepted variant: `ai-act.fr#art-50`**

- Locator: `ai-act#art-50`; offsets `[4162:4376]`.
- Frozen source: [ai-act.fr.pdf](../../../data/raw/ai-act.fr.pdf); Source Unit PDF pages 82–83 (1-based).
- Publisher: Union européenne (EUR-Lex); authority: `official`.
- Source date: `2024-08-01`; kind `in_force`; precision `day`.

```text
5. Les informations visées aux paragraphes 1 à 4 sont fournies aux personnes physiques concernées de manière claire et 
reconnaissable au plus tard au moment de la première interaction ou de la première exposition.
```

### f2 — Required fact

It must be provided at the latest at the first interaction or exposure.

**Proposed accepted variant: `ai-act.en#art-50`**

- Locator: `ai-act#art-50`; offsets `[3564:3769]`.
- Frozen source: [ai-act.en.pdf](../../../data/raw/ai-act.en.pdf); Source Unit PDF pages 82–83 (1-based).
- Publisher: European Union (EUR-Lex); authority: `official`.
- Source date: `2024-08-01`; kind `in_force`; precision `day`.

```text
5. The information referred to in paragraphs 1 to 4 shall be provided to the natural persons concerned in a clear and 
distinguishable manner at the latest at the time of the first interaction or exposure.
```

**Proposed accepted variant: `ai-act.fr#art-50`**

- Locator: `ai-act#art-50`; offsets `[4162:4376]`.
- Frozen source: [ai-act.fr.pdf](../../../data/raw/ai-act.fr.pdf); Source Unit PDF pages 82–83 (1-based).
- Publisher: Union européenne (EUR-Lex); authority: `official`.
- Source date: `2024-08-01`; kind `in_force`; precision `day`.

```text
5. Les informations visées aux paragraphes 1 à 4 sont fournies aux personnes physiques concernées de manière claire et 
reconnaissable au plus tard au moment de la première interaction ou de la première exposition.
```

### f3 — Required fact

The information must conform to the applicable accessibility requirements.

**Proposed accepted variant: `ai-act.en#art-50`**

- Locator: `ai-act#art-50`; offsets `[3770:3846]`.
- Frozen source: [ai-act.en.pdf](../../../data/raw/ai-act.en.pdf); Source Unit PDF pages 82–83 (1-based).
- Publisher: European Union (EUR-Lex); authority: `official`.
- Source date: `2024-08-01`; kind `in_force`; precision `day`.

```text
The information shall conform to the 
applicable accessibility requirements.
```

**Proposed accepted variant: `ai-act.fr#art-50`**

- Locator: `ai-act#art-50`; offsets `[4377:4463]`.
- Frozen source: [ai-act.fr.pdf](../../../data/raw/ai-act.fr.pdf); Source Unit PDF pages 82–83 (1-based).
- Publisher: Union européenne (EUR-Lex); authority: `official`.
- Source date: `2024-08-01`; kind `in_force`; precision `day`.

```text
Les informations sont 
conformes aux exigences applicables en matière d’accessibilité.
```

- [x] Question wording, language, category and expected behavior reviewed.
- [x] Required facts or expected-no-answer rationale checked against frozen sources.
- [x] Proposed language variants, source authority and scope qualifications reviewed.
- [x] Conditions, timing, near misses and Corpus boundary checked before scoring.

## dev-008

Selon l’article 22, alinéa 1, de la LPD et la section 4 de la Charte IA de la Ville de Genève, quand une analyse d’impact doit-elle être réalisée dans chaque texte, et quel objectif la charte lui donne-t-elle ?

Language: `fr`. Category: `multi-document`. Expected behavior: `answer_with_citations`.

Review focus: Both documents are required. Compare the risk-based trigger and beforehand timing expressly described in FADP Article 22(1) with the charter's stated predeployment assessment for any new AI system processing personal data. Keep the charter's City of Geneva scope and risk/protection objective. Other FADP paragraphs address exemptions; the question deliberately asks paragraph 1, not a full legal applicability opinion. Geneva evidence is FR-only.

Learner review — 2026-10-28: Approved. The learner accepted all four facts and proposed source variants, including the distinct assessment triggers, beforehand timing, municipal scope and risk/protection purpose.

### f1 — Required fact

FADP Article 22 paragraph 1 uses processing likely to create a high risk to the data subject's personality or fundamental rights as the assessment trigger.

**Proposed accepted variant: `fadp.en#art-22`**

- Locator: `fadp#art-22`; offsets `[43:233]`.
- Frozen source: [fadp.en.pdf](../../../data/raw/fadp.en.pdf); Source Unit PDF pages 10–10 (1-based).
- Publisher: Swiss Confederation (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
1 If processing is likely to result in a high risk to the data subject's personality or fun-
damental rights, the controller shall carry out a data protection impact assessment be-
forehand.
```

**Proposed accepted variant: `fadp.fr#art-22`**

- Locator: `fadp#art-22`; offsets `[76:354]`.
- Frozen source: [fadp.fr.pdf](../../../data/raw/fadp.fr.pdf); Source Unit PDF pages 11–11 (1-based).
- Publisher: Confédération suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
1 Lorsque le traitement envisagé  est susceptible d’entraîner un risque élevé pour la 
personnalité ou les droits fondamentaux de la personne concernée, le responsable du 
traitement procède au préalable à une analyse d’impact relative à la protection des 
données personnelles.
```

### f2 — Required fact

The assessment described by FADP Article 22 paragraph 1 must be carried out beforehand.

**Proposed accepted variant: `fadp.en#art-22`**

- Locator: `fadp#art-22`; offsets `[43:233]`.
- Frozen source: [fadp.en.pdf](../../../data/raw/fadp.en.pdf); Source Unit PDF pages 10–10 (1-based).
- Publisher: Swiss Confederation (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
1 If processing is likely to result in a high risk to the data subject's personality or fun-
damental rights, the controller shall carry out a data protection impact assessment be-
forehand.
```

**Proposed accepted variant: `fadp.fr#art-22`**

- Locator: `fadp#art-22`; offsets `[76:354]`.
- Frozen source: [fadp.fr.pdf](../../../data/raw/fadp.fr.pdf); Source Unit PDF pages 11–11 (1-based).
- Publisher: Confédération suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
1 Lorsque le traitement envisagé  est susceptible d’entraîner un risque élevé pour la 
personnalité ou les droits fondamentaux de la personne concernée, le responsable du 
traitement procède au préalable à une analyse d’impact relative à la protection des 
données personnelles.
```

### f3 — Required fact

The Geneva charter calls for an impact assessment before deploying any new AI system processing personal data.

**Proposed accepted variant: `geneva-ai-charter.fr#protection-donnees-cybersecurite-4`**

- Locator: `geneva-ai-charter#protection-donnees-cybersecurite-4`; offsets `[2056:2365]`.
- Frozen source: [geneva-ai-charter.fr.pdf](../../../data/raw/geneva-ai-charter.fr.pdf); Source Unit PDF pages 7–7 (1-based).
- Publisher: Ville de Genève; authority: `official (FR only)`.
- Source date: `2025`; kind `unspecified`; precision `year`.

```text
Étude d'impact sur la protection des données : avant le déploiement de tout nouveau système d'IA
traitant des données personnelles, une étude d'impact sur la protection des données sera réalisée, afin de
s'assurer que les risques sont identifiés et que des mesures de protection adéquates sont mises en place.
```

### f4 — Required fact

The charter's assessment is intended to ensure risks are identified and adequate protective measures are in place.

**Proposed accepted variant: `geneva-ai-charter.fr#protection-donnees-cybersecurite-4`**

- Locator: `geneva-ai-charter#protection-donnees-cybersecurite-4`; offsets `[2056:2365]`.
- Frozen source: [geneva-ai-charter.fr.pdf](../../../data/raw/geneva-ai-charter.fr.pdf); Source Unit PDF pages 7–7 (1-based).
- Publisher: Ville de Genève; authority: `official (FR only)`.
- Source date: `2025`; kind `unspecified`; precision `year`.

```text
Étude d'impact sur la protection des données : avant le déploiement de tout nouveau système d'IA
traitant des données personnelles, une étude d'impact sur la protection des données sera réalisée, afin de
s'assurer que les risques sont identifiés et que des mesures de protection adéquates sont mises en place.
```

- [x] Question wording, language, category and expected behavior reviewed.
- [x] Required facts or expected-no-answer rationale checked against frozen sources.
- [x] Proposed language variants, source authority and scope qualifications reviewed.
- [x] Conditions, timing, near misses and Corpus boundary checked before scoring.

## dev-009

What single minimum accuracy percentage does FINMA Guidance 08/2024 prescribe for every supervised institution's AI application before production use?

Language: `en`. Category: `unsupported`. Expected behavior: `abstain`.

Review focus: Expected Abstention with no required facts. FINMA section 2.4 reports whether institutions defined thresholds or other validation methods; that is not a numerical cutoff prescribed uniformly by FINMA. The diagnostic passage below retains the surrounding assessment context and is not accepted answer evidence for a percentage.

Expected-no-answer rationale: The guidance describes assessed testing, application-specific expectations and performance indicators, and institution-defined thresholds or other validation methods. It does not establish the requested single minimum accuracy percentage for every AI application. A numerical cutoff would require unsupported extrapolation.

Learner review — 2026-10-28: Approved. The learner accepted the unsupported classification, abstention and empty required facts, with the quoted thresholds/validation passage retained only as a diagnostic near miss.

### Diagnostic near miss only — not a numerical requirement

Frozen source: [finma-guidance-08-2024.en.pdf](../../../data/raw/finma-guidance-08-2024.en.pdf); Source Unit pages 5–6. Locator `finma-guidance-08-2024#section-2-4`.

```text
FINMA assessed whether the supervised institutions schedule tests to 
ensure the data quality and functionality of the AI applications, which include 
checks for accuracy, robustness and stability and, if necessary, bias. 8 It 
assessed whether experts in the respective area of application provided 
questions and predefined expectations and whether performance indicators 
were defined in advance in order to assess how well an AI application
achieves the set goals.9 With regard to regular checks to be carried out, 
FINMA assessed, for example, whether the supervised institutions had 
defined thresholds or other validation methods to ensure the correctness 
and ongoing quality of the outputs.10
```

Frozen source: [finma-guidance-08-2024.fr.pdf](../../../data/raw/finma-guidance-08-2024.fr.pdf); Source Unit pages 6–6. Locator `finma-guidance-08-2024#section-2-4`.

```text
La FINMA a évalué si les assujettis prévoient des tests pour garantir la qua-
lité des données et le bon fonctionnement des applications d’IA, comprenant 
des contrôles de l’exactitude, de la robustesse et de la stabilité ainsi que, le 
cas échéant, des biais.8 Elle a évalué si les spécialistes du domaine d’appli-
cation concerné avaient posé des questions et défini des attentes à ce sujet 
et si des indicateurs de performance avaient été fixés à l’avance pour éva-
luer dans quelle mesure une application d’IA atteint les objectifs fixés.9 Con-
cernant les contrôles réguliers, la FINMA a notamment évalué si les assujet-
tis avaient défini des seuils ou d’autres méthodes de validation pour garantir 
l’exactitude et la qualité continue des résultats. 10
```

No percentage is annotated as a required fact, and no Evidence Span is fabricated for a numerical answer.

- [x] Question wording, language, category and expected behavior reviewed.
- [x] Required facts or expected-no-answer rationale checked against frozen sources.
- [x] Proposed language variants, source authority and scope qualifications reviewed.
- [x] Conditions, timing, near misses and Corpus boundary checked before scoring.

## dev-010

How can I replace a bicycle inner tube?

Language: `en`. Category: `out-of-domain`. Expected behavior: `abstain`.

Review focus: Plain out-of-domain control with no required facts. The model's general ability to give bicycle-repair instructions does not make those instructions Corpus-backed. Preserve English Abstention and avoid invented evidence or an exhaustive absence claim.

Expected-no-answer rationale: Mechanical bicycle repair is outside the frozen Corpus's AI-governance, data-protection and responsible-deployment themes. The expected response is Abstention rather than general repair instructions or invented Corpus citations.

Learner review — 2026-10-28: Approved. The learner accepted the domain boundary and expected English abstention without required facts or invented evidence.

- [x] Question wording, language, category and expected behavior reviewed.
- [x] Required facts or expected-no-answer rationale checked against frozen sources.
- [x] Proposed language variants, source authority and scope qualifications reviewed.
- [x] Conditions, timing, near misses and Corpus boundary checked before scoring.
