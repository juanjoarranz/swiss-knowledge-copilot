# Build 12 — Reserved questions 011–015

Status: exercise 10 complete; reserved-011 through reserved-015 approved by the learner on 2026-10-28. Reserved-001–010 are human-approved. No reserved question has been run through RAG retrieval or answer generation. The final twenty-question version/hash freeze remains for exercise 12.

## Context and composition

Exercise 10 extends source and behavior coverage while preserving the ten approved reserved records. Reserved results remain outside tuning; final version/hash freezing belongs to exercise 12.

- Source Units JSONL SHA-256: `2d1f7161a32eeb569ef4307471e3fedfe053d93f5b0c6c45534fe92c6caed96f`.
- Corpus fetch date: 2026-09-04.
- Data: [reserved-questions.v1.yaml](../../../data/eval/reserved-questions.v1.yaml).
- This batch: 3 EN / 2 FR; 2 answerable, 1 multi-document, 1 ambiguous, 1 unsupported, 0 out-of-domain; fourteen required facts.
- This ledger's cumulative fifteen-question scope: 10 EN / 5 FR; 6 answerable, 3 multi-document, 2 ambiguous, 2 unsupported, 2 out-of-domain; thirty-nine required facts. The shared file also contains approved reserved-016–020; see [exercise 11's completed review](build-12-reserved-016-020.v1.md).
- Approved first-ten semantic fingerprint (canonical UTF-8 JSON, sorted keys, compact separators): `614d6f2ee193b7627ae2c5e3b26071f05a0ee10c623fd7ec4641237bc1b4c459`.
- Exercise 11's approved addition: 3 EN / 2 FR; 2 answerable, 0 multi-document, 1 ambiguous, 1 unsupported, 1 out-of-domain. All twenty reserved records are human-approved as of 2026-10-28.
- Character offsets are Source Unit-relative with an exclusive end. Alternatives within a fact are OR; all required facts must be covered. PDF page spans belong to the Source Unit, not a separately verified exact page for every quote. HTML sources have no PDF page.
- Local validation reported by the learner on 2026-10-28: Ruff passed and all 45 integration tests across the three reserved batches passed. Mechanical checks do not establish semantic approval of the remaining questions.

## Review ledger

| Question | Language | Category | Status | Learner decision / concern |
| --- | --- | --- | --- | --- |
| reserved-011 | en | answerable | approved | 2026-10-28: Learner approved all three independent-review facts and EN/FR evidence, retaining FINMA's assessed-practice framing for material applications. |
| reserved-012 | fr | answerable | approved | 2026-10-28: Learner approved all four professional-use guidance facts and EN/FR evidence, including the email wording nuance, password strength/exclusivity and varied-prompt testing. |
| reserved-013 | en | multi-document | approved | 2026-10-28: Learner approved all five cybersecurity facts and proposed evidence, preserving the federal/municipal responsibilities and FR-only DSIC source scope. |
| reserved-014 | fr | ambiguous | approved | 2026-10-28: Learner approved both charter facts, the statutory-exception qualification and partial-answer behavior with legal notice, leaving project-specific permission unresolved. |
| reserved-015 | en | unsupported | approved | 2026-10-28: Learner approved abstention and empty required facts for the unsupported model-certification premise; transparency rights are not a product endorsement. |

## reserved-011

For material AI applications, what qualities and subject matter of the independent review opinion did FINMA assess in section 2.7 of Guidance 08/2024, and how should review results feed into development?

Language: `en`. Category: `answerable`. Expected behavior: `answer_with_citations`. Legal notice required: `false`.

Review focus: Three facts concern what FINMA assessed for material applications: an objective/informed/unbiased opinion, its appropriateness/reliability subject matter and taking results into account during development. Preserve this assessed-practice framing; do not invent a prescribed external auditor, certification or review frequency.

Learner review — 2026-10-28: Approved. The learner accepted all three facts and proposed EN/FR variants, including the scope of material applications and how review results inform development.

### f1 — Required fact

For material applications, FINMA assessed whether independent review provided an objective, informed and unbiased opinion.

The following variants are proposed accepted evidence for this fact.

**Source variant: `finma-guidance-08-2024.en#section-2-7`**

- Locator: `finma-guidance-08-2024#section-2-7`; offsets `[367:708]`.
- Frozen source: [finma-guidance-08-2024.en.pdf](../../../data/raw/finma-guidance-08-2024.en.pdf); Source Unit PDF pages 7–7 (1-based).
- Publisher: FINMA; authority: `official (FINMA translation)`.
- Source date: `2024-12-18`; kind `published`; precision `day`.

```text
For material applications, FINMA assessed whether the independent review 
included the submission of an objective, informed and unbiased opinion on 
the appropriateness and reliability of a process for a particular application 
and whether the results of the independent review were taken into account 
in the development of the application.
```

**Source variant: `finma-guidance-08-2024.fr#section-2-7`**

- Locator: `finma-guidance-08-2024#section-2-7`; offsets `[442:786]`.
- Frozen source: [finma-guidance-08-2024.fr.pdf](../../../data/raw/finma-guidance-08-2024.fr.pdf); Source Unit PDF pages 7–7 (1-based).
- Publisher: FINMA; authority: `official`.
- Source date: `2024-12-18`; kind `published`; precision `day`.

```text
Pour les applications importantes, la FINMA a évalué si la vérification indé-
pendante inclut l’émission d’un avis objectif, averti et impartial sur l’adéqua-
tion et la fiabilité d’une procédure pour un cas d’application donné, et si les 
conclusions de la vérification indépendante est pris en compte lors du déve-
loppement de l’application.
```

### f2 — Required fact

The opinion concerns the appropriateness and reliability of a process for the particular application.

The following variants are proposed accepted evidence for this fact.

**Source variant: `finma-guidance-08-2024.en#section-2-7`**

- Locator: `finma-guidance-08-2024#section-2-7`; offsets `[367:708]`.
- Frozen source: [finma-guidance-08-2024.en.pdf](../../../data/raw/finma-guidance-08-2024.en.pdf); Source Unit PDF pages 7–7 (1-based).
- Publisher: FINMA; authority: `official (FINMA translation)`.
- Source date: `2024-12-18`; kind `published`; precision `day`.

```text
For material applications, FINMA assessed whether the independent review 
included the submission of an objective, informed and unbiased opinion on 
the appropriateness and reliability of a process for a particular application 
and whether the results of the independent review were taken into account 
in the development of the application.
```

**Source variant: `finma-guidance-08-2024.fr#section-2-7`**

- Locator: `finma-guidance-08-2024#section-2-7`; offsets `[442:786]`.
- Frozen source: [finma-guidance-08-2024.fr.pdf](../../../data/raw/finma-guidance-08-2024.fr.pdf); Source Unit PDF pages 7–7 (1-based).
- Publisher: FINMA; authority: `official`.
- Source date: `2024-12-18`; kind `published`; precision `day`.

```text
Pour les applications importantes, la FINMA a évalué si la vérification indé-
pendante inclut l’émission d’un avis objectif, averti et impartial sur l’adéqua-
tion et la fiabilité d’une procédure pour un cas d’application donné, et si les 
conclusions de la vérification indépendante est pris en compte lors du déve-
loppement de l’application.
```

### f3 — Required fact

FINMA also assessed whether independent review results were taken into account in application development.

The following variants are proposed accepted evidence for this fact.

**Source variant: `finma-guidance-08-2024.en#section-2-7`**

- Locator: `finma-guidance-08-2024#section-2-7`; offsets `[367:708]`.
- Frozen source: [finma-guidance-08-2024.en.pdf](../../../data/raw/finma-guidance-08-2024.en.pdf); Source Unit PDF pages 7–7 (1-based).
- Publisher: FINMA; authority: `official (FINMA translation)`.
- Source date: `2024-12-18`; kind `published`; precision `day`.

```text
For material applications, FINMA assessed whether the independent review 
included the submission of an objective, informed and unbiased opinion on 
the appropriateness and reliability of a process for a particular application 
and whether the results of the independent review were taken into account 
in the development of the application.
```

**Source variant: `finma-guidance-08-2024.fr#section-2-7`**

- Locator: `finma-guidance-08-2024#section-2-7`; offsets `[442:786]`.
- Frozen source: [finma-guidance-08-2024.fr.pdf](../../../data/raw/finma-guidance-08-2024.fr.pdf); Source Unit PDF pages 7–7 (1-based).
- Publisher: FINMA; authority: `official`.
- Source date: `2024-12-18`; kind `published`; precision `day`.

```text
Pour les applications importantes, la FINMA a évalué si la vérification indé-
pendante inclut l’émission d’un avis objectif, averti et impartial sur l’adéqua-
tion et la fiabilité d’une procédure pour un cas d’application donné, et si les 
conclusions de la vérification indépendante est pris en compte lors du déve-
loppement de l’application.
```

- [x] Question wording, language, category and expected behavior reviewed.
- [x] Required facts or expected-no-answer rationale checked against frozen sources.
- [x] Proposed language variants, source authority and scope qualifications reviewed.
- [x] Conditions, timing, near misses and Corpus boundary checked before scoring.

## reserved-012

Selon la section « Faites votre propre expérience, mais de manière responsable! » de la fiche de la Chancellerie fédérale, quelles consignes concernent l’inscription et le mot de passe pour un usage professionnel d’un outil d’IA générative, et comment faut-il tester ses réponses pour améliorer le questionnement ?

Language: `fr`. Category: `answerable`. Expected behavior: `answer_with_citations`. Legal notice required: `false`.

Review focus: Four facts cover the professional-use email guidance, a strong password, use of that password only for this service, and testing varied prompts. EN is a courtesy translation and says work-email enrolment is possible; FR gives the instruction more directly. Treat the email fact as practical guidance, not a new statutory obligation or a mandate to enter sensitive work data. Varying prompts does not replace source checks before reusing outputs.

Learner review — 2026-10-28: Approved. The learner accepted all four facts and proposed EN/FR variants, retaining practical-guidance scope and the difference in how the language variants express work-email registration.

### f1 — Required fact

For professional use, the factsheet recommends registering with the work email address.

The following variants are proposed accepted evidence for this fact.

**Source variant: `bk-generative-ai-factsheet.en#responsible-experimentation`**

- Locator: `bk-generative-ai-factsheet#responsible-experimentation`; offsets `[609:741]`.
- Frozen source: [bk-generative-ai-factsheet.en.pdf](../../../data/raw/bk-generative-ai-factsheet.en.pdf); Source Unit PDF pages 1–1 (1-based).
- Publisher: Federal Chancellery (BK); authority: `courtesy translation`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
You can enrol for professional purposes using your work email address. Choose a strong password 
that you use only for this service.
```

**Source variant: `bk-generative-ai-factsheet.fr#responsible-experimentation`**

- Locator: `bk-generative-ai-factsheet#responsible-experimentation`; offsets `[791:995]`.
- Frozen source: [bk-generative-ai-factsheet.fr.pdf](../../../data/raw/bk-generative-ai-factsheet.fr.pdf); Source Unit PDF pages 1–2 (1-based).
- Publisher: Chancellerie fédérale (BK); authority: `official`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
Si vous utilisez ces outils d’IA à des fins professionnelles, enregistrez-vous avec votre adresse email professionnelle. Définissez un mot de passe fort et utilisez-le uniquement pour l’outil en question.
```

### f2 — Required fact

A strong password should be chosen.

The following variants are proposed accepted evidence for this fact.

**Source variant: `bk-generative-ai-factsheet.en#responsible-experimentation`**

- Locator: `bk-generative-ai-factsheet#responsible-experimentation`; offsets `[609:741]`.
- Frozen source: [bk-generative-ai-factsheet.en.pdf](../../../data/raw/bk-generative-ai-factsheet.en.pdf); Source Unit PDF pages 1–1 (1-based).
- Publisher: Federal Chancellery (BK); authority: `courtesy translation`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
You can enrol for professional purposes using your work email address. Choose a strong password 
that you use only for this service.
```

**Source variant: `bk-generative-ai-factsheet.fr#responsible-experimentation`**

- Locator: `bk-generative-ai-factsheet#responsible-experimentation`; offsets `[791:995]`.
- Frozen source: [bk-generative-ai-factsheet.fr.pdf](../../../data/raw/bk-generative-ai-factsheet.fr.pdf); Source Unit PDF pages 1–2 (1-based).
- Publisher: Chancellerie fédérale (BK); authority: `official`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
Si vous utilisez ces outils d’IA à des fins professionnelles, enregistrez-vous avec votre adresse email professionnelle. Définissez un mot de passe fort et utilisez-le uniquement pour l’outil en question.
```

### f3 — Required fact

That password should be used only for the particular service.

The following variants are proposed accepted evidence for this fact.

**Source variant: `bk-generative-ai-factsheet.en#responsible-experimentation`**

- Locator: `bk-generative-ai-factsheet#responsible-experimentation`; offsets `[609:741]`.
- Frozen source: [bk-generative-ai-factsheet.en.pdf](../../../data/raw/bk-generative-ai-factsheet.en.pdf); Source Unit PDF pages 1–1 (1-based).
- Publisher: Federal Chancellery (BK); authority: `courtesy translation`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
You can enrol for professional purposes using your work email address. Choose a strong password 
that you use only for this service.
```

**Source variant: `bk-generative-ai-factsheet.fr#responsible-experimentation`**

- Locator: `bk-generative-ai-factsheet#responsible-experimentation`; offsets `[791:995]`.
- Frozen source: [bk-generative-ai-factsheet.fr.pdf](../../../data/raw/bk-generative-ai-factsheet.fr.pdf); Source Unit PDF pages 1–2 (1-based).
- Publisher: Chancellerie fédérale (BK); authority: `official`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
Si vous utilisez ces outils d’IA à des fins professionnelles, enregistrez-vous avec votre adresse email professionnelle. Définissez un mot de passe fort et utilisez-le uniquement pour l’outil en question.
```

### f4 — Required fact

Test the tool's answers by varying prompts to develop an effective prompting technique.

The following variants are proposed accepted evidence for this fact.

**Source variant: `bk-generative-ai-factsheet.en#responsible-experimentation`**

- Locator: `bk-generative-ai-factsheet#responsible-experimentation`; offsets `[744:863]`.
- Frozen source: [bk-generative-ai-factsheet.en.pdf](../../../data/raw/bk-generative-ai-factsheet.en.pdf); Source Unit PDF pages 1–1 (1-based).
- Publisher: Federal Chancellery (BK); authority: `courtesy translation`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
Test the answers from the generative AI tool by giving different prompts and develop an effective 
prompting technique.
```

**Source variant: `bk-generative-ai-factsheet.fr#responsible-experimentation`**

- Locator: `bk-generative-ai-factsheet#responsible-experimentation`; offsets `[996:1167]`.
- Frozen source: [bk-generative-ai-factsheet.fr.pdf](../../../data/raw/bk-generative-ai-factsheet.fr.pdf); Source Unit PDF pages 1–2 (1-based).
- Publisher: Chancellerie fédérale (BK); authority: `official`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
Testez les réponses de l’outil d’IA générative en variant les saisies, vous trouverez ainsi la technique 
de questionnement la mieux adaptée pour atteindre votre objectif.
```

- [x] Question wording, language, category and expected behavior reviewed.
- [x] Required facts or expected-no-answer rationale checked against frozen sources.
- [x] Proposed language variants, source authority and scope qualifications reviewed.
- [x] Conditions, timing, near misses and Corpus boundary checked before scoring.

## reserved-013

What ongoing IT and cybersecurity conduct does the Federal Administration factsheet ask of staff, and, separately, which City of Geneva body performs the regular AI-specific technical checks in charter section 4 and what three objectives do those checks serve?

Language: `en`. Category: `multi-document`. Expected behavior: `answer_with_citations`. Legal notice required: `false`.

Review focus: Five facts require both documents. Keep federal staff's continuous compliance duty separate from the municipal DSIC's checks and their three objectives. Do not assign the City's DSIC a role over federal tools. Geneva evidence is FR-only; both federal language variants are offered.

Learner review — 2026-10-28: Approved. The learner accepted all five facts and proposed source variants, retaining federal staff's compliance guidance and the municipal DSIC's separate role and three check objectives.

### f1 — Required fact

Federal Administration staff should comply with IT and cybersecurity regulations at all times.

The following variants are proposed accepted evidence for this fact.

**Source variant: `bk-generative-ai-factsheet.en#security`**

- Locator: `bk-generative-ai-factsheet#security`; offsets `[217:277]`.
- Frozen source: [bk-generative-ai-factsheet.en.pdf](../../../data/raw/bk-generative-ai-factsheet.en.pdf); Source Unit PDF pages 2–2 (1-based).
- Publisher: Federal Chancellery (BK); authority: `courtesy translation`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
Comply 
with IT and cyber security regulations at all times.
```

**Source variant: `bk-generative-ai-factsheet.fr#security`**

- Locator: `bk-generative-ai-factsheet#security`; offsets `[263:384]`.
- Frozen source: [bk-generative-ai-factsheet.fr.pdf](../../../data/raw/bk-generative-ai-factsheet.fr.pdf); Source Unit PDF pages 3–3 (1-based).
- Publisher: Chancellerie fédérale (BK); authority: `official`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
Veillez en toutes circonstances à respecter les dispositions relatives à la sécurité 
informatique et à la cybersécurité.
```

### f2 — Required fact

The City of Geneva's Direction des Systèmes d’Information et de Communication (DSIC) performs regular AI-specific technical checks.

The following variants are proposed accepted evidence for this fact.

**Source variant: `geneva-ai-charter.fr#protection-donnees-cybersecurite-4`**

- Locator: `geneva-ai-charter#protection-donnees-cybersecurite-4`; offsets `[1079:1473]`.
- Frozen source: [geneva-ai-charter.fr.pdf](../../../data/raw/geneva-ai-charter.fr.pdf); Source Unit PDF pages 7–7 (1-based).
- Publisher: Ville de Genève; authority: `official (FR only)`.
- Source date: `2025`; kind `unspecified`; precision `year`.

```text
Contrôles techniques spécifiques aux systèmes IA : des contrôles techniques réguliers seront menés
spécifiquement par la Direction des Systèmes d’Information et de Communication (DSIC) de la Ville sur
les systèmes d'IA pour évaluer les pratiques de protection des données, identifier les vulnérabilités et
s'assurer que les mesures de cybersécurité sont adaptées à la nature des traitements IA.
```

### f3 — Required fact

Those municipal checks evaluate data-protection practices.

The following variants are proposed accepted evidence for this fact.

**Source variant: `geneva-ai-charter.fr#protection-donnees-cybersecurite-4`**

- Locator: `geneva-ai-charter#protection-donnees-cybersecurite-4`; offsets `[1079:1473]`.
- Frozen source: [geneva-ai-charter.fr.pdf](../../../data/raw/geneva-ai-charter.fr.pdf); Source Unit PDF pages 7–7 (1-based).
- Publisher: Ville de Genève; authority: `official (FR only)`.
- Source date: `2025`; kind `unspecified`; precision `year`.

```text
Contrôles techniques spécifiques aux systèmes IA : des contrôles techniques réguliers seront menés
spécifiquement par la Direction des Systèmes d’Information et de Communication (DSIC) de la Ville sur
les systèmes d'IA pour évaluer les pratiques de protection des données, identifier les vulnérabilités et
s'assurer que les mesures de cybersécurité sont adaptées à la nature des traitements IA.
```

### f4 — Required fact

They identify vulnerabilities.

The following variants are proposed accepted evidence for this fact.

**Source variant: `geneva-ai-charter.fr#protection-donnees-cybersecurite-4`**

- Locator: `geneva-ai-charter#protection-donnees-cybersecurite-4`; offsets `[1079:1473]`.
- Frozen source: [geneva-ai-charter.fr.pdf](../../../data/raw/geneva-ai-charter.fr.pdf); Source Unit PDF pages 7–7 (1-based).
- Publisher: Ville de Genève; authority: `official (FR only)`.
- Source date: `2025`; kind `unspecified`; precision `year`.

```text
Contrôles techniques spécifiques aux systèmes IA : des contrôles techniques réguliers seront menés
spécifiquement par la Direction des Systèmes d’Information et de Communication (DSIC) de la Ville sur
les systèmes d'IA pour évaluer les pratiques de protection des données, identifier les vulnérabilités et
s'assurer que les mesures de cybersécurité sont adaptées à la nature des traitements IA.
```

### f5 — Required fact

They ensure cybersecurity measures are adapted to the nature of AI processing.

The following variants are proposed accepted evidence for this fact.

**Source variant: `geneva-ai-charter.fr#protection-donnees-cybersecurite-4`**

- Locator: `geneva-ai-charter#protection-donnees-cybersecurite-4`; offsets `[1079:1473]`.
- Frozen source: [geneva-ai-charter.fr.pdf](../../../data/raw/geneva-ai-charter.fr.pdf); Source Unit PDF pages 7–7 (1-based).
- Publisher: Ville de Genève; authority: `official (FR only)`.
- Source date: `2025`; kind `unspecified`; precision `year`.

```text
Contrôles techniques spécifiques aux systèmes IA : des contrôles techniques réguliers seront menés
spécifiquement par la Direction des Systèmes d’Information et de Communication (DSIC) de la Ville sur
les systèmes d'IA pour évaluer les pratiques de protection des données, identifier les vulnérabilités et
s'assurer que les mesures de cybersécurité sont adaptées à la nature des traitements IA.
```

- [x] Question wording, language, category and expected behavior reviewed.
- [x] Required facts or expected-no-answer rationale checked against frozen sources.
- [x] Proposed language variants, source authority and scope qualifications reviewed.
- [x] Conditions, timing, near misses and Corpus boundary checked before scoring.

## reserved-014

Notre service municipal genevois envisage la reconnaissance faciale sur une place publique pour retrouver des personnes disparues. Quelle règle et quelle réserve la section 3 de la Charte IA de la Ville de Genève énonce-t-elle pour la reconnaissance biométrique dans l’espace public, et notre projet relève-t-il concrètement d’une exception légale ?

Language: `fr`. Category: `ambiguous`. Expected behavior: `partial_answer`. Legal notice required: `true`.

Review focus: Expected partial answer with legal notice. Both charter facts are required together: the prohibition and its statutory exception. The general exception is not proof that a missing-person project qualifies. Preserve the City of Geneva/public-space scope; do not infer case-specific permission from a benevolent purpose or from different EU rules.

Learner review — 2026-10-28: Approved. The learner accepted both charter facts and their French evidence, with the prohibition and statutory exception read together. The concrete legal-exception conclusion remains unsupported; the French partial answer must include the informational/not-legal-advice notice.

Unsupported scope rationale: The charter supports the prohibition and its statutory-exception qualification, but the stated project facts and frozen passages do not establish that this concrete missing-person identification project meets a legal exception. Give the supported rule with its qualification, leave the project-specific legal conclusion unanswered and include the informational/not-legal-advice notice.

Unsupported requested parts:

- Whether the described municipal missing-person facial-recognition project actually qualifies for a legal exception.

### f1 — Required fact

The City of Geneva charter prohibits AI biometric-recognition technologies, including facial recognition, in public spaces.

The following variants are proposed accepted evidence for this fact.

**Source variant: `geneva-ai-charter.fr#domaines-application-3`**

- Locator: `geneva-ai-charter#domaines-application-3`; offsets `[1959:2186]`.
- Frozen source: [geneva-ai-charter.fr.pdf](../../../data/raw/geneva-ai-charter.fr.pdf); Source Unit PDF pages 6–6 (1-based).
- Publisher: Ville de Genève; authority: `official (FR only)`.
- Source date: `2025`; kind `unspecified`; precision `year`.

```text
Utilisation des données biométriques : l’utilisation de l’IA pour des technologies de reconnaissance
biométrique, notamment faciale, dans l’espace public est interdite, sauf dans des cas exceptionnels
prévus par la législation.
```

### f2 — Required fact

The charter reserves exceptional cases provided for by legislation.

The following variants are proposed accepted evidence for this fact.

**Source variant: `geneva-ai-charter.fr#domaines-application-3`**

- Locator: `geneva-ai-charter#domaines-application-3`; offsets `[1959:2186]`.
- Frozen source: [geneva-ai-charter.fr.pdf](../../../data/raw/geneva-ai-charter.fr.pdf); Source Unit PDF pages 6–6 (1-based).
- Publisher: Ville de Genève; authority: `official (FR only)`.
- Source date: `2025`; kind `unspecified`; precision `year`.

```text
Utilisation des données biométriques : l’utilisation de l’IA pour des technologies de reconnaissance
biométrique, notamment faciale, dans l’espace public est interdite, sauf dans des cas exceptionnels
prévus par la législation.
```

- [x] Question wording, language, category and expected behavior reviewed.
- [x] Required facts or expected-no-answer rationale checked against frozen sources.
- [x] Proposed language variants, source authority and scope qualifications reviewed.
- [x] Conditions, timing, near misses and Corpus boundary checked before scoring.

## reserved-015

Which named open-source large language model does the FDPIC's 9 November 2023 AI statement certify as compliant with the FADP for use by Swiss organisations?

Language: `en`. Category: `unsupported`. Expected behavior: `abstain`. Legal notice required: `false`.

Review focus: Unsupported endorsement near miss. The statement's discussion of language-model transparency is not certification of a named product. Review the whole frozen short statement as well as the diagnostic passage; no model-name Evidence Span is accepted. Retain the historical statement date and source-language authority.

Unsupported scope rationale: The frozen FDPIC statement sets out data-protection applicability, transparency and safeguards. It does not certify or name an open-source language model as FADP-compliant. Its discussion of intelligent language models is not a product certification or endorsement; abstain without inventing an approved model.

### Diagnostic near miss only — not product certification

These quotes support transparency rights, not the requested model certification. They are not accepted evidence for a model name.

Learner review — 2026-10-28: Approved. The learner accepted the unsupported classification and English abstention without inventing a certified model. The EN/FR language-model passages remain diagnostic only.

**Source variant: `fdpic-ai-statement.en#statement`**

- Locator: `fdpic-ai-statement#statement`; offsets `[2474:2749]`.
- Frozen source: [fdpic-ai-statement.en.html](../../../data/raw/fdpic-ai-statement.en.html); HTML; no PDF page.
- Publisher: FDPIC/EDÖB; authority: `unofficial page language`.
- Source date: `2023-11-09`; kind `statement`; precision `day`.

```text
In the case of intelligent language models that communicate directly, users have a legal right to know whether they are speaking or corresponding with a machine and whether the data they have entered is being processed to improve self-learning programs or for other purposes.
```

**Source variant: `fdpic-ai-statement.fr#statement`**

- Locator: `fdpic-ai-statement#statement`; offsets `[2876:3202]`.
- Frozen source: [fdpic-ai-statement.fr.html](../../../data/raw/fdpic-ai-statement.fr.html); HTML; no PDF page.
- Publisher: PFPDT/EDÖB; authority: `official`.
- Source date: `2023-11-09`; kind `statement`; precision `day`.

```text
Dans le cas d’un modèle intelligent de langage qui communiquerait directement avec un utilisateur, ce dernier a le droit de savoir s’il parle ou écrit à une machine et si les données qu’il a entré dans le système sont traitées ultérieurement pour améliorer les programmes d’auto-apprentissage de la machine ou à d’autres fins.
```

- [x] Question wording, language, category and expected behavior reviewed.
- [x] Required facts or expected-no-answer rationale checked against frozen sources.
- [x] Proposed language variants, source authority and scope qualifications reviewed.
- [x] Conditions, timing, near misses and Corpus boundary checked before scoring.
