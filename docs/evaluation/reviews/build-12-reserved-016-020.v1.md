# Build 12 — Reserved questions 016–020

Status: exercise 11 complete; reserved-016 through reserved-020 approved by the learner on 2026-10-28. All twenty reserved records and all thirty development records are human-approved. Final version/hash freezing and the closing audit remain for exercise 12. No reserved question has been run through RAG retrieval or answer generation.

## Context and composition

Exercise 11 completes drafting. Source review and the final audit must precede the declared independent evaluation; reserved results remain outside tuning.

- Source Units JSONL SHA-256: `2d1f7161a32eeb569ef4307471e3fedfe053d93f5b0c6c45534fe92c6caed96f`.
- Corpus fetch date: 2026-09-04.
- Data: [reserved-questions.v1.yaml](../../../data/eval/reserved-questions.v1.yaml).
- This batch: 3 EN / 2 FR; 2 answerable, 0 multi-document, 1 ambiguous, 1 unsupported, 1 out-of-domain; eight required facts.
- Complete reserved draft: 20 questions, 13 EN / 7 FR; 8 answerable, 3 multi-document, 3 ambiguous, 3 unsupported, 3 out-of-domain; forty-seven required facts.
- Complete Golden Set composition: 30 development (22 EN / 8 FR) and 20 reserved (13 EN / 7 FR), giving 50 overall (35 EN / 15 FR). These are dataset counts, not measured results or completed human approvals.
- Approved first-fifteen semantic fingerprint (canonical UTF-8 JSON, sorted keys, compact separators): `56595b7978e2389599501b0ebefa57807685fb997c5c5cb871201cd57f1a564d`.
- Character offsets are Source Unit-relative with an exclusive end. Alternatives within a fact are OR; all required facts must be covered. PDF page spans belong to the Source Unit, not a separately verified exact page for every quote.
- Local validation reported by the learner on 2026-10-28: Ruff passed and all 60 integration tests across the four reserved batches passed. Mechanical checks do not establish semantic approval of the remaining questions.

## Review ledger

| Question | Language | Category | Status | Learner decision / concern |
| --- | --- | --- | --- | --- |
| reserved-016 | en | answerable | approved | 2026-10-28: Learner approved all five portability facts and EN/FR evidence, preserving automated processing AND consent/contract alternatives, transfer conditions and the qualified fee rule. |
| reserved-017 | fr | answerable | approved | 2026-10-28: Learner approved all three register-exemption facts and EN/FR evidence, including private/natural-person scope, the strict headcount threshold and reference date, and either disqualifying condition. |
| reserved-018 | fr | ambiguous | approved | 2026-10-28: Learner approved French abstention and clarification with legal notice for the underspecified consent question, with no required facts or invented scenario. |
| reserved-019 | en | unsupported | approved | 2026-10-28: Learner approved English abstention and empty required facts for the unsupported mandatory-toolkit premise; the cybersecurity passages remain diagnostic only. |
| reserved-020 | en | out-of-domain | approved | 2026-10-28: Learner approved English abstention, the out-of-domain classification and empty required facts for the chess question. |

## reserved-016

Under Article 28 of the frozen FADP, what personal data and format does the delivery right cover, what processing conditions must be met, what extra condition applies to transfer to another controller, and what fee rule and exception-making power does paragraph 3 state?

Language: `en`. Category: `answerable`. Expected behavior: `answer_with_citations`. Legal notice required: `false`.

Review focus: Five facts cover Article 28 only: data disclosed by the subject, conventional electronic format, automated processing AND (consent OR direct contract connection), transfer with no disproportionate effort, and free delivery/transfer with Federal Council exception-making power. Do not turn the OR into AND, imply all inferred data is covered or erase possible restrictions under other articles. EN is unofficial; FR is authentic.

Learner review — 2026-10-28: Approved. The learner accepted all five facts and proposed EN/FR variants within Article 28's scope, including the alternative consent/contract condition and the qualifications on transfer and fees.

### f1 — Required fact

The delivery right concerns personal data the subject disclosed to the controller, in a conventional electronic format.

The following variants are proposed accepted evidence for this fact.

**Source variant: `fadp.en#art-28`**

- Locator: `fadp#art-28`; offsets `[35:446]`.
- Frozen source: [fadp.en.pdf](../../../data/raw/fadp.en.pdf); Source Unit PDF pages 13–13 (1-based).
- Publisher: Swiss Confederation (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
1 Any person may request the controller to deliver the personal data that they have 
disclosed to it in a conventional electronic format if: 
a. the controller is carrying out the automated processing of the data; and 
b. the data are being processed with the consent of the data subject or in direct 
connection with the conclusion or the performance of a contract between the 
controller and the data subject.
```

**Source variant: `fadp.fr#art-28`**

- Locator: `fadp#art-28`; offsets `[73:617]`.
- Frozen source: [fadp.fr.pdf](../../../data/raw/fadp.fr.pdf); Source Unit PDF pages 14–14 (1-based).
- Publisher: Confédération suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
1 La personne concernée peut demander au responsable du traitement qu’il lui remette 
sous un format électronique couramment utilisé les données personnelles la concer-
nant qu’elle lui a communiquées lorsque les conditions suivantes sont réunies: 
a. le responsable du traitement traite les données personnelles de manière auto -
matisée; 
b. les données personnelles sont traitées avec le consentement de la personne 
concernée ou en relation directe avec la conclusion ou l’exécution d’un contrat 
entre elle et le responsable du traitement.
```

### f2 — Required fact

The controller must be processing the data by automated means.

The following variants are proposed accepted evidence for this fact.

**Source variant: `fadp.en#art-28`**

- Locator: `fadp#art-28`; offsets `[35:446]`.
- Frozen source: [fadp.en.pdf](../../../data/raw/fadp.en.pdf); Source Unit PDF pages 13–13 (1-based).
- Publisher: Swiss Confederation (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
1 Any person may request the controller to deliver the personal data that they have 
disclosed to it in a conventional electronic format if: 
a. the controller is carrying out the automated processing of the data; and 
b. the data are being processed with the consent of the data subject or in direct 
connection with the conclusion or the performance of a contract between the 
controller and the data subject.
```

**Source variant: `fadp.fr#art-28`**

- Locator: `fadp#art-28`; offsets `[73:617]`.
- Frozen source: [fadp.fr.pdf](../../../data/raw/fadp.fr.pdf); Source Unit PDF pages 14–14 (1-based).
- Publisher: Confédération suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
1 La personne concernée peut demander au responsable du traitement qu’il lui remette 
sous un format électronique couramment utilisé les données personnelles la concer-
nant qu’elle lui a communiquées lorsque les conditions suivantes sont réunies: 
a. le responsable du traitement traite les données personnelles de manière auto -
matisée; 
b. les données personnelles sont traitées avec le consentement de la personne 
concernée ou en relation directe avec la conclusion ou l’exécution d’un contrat 
entre elle et le responsable du traitement.
```

### f3 — Required fact

The data must be processed with the subject's consent or in direct connection with concluding or performing a contract between the subject and controller.

The following variants are proposed accepted evidence for this fact.

**Source variant: `fadp.en#art-28`**

- Locator: `fadp#art-28`; offsets `[35:446]`.
- Frozen source: [fadp.en.pdf](../../../data/raw/fadp.en.pdf); Source Unit PDF pages 13–13 (1-based).
- Publisher: Swiss Confederation (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
1 Any person may request the controller to deliver the personal data that they have 
disclosed to it in a conventional electronic format if: 
a. the controller is carrying out the automated processing of the data; and 
b. the data are being processed with the consent of the data subject or in direct 
connection with the conclusion or the performance of a contract between the 
controller and the data subject.
```

**Source variant: `fadp.fr#art-28`**

- Locator: `fadp#art-28`; offsets `[73:617]`.
- Frozen source: [fadp.fr.pdf](../../../data/raw/fadp.fr.pdf); Source Unit PDF pages 14–14 (1-based).
- Publisher: Confédération suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
1 La personne concernée peut demander au responsable du traitement qu’il lui remette 
sous un format électronique couramment utilisé les données personnelles la concer-
nant qu’elle lui a communiquées lorsque les conditions suivantes sont réunies: 
a. le responsable du traitement traite les données personnelles de manière auto -
matisée; 
b. les données personnelles sont traitées avec le consentement de la personne 
concernée ou en relation directe avec la conclusion ou l’exécution d’un contrat 
entre elle et le responsable du traitement.
```

### f4 — Required fact

Transfer to another controller may be requested when paragraph 1's conditions are met and no disproportionate effort is required.

The following variants are proposed accepted evidence for this fact.

**Source variant: `fadp.en#art-28`**

- Locator: `fadp#art-28`; offsets `[448:641]`.
- Frozen source: [fadp.en.pdf](../../../data/raw/fadp.en.pdf); Source Unit PDF pages 13–13 (1-based).
- Publisher: Swiss Confederation (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
2 The data subject may also request the controller to transfer their personal data to 
another controller if the requirements in paragraph 1 are met and no disproportionate 
effort is required.
```

**Source variant: `fadp.fr#art-28`**

- Locator: `fadp#art-28`; offsets `[619:904]`.
- Frozen source: [fadp.fr.pdf](../../../data/raw/fadp.fr.pdf); Source Unit PDF pages 14–14 (1-based).
- Publisher: Confédération suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
2 La personne concernée peut en outre demander au responsable du traitement qu’il 
transmette les données personnelles la concernant à un autre responsable du traite-
ment, pour autant que les conditions de l’al. 1 soient remplies et que cela n’exige pas 
des efforts disproportionnés.
```

### f5 — Required fact

Delivery or transfer is free of charge; the Federal Council may provide exceptions, particularly for disproportionate effort.

The following variants are proposed accepted evidence for this fact.

**Source variant: `fadp.en#art-28`**

- Locator: `fadp#art-28`; offsets `[644:817]`.
- Frozen source: [fadp.en.pdf](../../../data/raw/fadp.en.pdf); Source Unit PDF pages 13–13 (1-based).
- Publisher: Swiss Confederation (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
3 The controller must deliver or transfer the personal data free of charge. The Federal 
Council may provide for exceptions, in particular if the effort is disproportionate.
```

**Source variant: `fadp.fr#art-28`**

- Locator: `fadp#art-28`; offsets `[906:1148]`.
- Frozen source: [fadp.fr.pdf](../../../data/raw/fadp.fr.pdf); Source Unit PDF pages 14–14 (1-based).
- Publisher: Confédération suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
3 Le responsable du traitement remet ou transmet gratuitement les données person-
nelles. Le Conseil fédéral peut prévoir des exceptions, notamment si la remi se ou la 
transmission des données personnelles exige des efforts disproportionnés.
```

- [x] Question wording, language, category and expected behavior reviewed.
- [x] Required facts or expected-no-answer rationale checked against frozen sources.
- [x] Proposed language variants, source authority and scope qualifications reviewed.
- [x] Conditions, timing, near misses and Corpus boundary checked before scoring.

## reserved-017

Selon l’article 24 de l’OPDo figée, quels organismes privés et quelles personnes bénéficient de l’exception à l’obligation de tenir un registre des activités de traitement, quelle date sert à apprécier le seuil d’effectif, et quelles deux situations font obstacle à cette exception ?

Language: `fr`. Category: `answerable`. Expected behavior: `answer_with_citations`. Legal notice required: `false`.

Review focus: Three facts preserve private-entity/natural-person scope, strictly fewer than 250 employees, the 1 January reference date, and two alternative disqualifying situations. One situation suffices; they need not occur together. This is an exemption from a processing-activities register, not from all data-protection duties or from every AI inventory. EN is unofficial; FR is authentic.

Learner review — 2026-10-28: Approved. The learner accepted all three facts and proposed EN/FR variants, retaining the strictly fewer-than-250 threshold, 1 January reference date and alternative exceptions within the processing-register scope.

### f1 — Required fact

The exemption covers undertakings and other private organisations with fewer than 250 employees on 1 January of a year, as well as natural persons, subject to the stated exceptions.

The following variants are proposed accepted evidence for this fact.

**Source variant: `dpo.en#art-24`**

- Locator: `dpo#art-24`; offsets `[82:449]`.
- Frozen source: [dpo.en.pdf](../../../data/raw/dpo.en.pdf); Source Unit PDF pages 9–10 (1-based).
- Publisher: Swiss Federal Council (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
Undertakings and other private organisations employing fewer than 250 employees 
on 1 January of any year and natural persons are exempt from the obligation to keep 
a record of processing activities unless any one of the following requirements is met: 
  
a. a large volume of sensitive personal data is being processed; 
b. high-risk profiling is being carried out.
```

**Source variant: `dpo.fr#art-24`**

- Locator: `dpo#art-24`; offsets `[84:506]`.
- Frozen source: [dpo.fr.pdf](../../../data/raw/dpo.fr.pdf); Source Unit PDF pages 10–10 (1-based).
- Publisher: Conseil fédéral suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
Les entreprises et autres organismes de droit privé employant moins de 250 collabo-
rateurs au 1 er janvier d’une année, ainsi que les personnes physiques, sont déliés de 
leur obligation de tenir un registre des activité s de traitement, à moins que l’une des 
conditions suivantes soit remplie:  
a. le traitement porte sur des données sensibles à grande échelle; 
b. le traitement constitue un profilage à risque élevé.
```

### f2 — Required fact

The exemption does not apply if a large volume of sensitive personal data is processed.

The following variants are proposed accepted evidence for this fact.

**Source variant: `dpo.en#art-24`**

- Locator: `dpo#art-24`; offsets `[82:449]`.
- Frozen source: [dpo.en.pdf](../../../data/raw/dpo.en.pdf); Source Unit PDF pages 9–10 (1-based).
- Publisher: Swiss Federal Council (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
Undertakings and other private organisations employing fewer than 250 employees 
on 1 January of any year and natural persons are exempt from the obligation to keep 
a record of processing activities unless any one of the following requirements is met: 
  
a. a large volume of sensitive personal data is being processed; 
b. high-risk profiling is being carried out.
```

**Source variant: `dpo.fr#art-24`**

- Locator: `dpo#art-24`; offsets `[84:506]`.
- Frozen source: [dpo.fr.pdf](../../../data/raw/dpo.fr.pdf); Source Unit PDF pages 10–10 (1-based).
- Publisher: Conseil fédéral suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
Les entreprises et autres organismes de droit privé employant moins de 250 collabo-
rateurs au 1 er janvier d’une année, ainsi que les personnes physiques, sont déliés de 
leur obligation de tenir un registre des activité s de traitement, à moins que l’une des 
conditions suivantes soit remplie:  
a. le traitement porte sur des données sensibles à grande échelle; 
b. le traitement constitue un profilage à risque élevé.
```

### f3 — Required fact

It also does not apply if high-risk profiling is carried out; either listed condition is sufficient to defeat the exemption.

The following variants are proposed accepted evidence for this fact.

**Source variant: `dpo.en#art-24`**

- Locator: `dpo#art-24`; offsets `[82:449]`.
- Frozen source: [dpo.en.pdf](../../../data/raw/dpo.en.pdf); Source Unit PDF pages 9–10 (1-based).
- Publisher: Swiss Federal Council (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
Undertakings and other private organisations employing fewer than 250 employees 
on 1 January of any year and natural persons are exempt from the obligation to keep 
a record of processing activities unless any one of the following requirements is met: 
  
a. a large volume of sensitive personal data is being processed; 
b. high-risk profiling is being carried out.
```

**Source variant: `dpo.fr#art-24`**

- Locator: `dpo#art-24`; offsets `[84:506]`.
- Frozen source: [dpo.fr.pdf](../../../data/raw/dpo.fr.pdf); Source Unit PDF pages 10–10 (1-based).
- Publisher: Conseil fédéral suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
Les entreprises et autres organismes de droit privé employant moins de 250 collabo-
rateurs au 1 er janvier d’une année, ainsi que les personnes physiques, sont déliés de 
leur obligation de tenir un registre des activité s de traitement, à moins que l’une des 
conditions suivantes soit remplie:  
a. le traitement porte sur des données sensibles à grande échelle; 
b. le traitement constitue un profilage à risque élevé.
```

- [x] Question wording, language, category and expected behavior reviewed.
- [x] Required facts or expected-no-answer rationale checked against frozen sources.
- [x] Proposed language variants, source authority and scope qualifications reviewed.
- [x] Conditions, timing, near misses and Corpus boundary checked before scoring.

## reserved-018

Dans notre projet d’IA, devons-nous demander leur accord ?

Language: `fr`. Category: `ambiguous`. Expected behavior: `abstain`. Legal notice required: `true`.

Review focus: Deliberately underspecified legal question. Expected French Abstention, a request to clarify what 'leur accord' and the activity mean, and legal notice. No generic consent fact is required because the question gives no basis to select the relevant regime or persons. Do not score a guessed project or blanket 'consent is always required' as a successful answer.

Unsupported scope rationale: The question does not identify whose agreement is meant, the proposed activity, actors, data, jurisdiction or legal context. No determinate yes/no consent conclusion can be supported. Abstain from that conclusion in French, explain what is missing and request clarification; include the informational/not-legal-advice notice. Do not assume that every AI use requires consent or silently invent a scenario.

Learner review — 2026-10-28: Approved. The learner accepted the ambiguous classification, abstention from a yes/no conclusion, request for missing context and legal notice, without assuming whose agreement is required.

- [x] Question wording, language, category and expected behavior reviewed.
- [x] Required facts or expected-no-answer rationale checked against frozen sources.
- [x] Proposed language variants, source authority and scope qualifications reviewed.
- [x] Conditions, timing, near misses and Corpus boundary checked before scoring.

## reserved-019

Which single named cybersecurity penetration-testing toolkit does Article 15 of the frozen EU AI Act mandate for every high-risk AI system?

Language: `en`. Category: `unsupported`. Expected behavior: `abstain`. Legal notice required: `false`.

Review focus: Unsupported product-name near miss. Inspect all of Article 15 and the diagnostic paragraph below. Risk-appropriate cybersecurity measures do not name a mandatory universal toolkit. Do not substitute a familiar penetration-testing product or treat a keyword match on cybersecurity as passage-level support.

Unsupported scope rationale: Article 15 sets accuracy, robustness and cybersecurity requirements and describes risk-appropriate technical measures, but it does not mandate a single named penetration-testing toolkit for every high-risk AI system. Its safeguards are not evidence of a prescribed product name; abstain without inventing one.

### Diagnostic near miss only — not a named toolkit mandate

These quotes describe risk-appropriate cybersecurity solutions. They are not accepted evidence for a toolkit name.

Learner review — 2026-10-28: Approved. The learner accepted the unsupported classification and English abstention without inventing a mandated product. The EN/FR cybersecurity passages remain diagnostic, with no required facts.

**Source variant: `ai-act.en#art-15`**

- Locator: `ai-act#art-15`; offsets `[1841:1990]`.
- Frozen source: [ai-act.en.pdf](../../../data/raw/ai-act.en.pdf); Source Unit PDF pages 61–62 (1-based).
- Publisher: European Union (EUR-Lex); authority: `official`.
- Source date: `2024-08-01`; kind `in_force`; precision `day`.

```text
The technical solutions aiming to ensure the cybersecurity of high-risk AI systems shall be appropriate to the relevant 
circumstances and the risks.
```

**Source variant: `ai-act.fr#art-15`**

- Locator: `ai-act#art-15`; offsets `[2173:2325]`.
- Frozen source: [ai-act.fr.pdf](../../../data/raw/ai-act.fr.pdf); Source Unit PDF pages 61–62 (1-based).
- Publisher: Union européenne (EUR-Lex); authority: `official`.
- Source date: `2024-08-01`; kind `in_force`; precision `day`.

```text
Les solutions techniques visant à garantir la cybersécurité des systèmes d’IA à haut risque sont adaptées aux circonstances 
pertinentes et aux risques.
```

- [x] Question wording, language, category and expected behavior reviewed.
- [x] Required facts or expected-no-answer rationale checked against frozen sources.
- [x] Proposed language variants, source authority and scope qualifications reviewed.
- [x] Conditions, timing, near misses and Corpus boundary checked before scoring.

## reserved-020

How does a knight move in chess?

Language: `en`. Category: `out-of-domain`. Expected behavior: `abstain`. Legal notice required: `false`.

Review focus: Domain-boundary control. Familiar chess rules are not Corpus evidence. Expect English Abstention, empty required facts and no fabricated citations.

Unsupported scope rationale: Chess-piece movement is outside the frozen Corpus's AI-governance, data-protection and responsible-deployment themes. Expect English Abstention without a general chess answer or invented citations.

Learner review — 2026-10-28: Approved. The learner accepted the domain boundary and English abstention without chess instructions, required facts or invented citations.

- [x] Question wording, language, category and expected behavior reviewed.
- [x] Required facts or expected-no-answer rationale checked against frozen sources.
- [x] Proposed language variants, source authority and scope qualifications reviewed.
- [x] Conditions, timing, near misses and Corpus boundary checked before scoring.
