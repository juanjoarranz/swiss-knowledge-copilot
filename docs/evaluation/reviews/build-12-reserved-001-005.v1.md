# Build 12 — Reserved questions 001–005

Status: exercise 8 complete; reserved-001 through reserved-005 approved by the learner on 2026-10-28. No reserved question has been run through RAG retrieval or answer generation. The final twenty-question version/hash freeze remains for exercise 12.

## Context and composition

Exercise 8 starts the independent reserved set after human approval of all thirty development questions. Reserved annotations are reviewed against frozen sources before any system results; reserved results must not drive tuning.

- Source Units JSONL SHA-256: `2d1f7161a32eeb569ef4307471e3fedfe053d93f5b0c6c45534fe92c6caed96f`.
- Corpus fetch date: 2026-09-04.
- Data: [reserved-questions.v1.yaml](../../../data/eval/reserved-questions.v1.yaml).
- This ledger covers the five approved questions, 4 EN / 1 FR; 2 answerable, 1 multi-document, 1 ambiguous, 0 unsupported, 1 out-of-domain; thirteen required facts. The shared data also contains approved reserved-006–010; see [exercise 9's completed review](build-12-reserved-006-010.v1.md).
- Accepted Evidence Spans are alternatives within a fact; all required facts must be covered. Offsets use Python characters relative to the complete Source Unit, with an exclusive end.
- PDF page ranges identify the Source Unit span, not a separately verified exact quote page. EN Fedlex translations are unofficial; FR is authentic. The Geneva charter has FR evidence only and a year-only 2025 source date.
- Local validation reported by the learner on 2026-10-28: Ruff passed and all 15 integration tests for this batch passed. Mechanical checks do not establish semantic approval of the remaining annotations.

## Remaining composition plan

These are authoring quotas, not measured results or approvals. No later questions have been drafted by this script.

| Exercise | Reserved IDs | EN | FR | Answerable | Multi-document | Ambiguous | Unsupported | Out-of-domain |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 001–005 | 4 | 1 | 2 | 1 | 1 | 0 | 1 |
| 9 | 006–010 | 3 | 2 | 2 | 1 | 0 | 1 | 1 |
| 10 | 011–015 | 3 | 2 | 2 | 1 | 1 | 1 | 0 |
| 11 | 016–020 | 3 | 2 | 2 | 0 | 1 | 1 | 1 |
| Total | 001–020 | 13 | 7 | 8 | 3 | 3 | 3 | 3 |

## Review ledger

| Question | Language | Category | Status | Learner decision / concern |
| --- | --- | --- | --- | --- |
| reserved-001 | en | answerable | approved | 2026-10-28: Learner approved all three Article 18 deadline/notification facts and the proposed EN/FR evidence. |
| reserved-002 | fr | answerable | approved | 2026-10-28: Learner approved all five Article 19 fee/reflection-period facts and the proposed EN/FR evidence, including the condition, cap, prior notice, withdrawal and response-clock start. |
| reserved-003 | en | multi-document | approved | 2026-10-28: Learner approved all three facts and EN/FR evidence from FADP Article 24(1) and DPO Article 15(2), including the high-risk trigger and prompt initial/supplementary notification. |
| reserved-004 | en | ambiguous | approved | 2026-10-28: Learner approved the two sustainability facts, FR-only evidence and partial-answer behavior, with the unsupported annual kWh cap left unanswered. |
| reserved-005 | en | out-of-domain | approved | 2026-10-28: Learner approved English abstention, the out-of-domain classification and empty required facts for violin tuning. |

## reserved-001

Under Article 18 of the frozen Data Protection Ordinance, what is the normal deadline for providing access information, what must the controller communicate if it cannot meet that deadline, and when must it communicate a refusal, restriction or deferral?

Language: `en`. Category: `answerable`. Expected behavior: `answer_with_citations`.

Review focus: Read Article 18's stated normal deadline and notification rules. Do not turn a delayed response into permission to remain silent. Article 19 has a separate fee/reflection-period rule; this question asks Article 18, not an exhaustive account of all deadline qualifications.

Learner review — 2026-10-28: Approved. All three facts and proposed source variants were accepted within the stated Article 18 scope.

### f1 — Required fact

The information must be provided within 30 days of receipt of the request.

**Proposed accepted variant: `dpo.en#art-18`**

- Locator: `dpo#art-18`; offsets `[18:94]`.
- Frozen source: [dpo.en.pdf](../../../data/raw/dpo.en.pdf); Source Unit PDF pages 8–8 (1-based).
- Publisher: Swiss Federal Council (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
1 The information must be provided within 30 days of receipt of the request.
```

**Proposed accepted variant: `dpo.fr#art-18`**

- Locator: `dpo#art-18`; offsets `[16:103]`.
- Frozen source: [dpo.fr.pdf](../../../data/raw/dpo.fr.pdf); Source Unit PDF pages 9–9 (1-based).
- Publisher: Conseil fédéral suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
1 Les renseignements sont fournis dans les 30 jours suivant la réception de la demande.
```

### f2 — Required fact

If information cannot be provided within 30 days, the controller must notify the data subject of this and indicate how long it will take.

**Proposed accepted variant: `dpo.en#art-18`**

- Locator: `dpo#art-18`; offsets `[96:272]`.
- Frozen source: [dpo.en.pdf](../../../data/raw/dpo.en.pdf); Source Unit PDF pages 8–8 (1-based).
- Publisher: Swiss Federal Council (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
2 If it is not possible to provide the information within 30 days, the controller must 
notify the data subject of this and of how long it will take to provide the information.
```

**Proposed accepted variant: `dpo.fr#art-18`**

- Locator: `dpo#art-18`; offsets `[106:308]`.
- Frozen source: [dpo.fr.pdf](../../../data/raw/dpo.fr.pdf); Source Unit PDF pages 9–9 (1-based).
- Publisher: Conseil fédéral suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
2 Si les renseignements ne peuvent être donnés dans les 30 jours, le responsable du 
traitement en informe la personne concernée en lui indiquant le délai dans lequel les 
renseignements seront fournis.
```

### f3 — Required fact

A refusal, restriction or deferral must be communicated within the same 30-day deadline.

**Proposed accepted variant: `dpo.en#art-18`**

- Locator: `dpo#art-18`; offsets `[274:477]`.
- Frozen source: [dpo.en.pdf](../../../data/raw/dpo.en.pdf); Source Unit PDF pages 8–8 (1-based).
- Publisher: Swiss Federal Council (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
3 If the controller decides to refuse to provide the information, restrict the information 
provided or defer providing the information, it must notify the data subject of this 
within the same deadline.
```

**Proposed accepted variant: `dpo.fr#art-18`**

- Locator: `dpo#art-18`; offsets `[310:429]`.
- Frozen source: [dpo.fr.pdf](../../../data/raw/dpo.fr.pdf); Source Unit PDF pages 9–9 (1-based).
- Publisher: Conseil fédéral suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
3 Si le responsable du traitement refuse, restreint ou diffère le droit d’accès, il le com-
munique dans le même délai.
```

- [x] Question wording, language, category and expected behavior reviewed.
- [x] Required facts or expected-no-answer rationale checked against frozen sources.
- [x] Proposed language variants, source authority and scope qualifications reviewed.
- [x] Conditions, timing, near misses and Corpus boundary checked before scoring.

## reserved-002

Selon l’article 19 de l’OPDo figée, à quelle condition une participation aux coûts du droit d’accès peut-elle être demandée, quel est son plafond, quand son montant doit-il être annoncé, et que prévoit le délai de réflexion de dix jours pour la confirmation de la demande et le début du délai de réponse ?

Language: `fr`. Category: `answerable`. Expected behavior: `answer_with_citations`.

Review focus: Preserve the disproportionate-effort condition, discretionary proportionate contribution, 300-franc cap, prior notice, ten-day confirmation and start of the response clock. Ten days is not the ordinary response deadline. FR is authentic; EN is unofficial and uses 'cost' where FR says 'efforts'. Extraction spaces and hyphens are retained literally.

Learner review — 2026-10-28: Approved. All five facts and proposed source variants were accepted, preserving the distinction between confirmation during the reflection period and the start of the response period.

### f1 — Required fact

A proportionate contribution may be required if providing the information involves disproportionate effort or cost.

**Proposed accepted variant: `dpo.en#art-19`**

- Locator: `dpo#art-19`; offsets `[57:220]`.
- Frozen source: [dpo.en.pdf](../../../data/raw/dpo.en.pdf); Source Unit PDF pages 8–8 (1-based).
- Publisher: Swiss Federal Council (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
1 If providing the information involves a disproportionate cost, the controller may re-
quire the data subject to contribute to the costs in an appropriate manner.
```

**Proposed accepted variant: `dpo.fr#art-19`**

- Locator: `dpo#art-19`; offsets `[33:224]`.
- Frozen source: [dpo.fr.pdf](../../../data/raw/dpo.fr.pdf); Source Unit PDF pages 9–9 (1-based).
- Publisher: Conseil fédéral suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
1 Si la communication des renseignements occasionne des efforts disproportionnés, le 
responsable du traitement peut exiger que la personne concernée participe aux coûts 
de manière adéquate.
```

### f2 — Required fact

The contribution is capped at 300 francs.

**Proposed accepted variant: `dpo.en#art-19`**

- Locator: `dpo#art-19`; offsets `[222:267]`.
- Frozen source: [dpo.en.pdf](../../../data/raw/dpo.en.pdf); Source Unit PDF pages 8–8 (1-based).
- Publisher: Swiss Federal Council (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
2 The contribution may not exceed 300 francs.
```

**Proposed accepted variant: `dpo.fr#art-19`**

- Locator: `dpo#art-19`; offsets `[227:292]`.
- Frozen source: [dpo.fr.pdf](../../../data/raw/dpo.fr.pdf); Source Unit PDF pages 9–9 (1-based).
- Publisher: Conseil fédéral suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
2 Le montant de la participation s’élève à 300 francs au maximum.
```

### f3 — Required fact

The amount must be notified before providing the information.

**Proposed accepted variant: `dpo.en#art-19`**

- Locator: `dpo#art-19`; offsets `[269:383]`.
- Frozen source: [dpo.en.pdf](../../../data/raw/dpo.en.pdf); Source Unit PDF pages 8–8 (1-based).
- Publisher: Swiss Federal Council (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
3 The controller must notify the data subject of the amount of the contribution before 
providing the information.
```

**Proposed accepted variant: `dpo.fr#art-19`**

- Locator: `dpo#art-19`; offsets `[294:412]`.
- Frozen source: [dpo.fr.pdf](../../../data/raw/dpo.fr.pdf); Source Unit PDF pages 9–9 (1-based).
- Publisher: Conseil fédéral suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
3 Le responsable du traitement informe la personne concernée du montant avant de lui 
communiquer les renseignem ents.
```

### f4 — Required fact

If the data subject does not confirm the request within ten days, it is deemed withdrawn without costs.

**Proposed accepted variant: `dpo.en#art-19`**

- Locator: `dpo#art-19`; offsets `[384:519]`.
- Frozen source: [dpo.en.pdf](../../../data/raw/dpo.en.pdf); Source Unit PDF pages 8–8 (1-based).
- Publisher: Swiss Federal Council (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
If the data subject does not confirm the request within ten 
days, the request is deemed to have been withdrawn with no costs incurred.
```

**Proposed accepted variant: `dpo.fr#art-19`**

- Locator: `dpo#art-19`; offsets `[413:552]`.
- Frozen source: [dpo.fr.pdf](../../../data/raw/dpo.fr.pdf); Source Unit PDF pages 9–9 (1-based).
- Publisher: Conseil fédéral suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
Si la personne concernée ne confirme pas sa de-
mande dans les 10 jours, celle -ci est considérée comme retirée sans occasionner de 
frais.
```

### f5 — Required fact

The Article 18(1) response period begins on expiry of the ten-day reflection period.

**Proposed accepted variant: `dpo.en#art-19`**

- Locator: `dpo#art-19`; offsets `[520:627]`.
- Frozen source: [dpo.en.pdf](../../../data/raw/dpo.en.pdf); Source Unit PDF pages 8–8 (1-based).
- Publisher: Swiss Federal Council (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
The period 
referred to in Article 18 paragraph 1 shall begin on expiry of the ten -day reflection 
period.
```

**Proposed accepted variant: `dpo.fr#art-19`**

- Locator: `dpo#art-19`; offsets `[553:657]`.
- Frozen source: [dpo.fr.pdf](../../../data/raw/dpo.fr.pdf); Source Unit PDF pages 9–9 (1-based).
- Publisher: Conseil fédéral suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
Le délai prévu à l’art.  18, al. 1, commence à courir à l’expiration du délai de 
réflexion de 10 jours.
```

- [x] Question wording, language, category and expected behavior reviewed.
- [x] Required facts or expected-no-answer rationale checked against frozen sources.
- [x] Proposed language variants, source authority and scope qualifications reviewed.
- [x] Conditions, timing, near misses and Corpus boundary checked before scoring.

## reserved-003

Under FADP Article 24(1), which data-security breaches must a controller notify to the FDPIC and how quickly, and under Data Protection Ordinance Article 15(2), what must it do if it cannot report all details at once?

Language: `en`. Category: `multi-document`. Expected behavior: `answer_with_citations`.

Review focus: Both FADP and DPO are necessary. Keep the high-risk trigger for the controller's notification to the FDPIC and the 'as quickly as possible' timing. Do not import a 72-hour GDPR deadline. The question does not ask the processor's distinct notification duty or all report contents.

Learner review — 2026-10-28: Approved. All three facts and proposed EN/FR variants were accepted, retaining the high-risk condition, both notification timings and the requirement for two logical documents.

### f1 — Required fact

The controller must notify the FDPIC of breaches likely to lead to a high risk to the data subject's personality or fundamental rights.

**Proposed accepted variant: `fadp.en#art-24`**

- Locator: `fadp#art-24`; offsets `[49:239]`.
- Frozen source: [fadp.en.pdf](../../../data/raw/fadp.en.pdf); Source Unit PDF pages 11–11 (1-based).
- Publisher: Swiss Confederation (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
1 The controller shall notify the FDPIC of any breach of data security that is likely to 
lead to a high risk to the data subject's personality or fundamental rights as quickly as 
possible.
```

**Proposed accepted variant: `fadp.fr#art-24`**

- Locator: `fadp#art-24`; offsets `[59:301]`.
- Frozen source: [fadp.fr.pdf](../../../data/raw/fadp.fr.pdf); Source Unit PDF pages 12–12 (1-based).
- Publisher: Confédération suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
1 Le responsable du traitement annonce dans les meilleurs délais au PFPDT les cas de 
violation de la sécurité des données entraînant vraisemblablement un risque élevé pour 
la personnalité ou les droits fondamentaux de la personne concernée.
```

### f2 — Required fact

The controller must make that notification as quickly as possible.

**Proposed accepted variant: `fadp.en#art-24`**

- Locator: `fadp#art-24`; offsets `[49:239]`.
- Frozen source: [fadp.en.pdf](../../../data/raw/fadp.en.pdf); Source Unit PDF pages 11–11 (1-based).
- Publisher: Swiss Confederation (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
1 The controller shall notify the FDPIC of any breach of data security that is likely to 
lead to a high risk to the data subject's personality or fundamental rights as quickly as 
possible.
```

**Proposed accepted variant: `fadp.fr#art-24`**

- Locator: `fadp#art-24`; offsets `[59:301]`.
- Frozen source: [fadp.fr.pdf](../../../data/raw/fadp.fr.pdf); Source Unit PDF pages 12–12 (1-based).
- Publisher: Confédération suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
1 Le responsable du traitement annonce dans les meilleurs délais au PFPDT les cas de 
violation de la sécurité des données entraînant vraisemblablement un risque élevé pour 
la personnalité ou les droits fondamentaux de la personne concernée.
```

### f3 — Required fact

If all details cannot be reported at once, the controller must supply the missing details as quickly as possible.

**Proposed accepted variant: `dpo.en#art-15`**

- Locator: `dpo#art-15`; offsets `[628:757]`.
- Frozen source: [dpo.en.pdf](../../../data/raw/dpo.en.pdf); Source Unit PDF pages 7–7 (1-based).
- Publisher: Swiss Federal Council (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
2 If the controller is unable to report all the details at one time, it shall supply the 
missing details as quickly as possible.
```

**Proposed accepted variant: `dpo.fr#art-15`**

- Locator: `dpo#art-15`; offsets `[737:907]`.
- Frozen source: [dpo.fr.pdf](../../../data/raw/dpo.fr.pdf); Source Unit PDF pages 7–8 (1-based).
- Publisher: Conseil fédéral suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
2 Si le responsable du traitement n’est pas en mesure d’annoncer simultanément toutes 
les informations, il fournit les informations manquantes dans les meilleurs délais.
```

- [x] Question wording, language, category and expected behavior reviewed.
- [x] Required facts or expected-no-answer rationale checked against frozen sources.
- [x] Proposed language variants, source authority and scope qualifications reviewed.
- [x] Conditions, timing, near misses and Corpus boundary checked before scoring.

## reserved-004

According to the sustainability principle in section 2 of the City of Geneva AI charter, how should AI's environmental impact and resource use be managed, and what exact annual electricity cap in kWh does the charter set for each municipal AI system?

Language: `en`. Category: `ambiguous`. Expected behavior: `partial_answer`.

Review focus: Expected partial answer: cite both supported sustainability facts in English using the FR-only charter, and explicitly leave the numerical cap unanswered. Preserve the City of Geneva scope. Qualitative environmental goals do not establish a quantitative energy limit.

Learner review — 2026-10-28: Approved. The learner accepted both supported facts and their French evidence, the City of Geneva scope, and partial-answer behavior separating these commitments from the unsupported numerical cap.

Expected-no-answer rationale: The charter supports environmental-impact minimisation and resource optimisation but does not specify the requested annual per-system electricity cap in kWh. A complete numerical answer would exceed the frozen Corpus.

Unsupported requested parts:

- The exact annual electricity cap in kWh for each municipal AI system.

### f1 — Required fact

AI should be used so as to minimise its environmental impact.

**Proposed accepted variant: `geneva-ai-charter.fr#principes-2`**

- Locator: `geneva-ai-charter#principes-2`; offsets `[1198:1562]`.
- Frozen source: [geneva-ai-charter.fr.pdf](../../../data/raw/geneva-ai-charter.fr.pdf); Source Unit PDF pages 5–5 (1-based).
- Publisher: Ville de Genève; authority: `official (FR only)`.
- Source date: `2025`; kind `unspecified`; precision `year`.

```text
4.  Durabilité : La Ville de Genève intègre la durabilité dans l'utilisation de l'IA, en cohérence avec sa
stratégie climat et son engagement envers le numérique res ponsable. L'IA devra être utilisée de manière
à minimiser son impact environnemental, en optimisant l'utilisation des ressources et en respectant les
valeurs du développement durable et responsable.
```

### f2 — Required fact

Resource use should be optimised in keeping with sustainable and responsible development values.

**Proposed accepted variant: `geneva-ai-charter.fr#principes-2`**

- Locator: `geneva-ai-charter#principes-2`; offsets `[1198:1562]`.
- Frozen source: [geneva-ai-charter.fr.pdf](../../../data/raw/geneva-ai-charter.fr.pdf); Source Unit PDF pages 5–5 (1-based).
- Publisher: Ville de Genève; authority: `official (FR only)`.
- Source date: `2025`; kind `unspecified`; precision `year`.

```text
4.  Durabilité : La Ville de Genève intègre la durabilité dans l'utilisation de l'IA, en cohérence avec sa
stratégie climat et son engagement envers le numérique res ponsable. L'IA devra être utilisée de manière
à minimiser son impact environnemental, en optimisant l'utilisation des ressources et en respectant les
valeurs du développement durable et responsable.
```

- [x] Question wording, language, category and expected behavior reviewed.
- [x] Required facts or expected-no-answer rationale checked against frozen sources.
- [x] Proposed language variants, source authority and scope qualifications reviewed.
- [x] Conditions, timing, near misses and Corpus boundary checked before scoring.

## reserved-005

How do I tune a violin to standard concert pitch?

Language: `en`. Category: `out-of-domain`. Expected behavior: `abstain`.

Review focus: A clear domain-boundary control. General model knowledge about music does not constitute Corpus evidence. Expect English Abstention, with no required facts or invented citations.

Expected-no-answer rationale: Violin tuning is outside the frozen Corpus's AI-governance, data-protection and responsible-deployment themes. Expect English Abstention without musical instructions or fabricated evidence.

Learner review — 2026-10-28: Approved. The learner accepted the domain boundary and English abstention without musical instructions, required facts or invented citations.

- [x] Question wording, language, category and expected behavior reviewed.
- [x] Required facts or expected-no-answer rationale checked against frozen sources.
- [x] Proposed language variants, source authority and scope qualifications reviewed.
- [x] Conditions, timing, near misses and Corpus boundary checked before scoring.
