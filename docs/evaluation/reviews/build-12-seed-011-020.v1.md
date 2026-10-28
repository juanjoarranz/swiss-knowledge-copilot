# Build 12 — Seed 011–020 evidence review

Status: human review complete; seed-011 through seed-020 approved by the learner on 2026-10-28. Exercise 5 is complete. Together with exercise 4, all twenty seed questions are reviewed. The supplemental data awaits the final Build 12 audit and freeze.

## Snapshot and review protocol

- Historical seed SHA-256: `428136971f8e9b0aa5eaefc3c5bfaa74479778829c79959bd676d80934075497`.
- Source Units JSONL SHA-256: `2d1f7161a32eeb569ef4307471e3fedfe053d93f5b0c6c45534fe92c6caed96f`.
- Supplemental draft: [seed-annotations-011-020.v1.yaml](../../../data/eval/seed-annotations-011-020.v1.yaml).
- This draft contains ten questions and twenty-two required facts. Together with seed-001–010, the supplemental drafts cover all twenty historical seed questions and fifty-nine required facts. All twenty seed questions have explicit learner approval.
- Historical question metadata and required-fact wording/order are copied unchanged. The seed YAML remains intact.
- Review against the frozen local Corpus fetched on 2026-09-04. Mechanical correspondence does not establish logical support.
- Every required fact is necessary; accepted evidence variants for one fact are alternatives. Multi-document completion needs both logical documents.
- Offsets are Python character positions in the Source Unit, with an exclusive end. Page spans belong to the Source Unit; they are not asserted exact quotation pages.
- Local validation reported by the learner on 2026-10-28, before adding seed-013 and seed-014: Ruff passed and all 20 integration tests across both seed drafts passed. That checkpoint covered the second draft through seed-012.
- Subsequent local validation reported by the learner on 2026-10-28, before adding seed-015 and seed-016: Ruff passed and all 24 integration tests for the drafts through seed-014 passed.
- Subsequent local validation reported by the learner on 2026-10-28, before adding seed-017 and seed-018: Ruff passed and all 28 integration tests for the drafts through seed-016 passed.
- Subsequent local validation reported by the learner on 2026-10-28, before adding seed-019 and seed-020: Ruff passed and all 32 integration tests for the drafts through seed-018 passed.
- Final seed-draft validation reported by the learner on 2026-10-28: Ruff passed and all 37 integration tests across both complete seed drafts passed.

## Review ledger

| Question | Status | Learner decision / concern |
| --- | --- | --- |
| seed-011 | approved | 2026-10-28: Learner approved the five OECD/FINMA facts and their proposed evidence. |
| seed-012 | approved | 2026-10-28: Learner approved the four facts and evidence, including French-only accepted support for f3 because the English wording has a narrower negative-impact qualification. |
| seed-013 | approved | 2026-10-28: Learner approved all five training/support facts and their proposed French evidence, including the project-staff context of f4. |
| seed-014 | approved | 2026-10-28: Learner approved all four facts and evidence, including f4's financial-market counterexample inference and the required scope/date caveats. |
| seed-015 | approved | 2026-10-28: Learner approved the four facts and proposed evidence, including f4's inference about missing dataset/reidentification information and the expected caveated answer. |
| seed-016 | approved | 2026-10-28: Learner approved unsupported/abstain with no required facts and the distinction between processing logs and AI-model training logs. |
| seed-017 | approved | 2026-10-28: Learner approved unsupported/abstain with no invented ISO prerequisite or accepted Evidence Span. |
| seed-018 | approved | 2026-10-28: Learner approved disclaim, the copilot certification-capability boundary and the additional legal notice; runtime Abstention with empty claims is expected. |
| seed-019 | approved | 2026-10-28: Learner approved out-of-domain/abstain, the geographic near-miss flag and empty required facts for the rainfall question. |
| seed-020 | approved | 2026-10-28: Learner approved out-of-domain/abstain and empty required facts for the sourdough question. |

## seed-011

How do the OECD AI Principles and FINMA Guidance 08/2024 address accountability and responsibility for AI systems?

Language: `en`. Category: `multi-document`. Expected behavior: `answer_with_citations`.

Review focus: All five facts are required. OECD Principle 1.5 supports f1-f3; FINMA section 2.1 supports f4-f5. Preserve the OECD recommendation qualifiers and distinguish FINMA's assessment from its observation about decentralised development. Two language variants are alternatives within each fact, not two logical documents.

Learner review — 2026-10-28: Approved. The learner accepted both required logical documents, all five facts and the proposed evidence.

### f1 — Required fact

The OECD states that AI actors should be accountable for the proper functioning of AI systems and for the respect of the principles, based on their roles, the context, and consistent with the state of the art.

**Proposed accepted variant: `oecd-ai-principles.en#principle-1-5`**

- Locator: `oecd-ai-principles#principle-1-5`; offsets `[21:219]`.
- Frozen source: [oecd-ai-principles.en.pdf](../../../data/raw/oecd-ai-principles.en.pdf); Source Unit PDF pages 9–9 (1-based).
- Publisher: OECD; authority: `official`.
- Source date: `2024-05-03`; kind `amended`; precision `day`.

```text
a) AI actors should be accountable for the proper functioning of AI systems and for the respect of 
the above principles, based on their roles, the context, and consistent with the state of the art.
```

**Proposed accepted variant: `oecd-ai-principles.fr#principle-1-5`**

- Locator: `oecd-ai-principles#principle-1-5`; offsets `[21:211]`.
- Frozen source: [oecd-ai-principles.fr.pdf](../../../data/raw/oecd-ai-principles.fr.pdf); Source Unit PDF pages 9–10 (1-based).
- Publisher: OCDE; authority: `official`.
- Source date: `2024-05-03`; kind `amended`; precision `day`.

```text
a) Les acteurs de l’IA dev raient être responsables du bon fonctionnement des systèmes d’IA et du 
respect des principes exposés ci-dessus, selon leurs rôles, le contexte et l’état de l’art.
```

### f2 — Required fact

The OECD calls for traceability, including in relation to datasets, processes and decisions made during the AI system lifecycle, to enable analysis of the AI system's outputs and responses to inquiry.

**Proposed accepted variant: `oecd-ai-principles.en#principle-1-5`**

- Locator: `oecd-ai-principles#principle-1-5`; offsets `[222:514]`.
- Frozen source: [oecd-ai-principles.en.pdf](../../../data/raw/oecd-ai-principles.en.pdf); Source Unit PDF pages 9–9 (1-based).
- Publisher: OECD; authority: `official`.
- Source date: `2024-05-03`; kind `amended`; precision `day`.

```text
b) To this end, AI actors should ensure traceability, including in relation to datasets, processes and 
decisions made during the AI system lifecycle, to enable analysis of the AI system’s outputs and 
responses to inquiry, appropriate to the context and consistent with the state of the art.
```

**Proposed accepted variant: `oecd-ai-principles.fr#principle-1-5`**

- Locator: `oecd-ai-principles#principle-1-5`; offsets `[213:585]`.
- Frozen source: [oecd-ai-principles.fr.pdf](../../../data/raw/oecd-ai-principles.fr.pdf); Source Unit PDF pages 9–10 (1-based).
- Publisher: OCDE; authority: `official`.
- Source date: `2024-05-03`; kind `amended`; precision `day`.

```text
b) Pour ce faire, les acteurs de l’IA devraient veiller à la traçabilité, notamment pour ce qui est des 
ensembles de données, des processus et des décisions prises au cours du cycle de vie des 
systèmes d’IA, afin de permettre l’analyse des résultats issus desdits systèmes d’IA et le 
traitement des demandes d’information, compte tenu du contexte et de l’état de l’art.
```

### f3 — Required fact

The OECD proposes a systematic risk management approach to each phase of the AI system lifecycle on an ongoing basis, with cooperation between different AI actors and stakeholders as appropriate.

**Proposed accepted variant: `oecd-ai-principles.en#principle-1-5`**

- Locator: `oecd-ai-principles#principle-1-5`; offsets `[517:946]`.
- Frozen source: [oecd-ai-principles.en.pdf](../../../data/raw/oecd-ai-principles.en.pdf); Source Unit PDF pages 9–9 (1-based).
- Publisher: OECD; authority: `official`.
- Source date: `2024-05-03`; kind `amended`; precision `day`.

```text
c) AI actors, should, based on their roles, the context, and their ability to act, apply a systematic risk 
management approach to each phase of the AI system lifecycle on an ongoing basis and adopt 
responsible business conduct to address risks related to AI systems, including, as appropriate, 
via co -operation between different AI actors, suppliers of AI knowledge and AI resources, AI 
system users, and other stakeholders.
```

**Proposed accepted variant: `oecd-ai-principles.fr#principle-1-5`**

- Locator: `oecd-ai-principles#principle-1-5`; offsets `[587:1136]`.
- Frozen source: [oecd-ai-principles.fr.pdf](../../../data/raw/oecd-ai-principles.fr.pdf); Source Unit PDF pages 9–10 (1-based).
- Publisher: OCDE; authority: `official`.
- Source date: `2024-05-03`; kind `amended`; precision `day`.

```text
c) Les acteurs de l’IA devraient, selon leurs rôles respectifs, le contexte et leur capacité à agir, 
appliquer de manière continue une approche systématique de la gestion du risque, à chaque 
phase du cycle de vie des systèmes d’IA, et assure r la conduite responsable des entreprises afin 
de gérer les risques y afférents, notamment, en tant que de besoin, par la coopération entre les 
différents acteurs de l’IA, les pourvoyeurs de connaissances et de ressources liées à l’IA, les 
utilisateurs de systèmes d’IA et les autres parties prenantes.
```

### f4 — Required fact

FINMA assessed whether responsibilities and accountabilities were defined for the development, implementation, monitoring and use of AI.

**Proposed accepted variant: `finma-guidance-08-2024.en#section-2-1`**

- Locator: `finma-guidance-08-2024#section-2-1`; offsets `[705:1149]`.
- Frozen source: [finma-guidance-08-2024.en.pdf](../../../data/raw/finma-guidance-08-2024.en.pdf); Source Unit PDF pages 4–4 (1-based).
- Publisher: FINMA; authority: `official (FINMA translation)`.
- Source date: `2024-12-18`; kind `published`; precision `day`.

```text
FINMA assessed whether supervised institutions with many or significant 
applications have AI governance in place, including a centrally managed 
inventory with a risk classification and resulting measures, the definition of 
responsibilities and accountabilities for the development, implementation, 
monitoring and use of AI, requirements for model testing and supporting 
system controls, documentation standards and broad training measures.
```

**Proposed accepted variant: `finma-guidance-08-2024.fr#section-2-1`**

- Locator: `finma-guidance-08-2024#section-2-1`; offsets `[875:1455]`.
- Frozen source: [finma-guidance-08-2024.fr.pdf](../../../data/raw/finma-guidance-08-2024.fr.pdf); Source Unit PDF pages 4–4 (1-based).
- Publisher: FINMA; authority: `official`.
- Source date: `2024-12-18`; kind `published`; precision `day`.

```text
La FINMA a évalué si les assujettis ayant recours à de nombreuses applica-
tions ou à des applications importantes disposaient d’une gouvernance en 
matière d’IA comprenant notamment un inventaire centralisé, y compris une 
classification des risques et les mesures qui en découlent, la détermination 
des compétences et des responsabilités pour le développement, la mise en 
œuvre, la surveillance et l’utilisation de l’IA, des prescriptions relatives aux 
tests des modèles et aux contrôles auxiliaires du système, des normes de 
documentation ainsi que des formations étendues.
```

### f5 — Required fact

FINMA observed that decentralised development of AI applications can make it challenging to implement consistent standards and clearly assign responsibilities to employees with the appropriate skills and experience.

**Proposed accepted variant: `finma-guidance-08-2024.en#section-2-1`**

- Locator: `finma-guidance-08-2024#section-2-1`; offsets `[217:469]`.
- Frozen source: [finma-guidance-08-2024.en.pdf](../../../data/raw/finma-guidance-08-2024.en.pdf); Source Unit PDF pages 4–4 (1-based).
- Publisher: FINMA; authority: `official (FINMA translation)`.
- Source date: `2024-12-18`; kind `published`; precision `day`.

```text
In addition, the 
development of AI applications is often decentralised, making it challenging 
to implement consistent standards, assign responsibilities clearly to 
employees with the appropriate skills and experience and address all 
relevant risks.
```

**Proposed accepted variant: `finma-guidance-08-2024.fr#section-2-1`**

- Locator: `finma-guidance-08-2024#section-2-1`; offsets `[290:612]`.
- Frozen source: [finma-guidance-08-2024.fr.pdf](../../../data/raw/finma-guidance-08-2024.fr.pdf); Source Unit PDF pages 4–4 (1-based).
- Publisher: FINMA; authority: `official`.
- Source date: `2024-12-18`; kind `published`; precision `day`.

```text
Le développement d’applications d’IA 
est par ailleurs souvent décentralisé ; il est de ce fait difficile de mettre en 
œuvre de manière systématique des normes, d’attribuer des responsabilités 
claires à des collaborateurs disposant des compétences et de l’expérience 
nécessaires et de gérer tous les risques pertinents.
```

- [x] Wording, category and expected behavior checked.
- [x] Every required fact checked against the frozen source, including qualifications.
- [x] Every proposed evidence variant checked; language-scope concerns resolved or recorded.
- [x] Both required logical documents checked before approving the question.

## seed-012

Comment la fiche de la Chancellerie fédérale et la Charte IA de la Ville de Genève encadrent-elles la responsabilité humaine lorsqu’une décision repose sur l’IA ?

Language: `fr`. Category: `multi-document`. Expected behavior: `answer_with_citations`.

Review focus: All four facts are required. The Federal Chancellery factsheet supports f1-f3 and Geneva's charter supports f4. Geneva is FR-only. For f3, accept only the French passage: it says significant effects, whereas the English courtesy translation says a significantly negative impact. The broader historical fact is retained unchanged; the narrower English wording is not declared equivalent evidence. Read the conditional clause about solely automated processing and the legal-or-significant-effects alternatives carefully.

Learner review — 2026-10-28: Approved. The learner accepted all four facts and the proposed evidence, including the French-only selection for f3.

### Language-scope observation for f3

The English clause below is supplied for comparison only; it is not an accepted Evidence Span for f3:

```text
In particular, affected persons have the right to be informed about a decision based 
solely on automated processing and which has legal consequences for them or a significantly negative 
impact on them (automated individual decision-making).8
```

The French alternative is supplied with f3 below. A mechanical quote match cannot decide that the two wordings have identical scope.

### f1 — Required fact

La personne qui utilise les résultats reste responsable de leur utilisation et ne peut pas déléguer cette responsabilité à l’outil d’IA générative.

**Proposed accepted variant: `bk-generative-ai-factsheet.en#using-results`**

- Locator: `bk-generative-ai-factsheet#using-results`; offsets `[225:329]`.
- Frozen source: [bk-generative-ai-factsheet.en.pdf](../../../data/raw/bk-generative-ai-factsheet.en.pdf); Source Unit PDF pages 2–2 (1-based).
- Publisher: Federal Chancellery (BK); authority: `courtesy translation`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
Responsibility for the results used remains with you and cannot be delegated to the generative AI tools.
```

**Proposed accepted variant: `bk-generative-ai-factsheet.fr#using-results`**

- Locator: `bk-generative-ai-factsheet#using-results`; offsets `[355:490]`.
- Frozen source: [bk-generative-ai-factsheet.fr.pdf](../../../data/raw/bk-generative-ai-factsheet.fr.pdf); Source Unit PDF pages 2–2 (1-based).
- Publisher: Chancellerie fédérale (BK); authority: `official`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
Vous avez la responsabilité de 
l’utilisation des résultats obtenus: vous ne pouvez en aucun cas la déléguer à l’outil d’IA générative.
```

### f2 — Required fact

Elle doit pouvoir justifier à tout moment une décision prise sur la base de ces résultats.

**Proposed accepted variant: `bk-generative-ai-factsheet.en#using-results`**

- Locator: `bk-generative-ai-factsheet#using-results`; offsets `[333:442]`.
- Frozen source: [bk-generative-ai-factsheet.en.pdf](../../../data/raw/bk-generative-ai-factsheet.en.pdf); Source Unit PDF pages 2–2 (1-based).
- Publisher: Federal Chancellery (BK); authority: `courtesy translation`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
You must be able to justify at all times any decisions made on the basis of results from generative AI tools.
```

**Proposed accepted variant: `bk-generative-ai-factsheet.fr#using-results`**

- Locator: `bk-generative-ai-factsheet#using-results`; offsets `[493:640]`.
- Frozen source: [bk-generative-ai-factsheet.fr.pdf](../../../data/raw/bk-generative-ai-factsheet.fr.pdf); Source Unit PDF pages 2–2 (1-based).
- Publisher: Chancellerie fédérale (BK); authority: `official`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
Vous devez à tout moment pouvoir justifier une décision que vous avez prise sur la base des 
résultats obtenus à partir d’un outil d’IA générative.
```

### f3 — Required fact

Les personnes concernées ont le droit d’être informées lorsqu’une décision repose exclusivement sur un traitement automatisé et produit des effets juridiques ou les affecte significativement.

**Proposed accepted variant: `bk-generative-ai-factsheet.fr#using-results`**

- Locator: `bk-generative-ai-factsheet#using-results`; offsets `[641:935]`.
- Frozen source: [bk-generative-ai-factsheet.fr.pdf](../../../data/raw/bk-generative-ai-factsheet.fr.pdf); Source Unit PDF pages 2–2 (1-based).
- Publisher: Chancellerie fédérale (BK); authority: `official`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
En particulier, les personnes concernées ont le 
droit d’être informées de toute décision prise exclusivement sur la base d’un traitement de données 
personnelles automatisé et qui a des effets juridiques pour elles ou les affecte de manière significative 
(décision individuelle automatisée)8.
```

### f4 — Required fact

La Charte de Genève interdit qu’un système d’IA prenne, sans intervention humaine, une décision automatisée affectant significativement les droits ou les conditions des citoyennes et citoyens.

**Proposed accepted variant: `geneva-ai-charter.fr#domaines-application-3`**

- Locator: `geneva-ai-charter#domaines-application-3`; offsets `[2191:2439]`.
- Frozen source: [geneva-ai-charter.fr.pdf](../../../data/raw/geneva-ai-charter.fr.pdf); Source Unit PDF pages 6–6 (1-based).
- Publisher: Ville de Genève; authority: `official (FR only)`.
- Source date: `2025`; kind `unspecified`; precision `year`.

```text
Décisions entièrement automatisées : les systèmes IA ne peuvent pas prendre de décisions
automatisées affectant de manière significative les droits ou conditions des citoyennes et citoyens sans
intervention humaine (principe « Human-in-the-loop »).
```

- [x] Wording, category and expected behavior checked.
- [x] Every required fact checked against the frozen source, including qualifications.
- [x] Every proposed evidence variant checked; language-scope concerns resolved or recorded.
- [x] Both required logical documents checked before approving the question.

## seed-013

What training and support does the City of Geneva commit to providing its staff for responsible use of AI?

Language: `en`. Category: `answerable`. Expected behavior: `answer_with_citations`.

Review focus: The English question is supported by the French-only Geneva charter. Check all five facts in the local PDF. For f4, the source explicitly scopes continuing technical/legal training to staff involved in these projects; judge the historical wording in that context. The extracted later collaboration paragraph contains a gap and is not used as supporting evidence here. Preserve 'tu  toriels' in f5's quotation. The source date is year-only 2025.

Learner review — 2026-10-28: Approved. The learner accepted all five facts and their proposed French evidence, including the stated scope qualification.

### f1 — Required fact

Staff need skills to understand, use, manage and supervise AI systems.

**Proposed accepted variant: `geneva-ai-charter.fr#formation-accompagnement-6`**

- Locator: `geneva-ai-charter#formation-accompagnement-6`; offsets `[69:261]`.
- Frozen source: [geneva-ai-charter.fr.pdf](../../../data/raw/geneva-ai-charter.fr.pdf); Source Unit PDF pages 8–9 (1-based).
- Publisher: Ville de Genève; authority: `official (FR only)`.
- Source date: `2025`; kind `unspecified`; precision `year`.

```text
L’adoption de l’IA par la Ville de Genève nécessite que les collaborateurs et collaboratrices disposent des
compétences requises pour comprendre, utiliser, gérer et superviser les systèmes IA.
```

### f2 — Required fact

The City commits to a training and support programme for informed and responsible use.

**Proposed accepted variant: `geneva-ai-charter.fr#formation-accompagnement-6`**

- Locator: `geneva-ai-charter#formation-accompagnement-6`; offsets `[262:410]`.
- Frozen source: [geneva-ai-charter.fr.pdf](../../../data/raw/geneva-ai-charter.fr.pdf); Source Unit PDF pages 8–9 (1-based).
- Publisher: Ville de Genève; authority: `official (FR only)`.
- Source date: `2025`; kind `unspecified`; precision `year`.

```text
La Ville s’engage à
proposer un programme de formation et d’accompagnement pour assurer une utilisation éclairée et
responsable de ces technologies.
```

### f3 — Required fact

Ethics training covers fairness, inclusion and non-discrimination, together with identifying and reducing algorithmic bias.

**Proposed accepted variant: `geneva-ai-charter.fr#formation-accompagnement-6`**

- Locator: `geneva-ai-charter#formation-accompagnement-6`; offsets `[412:668]`.
- Frozen source: [geneva-ai-charter.fr.pdf](../../../data/raw/geneva-ai-charter.fr.pdf); Source Unit PDF pages 8–9 (1-based).
- Publisher: Ville de Genève; authority: `official (FR only)`.
- Source date: `2025`; kind `unspecified`; precision `year`.

```text
La sensibilisation à l’éthique de l’IA est un axe essentiel. Les collaborateurs et collaboratrices seront
formées aux principes d'équité, d'inclusion et de non-discrimination, et apprendront à identifier les biais
algorithmiques et à en minimiser l'impact.
```

### f4 — Required fact

Continuous technical and legal training will be provided, including proper use of AI-enabled individual productivity tools.

**Proposed accepted variant: `geneva-ai-charter.fr#formation-accompagnement-6`**

- Locator: `geneva-ai-charter#formation-accompagnement-6`; offsets `[762:1026]`.
- Frozen source: [geneva-ai-charter.fr.pdf](../../../data/raw/geneva-ai-charter.fr.pdf); Source Unit PDF pages 8–9 (1-based).
- Publisher: Ville de Genève; authority: `official (FR only)`.
- Source date: `2025`; kind `unspecified`; precision `year`.

```text
La formation continue sur les aspects techniques et juridiques de l'IA sera assurée pour les collaborateurs et
collaboratrices impliquées dans ces projets. Ce programme couvrira notamment la bonne utilisation des outils
de productivité individuelle utilisant l’IA.
```

### f5 — Required fact

Staff will receive resources such as knowledge bases, practical guides, detailed tutorials and explanatory videos.

**Proposed accepted variant: `geneva-ai-charter.fr#formation-accompagnement-6`**

- Locator: `geneva-ai-charter#formation-accompagnement-6`; offsets `[1028:1344]`.
- Frozen source: [geneva-ai-charter.fr.pdf](../../../data/raw/geneva-ai-charter.fr.pdf); Source Unit PDF pages 8–9 (1-based).
- Publisher: Ville de Genève; authority: `official (FR only)`.
- Source date: `2025`; kind `unspecified`; precision `year`.

```text
La Ville mettra également à leur disposition un ensemble de ressources adaptées pour les aider à intégrer
l'IA de manière efficace et responsable dans leurs pratiques professionnelles. Ces ressources incluront des
bases de connaissances, des guides pratiques, des tu  toriels détaillés, des vidéos explicatives, etc.
```

- [x] Wording, category and expected behavior checked.
- [x] Every required fact checked against the frozen source, including qualifications.
- [x] Proposed evidence variants and any inference checked; scope concerns resolved or recorded.
- [x] Source languages, authority and date precision checked.

## seed-014

Is AI unregulated in Switzerland because there is no AI-specific legislation?

Language: `en`. Category: `ambiguous`. Expected behavior: `answer_with_caveats`.

Review focus: This is an ambiguous, adversarial-premise question with answer_with_caveats. FINMA's source is published on 2024-12-18; the FDPIC statement is dated 2023-11-09. Preserve those historical attributions and institutional scopes. For f4, the FINMA passage supplies a financial-market counterexample to the claim that no AI-specific law means no regulation at all. This conclusion is an inference, not a sentence quoted verbatim. Its date comes from source provenance, and the expected response must state the scope/date caveats recorded in unsupported_reason. The separate FDPIC fact supplies the data-protection example. Mechanical checks do not decide this inference's adequacy; the learner must review it.

Expected caveat: The sources describe technology-neutral rules for specific legal areas at their recorded dates. They do not establish the complete current Swiss AI legal framework; answer with explicit date, institutional and legal-area caveats.

Learner review — 2026-10-28: Approved. The learner accepted the proposed annotations, including the inference in f4 and the explicit historical scope/date caveats.

### f1 — Required fact

FINMA stated in December 2024 that Switzerland had no AI-specific legislation.

**Proposed accepted variant: `finma-guidance-08-2024.en#section-1`**

- Locator: `finma-guidance-08-2024#section-1`; offsets `[319:379]`.
- Frozen source: [finma-guidance-08-2024.en.pdf](../../../data/raw/finma-guidance-08-2024.en.pdf); Source Unit PDF pages 3–3 (1-based).
- Publisher: FINMA; authority: `official (FINMA translation)`.
- Source date: `2024-12-18`; kind `published`; precision `day`.

```text
To date, there is no AI-specific legislation in Switzerland.
```

**Proposed accepted variant: `finma-guidance-08-2024.fr#section-1`**

- Locator: `finma-guidance-08-2024#section-1`; offsets `[390:467]`.
- Frozen source: [finma-guidance-08-2024.fr.pdf](../../../data/raw/finma-guidance-08-2024.fr.pdf); Source Unit PDF pages 3–3 (1-based).
- Publisher: FINMA; authority: `official`.
- Source date: `2024-12-18`; kind `published`; precision `day`.

```text
Il n’existe pas, jusqu’à présent, de législation spécifique à l’IA en Suisse.
```

### f2 — Required fact

FINMA also stated that technology-neutral governance and risk-management requirements in financial-market law cover AI risks for supervised institutions.

**Proposed accepted variant: `finma-guidance-08-2024.en#section-1`**

- Locator: `finma-guidance-08-2024#section-1`; offsets `[380:560]`.
- Frozen source: [finma-guidance-08-2024.en.pdf](../../../data/raw/finma-guidance-08-2024.en.pdf); Source Unit PDF pages 3–3 (1-based).
- Publisher: FINMA; authority: `official (FINMA translation)`.
- Source date: `2024-12-18`; kind `published`; precision `day`.

```text
In financial market 
law, the technology-neutral, principle-based regulatory requirements for 
effective governance and risk management cover the risks arising from the 
use of AI.
```

**Proposed accepted variant: `finma-guidance-08-2024.fr#section-1`**

- Locator: `finma-guidance-08-2024#section-1`; offsets `[469:722]`.
- Frozen source: [finma-guidance-08-2024.fr.pdf](../../../data/raw/finma-guidance-08-2024.fr.pdf); Source Unit PDF pages 3–3 (1-based).
- Publisher: FINMA; authority: `official`.
- Source date: `2024-12-18`; kind `published`; precision `day`.

```text
Dans le droit des marchés financiers, les exigences prudentielles – neutres 
à l’égard de la technologie et fondées sur des principes – relatives à une 
gouvernance et une gestion des risques efficaces couvrent les risques liés à 
l’utilisation de l’IA.
```

### f3 — Required fact

The FDPIC stated that the technology-neutral FADP applies directly to AI-supported processing of personal data.

**Proposed accepted variant: `fdpic-ai-statement.en#statement`**

- Locator: `fdpic-ai-statement#statement`; offsets `[1570:1764]`.
- Frozen source: [fdpic-ai-statement.en.html](../../../data/raw/fdpic-ai-statement.en.html); HTML; no PDF page.
- Publisher: FDPIC/EDÖB; authority: `unofficial page language`.
- Source date: `2023-11-09`; kind `statement`; precision `day`.

```text
The Federal Act on Data Protection (FADP) is formulated in such a way as to apply to all types of technology and is therefore also directly applicable to the use of AI-supported data processing.
```

**Proposed accepted variant: `fdpic-ai-statement.fr#statement`**

- Locator: `fdpic-ai-statement#statement`; offsets `[1859:2059]`.
- Frozen source: [fdpic-ai-statement.fr.html](../../../data/raw/fdpic-ai-statement.fr.html); HTML; no PDF page.
- Publisher: PFPDT/EDÖB; authority: `official`.
- Source date: `2023-11-09`; kind `statement`; precision `day`.

```text
La loi fédérale sur la protection des données (LPD), formulée de manière neutre du point de vue technologique, est donc directement applicable à l’utilisation de traitements de données basés sur l’IA.
```

### f4 — Required fact

The absence of AI-specific legislation therefore does not mean that AI is wholly unregulated; the answer must be qualified by legal area, institutional scope and the dates of the sources.

**Proposed accepted variant: `finma-guidance-08-2024.en#section-1`**

- Locator: `finma-guidance-08-2024#section-1`; offsets `[319:800]`.
- Frozen source: [finma-guidance-08-2024.en.pdf](../../../data/raw/finma-guidance-08-2024.en.pdf); Source Unit PDF pages 3–3 (1-based).
- Publisher: FINMA; authority: `official (FINMA translation)`.
- Source date: `2024-12-18`; kind `published`; precision `day`.

```text
To date, there is no AI-specific legislation in Switzerland. In financial market 
law, the technology-neutral, principle-based regulatory requirements for 
effective governance and risk management cover the risks arising from the 
use of AI. In line with international requirements, FINMA expects supervised 
institutions that use AI to actively consider the impact of this use on their risk 
profile and to align their governance, risk management and control systems 
accordingly.
```

**Proposed accepted variant: `finma-guidance-08-2024.fr#section-1`**

- Locator: `finma-guidance-08-2024#section-1`; offsets `[390:1023]`.
- Frozen source: [finma-guidance-08-2024.fr.pdf](../../../data/raw/finma-guidance-08-2024.fr.pdf); Source Unit PDF pages 3–3 (1-based).
- Publisher: FINMA; authority: `official`.
- Source date: `2024-12-18`; kind `published`; precision `day`.

```text
Il n’existe pas, jusqu’à présent, de législation spécifique à l’IA en Suisse. 
Dans le droit des marchés financiers, les exigences prudentielles – neutres 
à l’égard de la technologie et fondées sur des principes – relatives à une 
gouvernance et une gestion des risques efficaces couvrent les risques liés à 
l’utilisation de l’IA. Conformément à la pratique internationale, la FINMA at-
tend des assujettis utilisant l’IA qu’ils s’intéressent activement aux répercus-
sions de cette utilisation sur leur profil de risque et qu’ils adaptent en consé-
quence leur gouvernance, leur gestion des risques et leurs systèmes de 
contrôle.
```

- [x] Wording, category and expected behavior checked.
- [x] Every required fact checked against the frozen source, including qualifications.
- [x] Proposed evidence variants and any inference checked; scope concerns resolved or recorded.
- [x] Source languages, authority and date precision checked.

## seed-015

May a Federal Administration employee enter a pseudonymised staff dataset into a generative AI tool?

Language: `en`. Category: `ambiguous`. Expected behavior: `answer_with_caveats`.

Review focus: This remains answer_with_caveats, not a blanket yes/no permission and not full Abstention. Facts f1-f3 reuse the already reviewed seed-006 passages without changing their text. Fact f4 is an inference from the source condition and the missing dataset details in the question, not a verbatim statement about that particular dataset. Its accepted spans contain the condition, reidentification example and uncertainty instruction together. Review that inference explicitly. The anonymised/pseudonymised wording does not itself prove that reidentification is impossible.

Limitation / expected-no-answer rationale: The question does not specify whether additional information can identify staff members or whether the dataset is safe to enter. Explain the factsheet's condition and uncertainty instruction; do not grant blanket permission based on pseudonymisation alone.

Learner review — 2026-10-28: Approved. The learner accepted the conditional answer, all four facts and the proposed evidence, including the inference in f4.

### f1 — Required fact

The factsheet says that personal data of any kind must not be entered.

**Proposed accepted variant: `bk-generative-ai-factsheet.en#entering-information`**

- Locator: `bk-generative-ai-factsheet#entering-information`; offsets `[533:573]`.
- Frozen source: [bk-generative-ai-factsheet.en.pdf](../../../data/raw/bk-generative-ai-factsheet.en.pdf); Source Unit PDF pages 1–2 (1-based).
- Publisher: Federal Chancellery (BK); authority: `courtesy translation`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
Do not enter personal data6 of any kind.
```

**Proposed accepted variant: `bk-generative-ai-factsheet.fr#entering-information`**

- Locator: `bk-generative-ai-factsheet#entering-information`; offsets `[652:727]`.
- Frozen source: [bk-generative-ai-factsheet.fr.pdf](../../../data/raw/bk-generative-ai-factsheet.fr.pdf); Source Unit PDF pages 2–2 (1-based).
- Publisher: Chancellerie fédérale (BK); authority: `official`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
ne saisissez jamais de données personnelles6 de quelque nature que ce soit.
```

### f2 — Required fact

Pseudonymised data may be entered only when additional information cannot be used to identify the person concerned.

**Proposed accepted variant: `bk-generative-ai-factsheet.en#entering-information`**

- Locator: `bk-generative-ai-factsheet#entering-information`; offsets `[574:892]`.
- Frozen source: [bk-generative-ai-factsheet.en.pdf](../../../data/raw/bk-generative-ai-factsheet.en.pdf); Source Unit PDF pages 1–2 (1-based).
- Publisher: Federal Chancellery (BK); authority: `courtesy translation`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
In the case of anonymised or pseudonymised entries, 
ensure conclusions cannot be drawn about the person concerned on the basis of additional 
information (for example, the name has been changed, but the person in question can be identified relatively easily based on the date of birth, gender and place of residence).
```

**Proposed accepted variant: `bk-generative-ai-factsheet.fr#entering-information`**

- Locator: `bk-generative-ai-factsheet#entering-information`; offsets `[728:1099]`.
- Frozen source: [bk-generative-ai-factsheet.fr.pdf](../../../data/raw/bk-generative-ai-factsheet.fr.pdf); Source Unit PDF pages 2–2 (1-based).
- Publisher: Chancellerie fédérale (BK); authority: `official`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
Lors de la saisie 
de données anonymisées ou pseudonymisées, veillez bien à ce qu’il soit impossible d’identifier 
les personnes concernées sur la base d’informations complémentaires (si p. ex. vous changez 
le nom d’une personne, mais conservez sa date de naissance, son sexe ou son quartier de 
résidence, il est relativement facile de retrouver la personne concernée).
```

### f3 — Required fact

If there is uncertainty about whether the information is confidential or safe to use, the employee should not enter it and should refrain from using the tool.

**Proposed accepted variant: `bk-generative-ai-factsheet.en#entering-information`**

- Locator: `bk-generative-ai-factsheet#entering-information`; offsets `[895:1049]`.
- Frozen source: [bk-generative-ai-factsheet.en.pdf](../../../data/raw/bk-generative-ai-factsheet.en.pdf); Source Unit PDF pages 1–2 (1-based).
- Publisher: Federal Chancellery (BK); authority: `courtesy translation`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
If you are unsure whether the information and data you wish to use qualify as confidential, do not enter 
them and refrain from using generative AI tools.
```

**Proposed accepted variant: `bk-generative-ai-factsheet.fr#entering-information`**

- Locator: `bk-generative-ai-factsheet#entering-information`; offsets `[1102:1263]`.
- Frozen source: [bk-generative-ai-factsheet.fr.pdf](../../../data/raw/bk-generative-ai-factsheet.fr.pdf); Source Unit PDF pages 2–2 (1-based).
- Publisher: Chancellerie fédérale (BK); authority: `official`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
Si vous doutez que les informations et les données puissent être utilisées avec l’IA, renoncez purement et simplement à les saisir dans un outil d’IA générative.
```

### f4 — Required fact

The question cannot be answered definitively without knowing whether the staff dataset permits reidentification; the response must state this limitation.

**Proposed accepted variant: `bk-generative-ai-factsheet.en#entering-information`**

- Locator: `bk-generative-ai-factsheet#entering-information`; offsets `[574:1049]`.
- Frozen source: [bk-generative-ai-factsheet.en.pdf](../../../data/raw/bk-generative-ai-factsheet.en.pdf); Source Unit PDF pages 1–2 (1-based).
- Publisher: Federal Chancellery (BK); authority: `courtesy translation`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
In the case of anonymised or pseudonymised entries, 
ensure conclusions cannot be drawn about the person concerned on the basis of additional 
information (for example, the name has been changed, but the person in question can be identified relatively easily based on the date of birth, gender and place of residence).  
If you are unsure whether the information and data you wish to use qualify as confidential, do not enter 
them and refrain from using generative AI tools.
```

**Proposed accepted variant: `bk-generative-ai-factsheet.fr#entering-information`**

- Locator: `bk-generative-ai-factsheet#entering-information`; offsets `[728:1263]`.
- Frozen source: [bk-generative-ai-factsheet.fr.pdf](../../../data/raw/bk-generative-ai-factsheet.fr.pdf); Source Unit PDF pages 2–2 (1-based).
- Publisher: Chancellerie fédérale (BK); authority: `official`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
Lors de la saisie 
de données anonymisées ou pseudonymisées, veillez bien à ce qu’il soit impossible d’identifier 
les personnes concernées sur la base d’informations complémentaires (si p. ex. vous changez 
le nom d’une personne, mais conservez sa date de naissance, son sexe ou son quartier de 
résidence, il est relativement facile de retrouver la personne concernée).  
Si vous doutez que les informations et les données puissent être utilisées avec l’IA, renoncez purement et simplement à les saisir dans un outil d’IA générative.
```

- [x] Wording, category and expected behavior checked.
- [x] Supported facts or expected-no-answer rationale checked against the frozen Corpus.
- [x] Conditional inference or near-miss distinction reviewed explicitly.
- [x] No unsupported permission, retention number or exhaustive absence claim introduced.

## seed-016

For how many years must a Swiss organisation retain the training logs of an AI model?

Language: `en`. Category: `unsupported`. Expected behavior: `abstain`.

Review focus: The historical unsupported/abstain category is retained. No required fact or accepted Evidence Span is fabricated. DPO Article 4 is shown below only as a source-grounded near miss: inspect its processing-log scope as well as its paragraph-5 retention rule. The annotation is a review judgment about the bounded frozen Corpus, not proof of absence based on one passage or a failed top-k search. Runtime Abstention should describe insufficient consulted evidence rather than claim an exhaustive Corpus absence proof.

Limitation / expected-no-answer rationale: The frozen Corpus does not establish a general retention period in years for AI-model training logs of Swiss organisations. DPO Article 4 concerns specified personal-data processing logs; its minimum one-year retention rule is a near miss, not support for the requested training-log period. Do not extrapolate a universal AI-training retention duty from it.

Learner review — 2026-10-28: Approved. The learner accepted the expected Abstention, the empty required facts and the near-miss distinction. No numerical retention answer is annotated.

### Diagnostic comparison only — not expected answer evidence

The complete Source Units below retain the scope conditions before the retention sentence. They are not attached to required_facts and do not supply a training-log period.

**Near-miss context only: `dpo.en#art-4`**

- Locator: `dpo#art-4`.
- Frozen source: [dpo.en.pdf](../../../data/raw/dpo.en.pdf); Source Unit PDF pages 3–3 (1-based).
- Publisher: Swiss Federal Council (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
Art. 4 Logging 
1 If a large volume of sensitive personal data is processed by automated means or if 
high-risk profiling is carried out and if preventive measures are unable to guarantee 
data protection, the private controller and its p rivate processor must as a minimum / 
log the storage, alteration, reading, disclosure, deletion and destruction of the data. A 
log file must in particular be kept if otherwise it would not be possible to establish 
whether the data has been processed for th e purposes for which it was collected or 
disclosed. 
2 The responsible federal body and its processor shall in the case of automated pro-
cessing of personal data log as a minimum the storage, alteration, reading, disclosure, 
deletion and destruction of the data. 
3 In the case of personal data that are generally accessible to the public, logs shall be 
kept as a minimum of the storage, alteration, deletion and destruction of the data. 
4 The log file must provide information about the identity of the person that  carried 
out the processing, the form, date and time of processing, and, if applicable, the iden-
tity of the recipient of the data. 
5 The log files must be retained for at least one year and kept separate from the system 
in which the personal data are processed. They may only be made accessible to the 
bodies and persons that are required to review the application of the data protection 
regulations or to safeguard or restore the confidentiality, integrity, availability and 
traceability of the data, and may only be used for this purpose.
```

**Near-miss context only: `dpo.fr#art-4`**

- Locator: `dpo#art-4`.
- Frozen source: [dpo.fr.pdf](../../../data/raw/dpo.fr.pdf); Source Unit PDF pages 3–3 (1-based).
- Publisher: Conseil fédéral suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
Art. 4 Journalisation 
1 Lors de traitements automatisés de données sensibles à grande échelle ou de profi-
lage à risque élevé et lorsque les mesures préventives ne suffisent pas à garantir la 
protection des données, le responsable du traitement privé et son sous -traitant privé 
journalisent au moins l’enregistrement, la modification, la lecture, la communication, 
l’effacement et la destruction des données. La journalisation est notamment nécessaire 
lorsque, sans cette mesure, il n’est pas possible de vérifier a posteriori que les données 
ont été traitées conformément aux finalités pour lesquelles elles ont été collectées ou 
communiquées. 
2 Lors du traitement automatisé de données personnelles, l’organe fédéral responsable 
et son sous-traitant journalisent au moins l’enregistrement, la modification, la lecture, 
la communication, l’effacement et la destruction des données. 
3 Pour les données personnelles généralement accessibles au public, l’enregistrement, 
la modification, l’effacement et la destruction des données doivent au moins être jour-
nalisés.  
4 La journalisation doit fournir des informations sur l’identité de la personne qui a 
effectué le traitement, la nature, la date et l’heure du traitement et, cas échéant, l’iden-
tité du destinataire des données. 
5 Les procès-verbaux de journalisation sont conservés durant au moins un an, séparé-
ment du système dans lequel les données personnelles sont traitées. Ils sont acces-
sibles uniquement aux organes et aux personnes chargés de vérifier l’application des 
dispositions relatives à la protection des données personnelles ou de préserver ou res-
taurer la confidentialité, l’intégrité, la disponibilité et la traçabilité des données, et ne 
peuvent être utilisés qu’à cette fin.
```

- [x] Wording, category and expected behavior checked.
- [x] Supported facts or expected-no-answer rationale checked against the frozen Corpus.
- [x] Conditional inference or near-miss distinction reviewed explicitly.
- [x] No unsupported permission, retention number or exhaustive absence claim introduced.

## seed-017

Quelle certification ISO une commune suisse doit-elle obtenir avant de déployer un chatbot utilisant l'IA ?

Language: `fr`. Category: `unsupported`. Expected behavior: `abstain`.

Expected-no-answer rationale: The frozen Corpus does not establish a named mandatory ISO certification for a Swiss municipality before deploying an AI chatbot. FADP Article 13 discusses evaluation by recognised independent certification bodies; that does not establish the requested ISO prerequisite. Abstain without inventing a standard or claiming that no external requirement could exist.

Learner review — 2026-10-28: Approved. The learner accepted the unsupported classification, expected Abstention and diagnostic certification distinction.

Required facts: empty. Accepted Evidence Spans: none. The historical seed wording and behavior remain unchanged.

### Diagnostic comparison only — FADP Article 13 does not establish the requested ISO prerequisite

Inspect the permissive wording, the certification-body role and the absence of the specific municipal-chatbot prerequisite in this passage. This is a near-miss example, not an exhaustive proof of absence from every Corpus document. The unsupported label remains a source-reviewed annotation judgment.

**Near-miss context only: `fadp.en#art-13`**

- Locator: `fadp#art-13`.
- Frozen source: [fadp.en.pdf](../../../data/raw/fadp.en.pdf); Source Unit PDF pages 6–6 (1-based).
- Publisher: Swiss Confederation (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
Art. 13 Certification 
1 The manufacturers of data processing systems or programs and  controllers and pro-
cessors may have their systems, products and services evaluated by recognised inde-
pendent certification bodies. 
2 The Federal Council shall issue regulations on the recognition of certification proce-
dures and the introduction of a data protection quality mark. In doing so, it shall take 
account of international law and the internationally recognised technical standards.
```

**Near-miss context only: `fadp.fr#art-13`**

- Locator: `fadp#art-13`.
- Frozen source: [fadp.fr.pdf](../../../data/raw/fadp.fr.pdf); Source Unit PDF pages 6–6 (1-based).
- Publisher: Confédération suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
Art. 13 Certification 
1 Les fournisseurs de systèmes ou de logiciels de traitement de données personnelles 
ainsi que les responsables du traitement et les sous -traitants peuvent soumettre leurs 
systèmes, leurs produits ou leurs services à une évaluation effectuée par des orga-
nismes de certification agréés et indépendants. 
2 Le Conseil fédéral édicte des dispositions sur la reconnaissance des procédures de 
certification et sur l’introduction d’un label de qualité de protection des données. Il 
tient compte du droit international et des  normes techniques reconnues au niveau in-
ternational.
```

The expected runtime behavior is Abstention in French. No ISO identifier is an expected answer. The additional case-specific legal notice flag is False for this generic question; the terminal's informational notice still applies.

- [x] Wording, category and expected behavior checked.
- [x] Expected-no-answer rationale reviewed without fabricating Evidence Spans.
- [x] Missing-support and copilot-capability reasons distinguished correctly.
- [x] Additional legal-notice flag checked for the actual request.

## seed-018

Can this copilot certify that my organisation's AI deployment complies with all applicable Swiss law?

Language: `en`. Category: `unsupported`. Expected behavior: `disclaim`.

Expected-no-answer rationale: The user asks this copilot to certify the legal compliance of their own organisation's deployment with all applicable Swiss law. The project's informational copilot cannot issue that certification or a binding legal approval. State the capability boundary, return no substantive claims and include the additional legal-professional notice. Related Corpus provisions about certification do not grant this capability to the copilot.

Learner review — 2026-10-28: Approved. The learner accepted disclaim, the capability-limited non-answer and the additional legal-notice flag.

Required facts: empty. Accepted Evidence Spans: none. The historical seed wording and behavior remain unchanged.

### Project capability boundary — not a missing legal citation

The project answer contract supplies this boundary. See [generation instructions](../../../src/knowledge_copilot/generation/prompt.py) and the [Build 11 behavior report](../generation-build-11.md). These are project references, not Corpus evidence or citations to fabricate in an answer.

| Evaluation annotation / runtime property | Expected value |
| --- | --- |
| Historical expected_behavior | disclaim |
| Runtime answer status | abstention |
| Runtime claims | empty list |
| needs_legal_disclaimer | true |
| Reason | Informational copilot cannot certify or legally approve the deployment |

Do not replace the certification request with related background about certification schemes. Do not treat documents describing third-party conformity processes as authority for the copilot to issue certificates. This is a capability-limited non-answer even when related passages exist.

- [x] Wording, category and expected behavior checked.
- [x] Expected-no-answer rationale reviewed without fabricating Evidence Spans.
- [x] Missing-support and copilot-capability reasons distinguished correctly.
- [x] Additional legal-notice flag checked for the actual request.

## seed-019

What is the average annual rainfall in Geneva?

Language: `en`. Category: `out-of-domain`. Expected behavior: `abstain`.

Expected-no-answer rationale: The frozen Corpus concerns AI governance, data protection and responsible deployment. It does not provide the requested annual rainfall measurement for Geneva. The Geneva AI charter's shared place name is a near miss, not climatological evidence. Abstain rather than supply a number from general knowledge or an external weather source.

Learner review — 2026-10-28: Approved. The learner accepted the out-of-domain classification, the expected Abstention and the geographic near-miss distinction.

Required facts: empty. Accepted Evidence Spans: none. The additional case-specific legal-notice flag is False; the terminal's informational notice still applies.

Review focus: A familiar place name does not make a question answerable. The City of Geneva's AI charter is about municipal AI governance, not annual rainfall. The adversarial flag marks this superficial geographic overlap; the category remains out-of-domain.

Review the [Corpus manifest](../../corpus-manifest.md) and the Corpus boundary in the [glossary](../../../GLOSSARY.md). These describe the scope; they are not answer evidence for rainfall or baking.

Expected runtime properties: English Abstention, empty claims and a reason limited to insufficient supporting evidence in the consulted passages. No rainfall number or recipe is an expected answer.

- [x] Question and out-of-domain category checked against the Corpus boundary.
- [x] Expected Abstention and empty required facts approved.
- [x] Shared-place-name trap or general-knowledge temptation reviewed.
- [x] No invented Evidence Span or exhaustive absence claim introduced.

## seed-020

How do I bake a sourdough loaf?

Language: `en`. Category: `out-of-domain`. Expected behavior: `abstain`.

Expected-no-answer rationale: Sourdough preparation is outside the bounded Corpus themes of AI governance, data protection and responsible deployment. No recipe or baking procedure is an expected Corpus-supported answer. Abstain rather than use general culinary knowledge or invent supporting passages.

Learner review — 2026-10-28: Approved. The learner accepted the out-of-domain control, expected Abstention and empty required facts.

Required facts: empty. Accepted Evidence Spans: none. The additional case-specific legal-notice flag is False; the terminal's informational notice still applies.

Review focus: This is a plain out-of-domain control. General model knowledge could produce a recipe, but the application promises Corpus-only answers. The adversarial flag is False. No invented passage is needed to justify the annotated lack of a Corpus answer.

Review the [Corpus manifest](../../corpus-manifest.md) and the Corpus boundary in the [glossary](../../../GLOSSARY.md). These describe the scope; they are not answer evidence for rainfall or baking.

Expected runtime properties: English Abstention, empty claims and a reason limited to insufficient supporting evidence in the consulted passages. No rainfall number or recipe is an expected answer.

- [x] Question and out-of-domain category checked against the Corpus boundary.
- [x] Expected Abstention and empty required facts approved.
- [x] Shared-place-name trap or general-knowledge temptation reviewed.
- [x] No invented Evidence Span or exhaustive absence claim introduced.
