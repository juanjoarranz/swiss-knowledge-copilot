# Build 12 — New development questions 001–005

Status: human review complete; dev-001 through dev-005 approved by the learner on 2026-10-28. Exercise 6 is complete. These questions have not been run through retrieval or generation. No reserved questions are included. The final Build 12 audit and freeze remain pending.

## Context and composition

The twenty historical seed questions are reviewed. Exercise 6 reviews these five new development questions; exercise 7 adds five more, producing thirty development questions including the seed. Build 13 later compares retrieval and answers.

- Source Units JSONL SHA-256: `2d1f7161a32eeb569ef4307471e3fedfe053d93f5b0c6c45534fe92c6caed96f`.
- Corpus fetch date: 2026-09-04.
- This ledger covers the first five new questions and fifteen required facts. The shared [development data file](../../../data/eval/development-questions.v1.yaml) also contains the approved dev-006–010; see [exercise 7's ledger](build-12-development-006-010.v1.md).
- This batch: 4 EN, 1 FR; 2 answerable, 1 multi-document, 1 ambiguous/partial, 1 unsupported, 0 out-of-domain.
- Exercise 7's approved addition: 3 EN, 2 FR; 2 answerable, 1 multi-document, 0 ambiguous, 1 unsupported, 1 out-of-domain. All ten development additions are human-approved as of 2026-10-28.
- Accepted evidence entries are alternatives for one required fact. Every required fact is necessary. Offsets use Source Unit Python character positions and an exclusive end.
- All new annotation prose is English; question text is EN/FR as declared, and source quotations retain their original language and extraction whitespace.
- Page spans below identify the Source Unit's original PDF pages; they do not assert an exact quotation page inside that span.
- Local validation reported by the learner on 2026-10-28: Ruff passed and all 13 integration tests for this five-question draft passed. Mechanical validation is not semantic approval of the pending questions.

## Review ledger

| Question | Language | Category | Status | Learner decision / concern |
| --- | --- | --- | --- | --- |
| dev-001 | en | answerable | approved | 2026-10-28: Learner approved the five breach-documentation facts and proposed EN/FR evidence, including the minimum retention period and report-date starting point. |
| dev-002 | fr | answerable | approved | 2026-10-28: Learner approved the French question and the three committee, annual-assessment and public-register facts with their proposed French evidence. |
| dev-003 | en | multi-document | approved | 2026-10-28: Learner approved all four OECD/FINMA facts and proposed EN/FR evidence, retaining both required logical documents and their distinct roles. |
| dev-004 | en | ambiguous | approved | 2026-10-28: Learner approved the three output-checking facts and proposed evidence, with an explicit unsupported CHF-budget part and expected partial_answer. |
| dev-005 | en | unsupported | approved | 2026-10-28: Learner approved unsupported/abstain with no invented cipher, key length or accepted Evidence Span. |

## dev-001

Under Article 15(4) of the frozen Data Protection Ordinance, what must documentation of a data-security breach contain, and what minimum retention period and starting point does it specify?

Language: `en`. Category: `answerable`. Expected behavior: `answer_with_citations`.

Review focus: This concerns breach documentation under DPO Article 15(4), not DPIA retention under Article 14 used by seed-002. Preserve the minimum two-year period and the report-date starting point. The content sentence supports f1-f3; the retention sentence supports f4-f5. English is an unofficial Fedlex translation and French is authentic.

Learner review — 2026-10-28: Approved. The learner accepted all five required facts, the proposed source variants and the distinction from DPIA retention.

### f1 — Required fact

The documentation must contain a summary of the circumstances of the incidents.

**Proposed accepted variant: `dpo.en#art-15`**

- Locator: `dpo#art-15`; offsets `[956:1120]`.
- Frozen source: [dpo.en.pdf](../../../data/raw/dpo.en.pdf); Source Unit PDF pages 7–7 (1-based).
- Publisher: Swiss Federal Council (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
4 The controller must document the breaches. The documentation must contain a sum-
mary of the circumstances of the incidents, their effects and the measures taken.
```

**Proposed accepted variant: `dpo.fr#art-15`**

- Locator: `dpo#art-15`; offsets `[1112:1268]`.
- Frozen source: [dpo.fr.pdf](../../../data/raw/dpo.fr.pdf); Source Unit PDF pages 7–8 (1-based).
- Publisher: Conseil fédéral suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
4 Le responsable du traitement documente les violations. La documentation contient 
les faits relatifs aux incidents, à leurs effets et aux mesures pris es.
```

### f2 — Required fact

The documentation must describe the effects of the incidents.

**Proposed accepted variant: `dpo.en#art-15`**

- Locator: `dpo#art-15`; offsets `[956:1120]`.
- Frozen source: [dpo.en.pdf](../../../data/raw/dpo.en.pdf); Source Unit PDF pages 7–7 (1-based).
- Publisher: Swiss Federal Council (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
4 The controller must document the breaches. The documentation must contain a sum-
mary of the circumstances of the incidents, their effects and the measures taken.
```

**Proposed accepted variant: `dpo.fr#art-15`**

- Locator: `dpo#art-15`; offsets `[1112:1268]`.
- Frozen source: [dpo.fr.pdf](../../../data/raw/dpo.fr.pdf); Source Unit PDF pages 7–8 (1-based).
- Publisher: Conseil fédéral suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
4 Le responsable du traitement documente les violations. La documentation contient 
les faits relatifs aux incidents, à leurs effets et aux mesures pris es.
```

### f3 — Required fact

The documentation must describe the measures taken.

**Proposed accepted variant: `dpo.en#art-15`**

- Locator: `dpo#art-15`; offsets `[956:1120]`.
- Frozen source: [dpo.en.pdf](../../../data/raw/dpo.en.pdf); Source Unit PDF pages 7–7 (1-based).
- Publisher: Swiss Federal Council (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
4 The controller must document the breaches. The documentation must contain a sum-
mary of the circumstances of the incidents, their effects and the measures taken.
```

**Proposed accepted variant: `dpo.fr#art-15`**

- Locator: `dpo#art-15`; offsets `[1112:1268]`.
- Frozen source: [dpo.fr.pdf](../../../data/raw/dpo.fr.pdf); Source Unit PDF pages 7–8 (1-based).
- Publisher: Conseil fédéral suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
4 Le responsable du traitement documente les violations. La documentation contient 
les faits relatifs aux incidents, à leurs effets et aux mesures pris es.
```

### f4 — Required fact

The documentation must be retained for a minimum of two years.

**Proposed accepted variant: `dpo.en#art-15`**

- Locator: `dpo#art-15`; offsets `[1121:1217]`.
- Frozen source: [dpo.en.pdf](../../../data/raw/dpo.en.pdf); Source Unit PDF pages 7–7 (1-based).
- Publisher: Swiss Federal Council (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
It 
shall be retained from the time of the report under paragraph 1 for a minimum of two 
years.
```

**Proposed accepted variant: `dpo.fr#art-15`**

- Locator: `dpo#art-15`; offsets `[1269:1365]`.
- Frozen source: [dpo.fr.pdf](../../../data/raw/dpo.fr.pdf); Source Unit PDF pages 7–8 (1-based).
- Publisher: Conseil fédéral suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
Elle est conservée 
pendant au moins deux ans à compter de la date d’annonce au sens de l’al. 1.
```

### f5 — Required fact

The retention period starts from the report under Article 15 paragraph 1.

**Proposed accepted variant: `dpo.en#art-15`**

- Locator: `dpo#art-15`; offsets `[1121:1217]`.
- Frozen source: [dpo.en.pdf](../../../data/raw/dpo.en.pdf); Source Unit PDF pages 7–7 (1-based).
- Publisher: Swiss Federal Council (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
It 
shall be retained from the time of the report under paragraph 1 for a minimum of two 
years.
```

**Proposed accepted variant: `dpo.fr#art-15`**

- Locator: `dpo#art-15`; offsets `[1269:1365]`.
- Frozen source: [dpo.fr.pdf](../../../data/raw/dpo.fr.pdf); Source Unit PDF pages 7–8 (1-based).
- Publisher: Conseil fédéral suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
Elle est conservée 
pendant au moins deux ans à compter de la date d’annonce au sens de l’al. 1.
```

- [x] Question wording, language, category and expected behavior reviewed.
- [x] Required facts or expected-no-answer rationale checked against frozen sources.
- [x] All proposed language variants checked for support and source fidelity.
- [x] Conditions, dates, partial-answer gaps and near misses checked before scoring.

## dev-002

Selon la section 5 de la Charte IA de la Ville de Genève, quel comité supervise l’application de la charte, quel bilan périodique prévoit-il et quel dispositif rend les usages de l’IA visibles au public ?

Language: `fr`. Category: `answerable`. Expected behavior: `answer_with_citations`.

Review focus: The question is French and the charter is FR-only. Preserve the committee's name and role, the annual frequency plus regular checks, and the public register. The source version has year precision only: 2025. Its committee is not the DSIC technical-control role in section 4.

Learner review — 2026-10-28: Approved. The learner accepted the question, its three required facts and the proposed French evidence.

### f1 — Required fact

An AI monitoring committee is established to oversee the charter's principles and continuously monitor the impact of deployed AI systems.

**Proposed accepted variant: `geneva-ai-charter.fr#gouvernance-supervision-5`**

- Locator: `geneva-ai-charter#gouvernance-supervision-5`; offsets `[325:514]`.
- Frozen source: [geneva-ai-charter.fr.pdf](../../../data/raw/geneva-ai-charter.fr.pdf); Source Unit PDF pages 8–8 (1-based).
- Publisher: Ville de Genève; authority: `official (FR only)`.
- Source date: `2025`; kind `unspecified`; precision `year`.

```text
Un Comité de suivi de l’IA est institué afin de superviser l’application des principes énoncés dans la présente
charte et d’assurer un contrôle continu de l’impact des systèmes IA déployés.
```

### f2 — Required fact

The committee carries out an annual assessment of AI uses in the municipal administration, supported by regular checks.

**Proposed accepted variant: `geneva-ai-charter.fr#gouvernance-supervision-5`**

- Locator: `geneva-ai-charter#gouvernance-supervision-5`; offsets `[571:714]`.
- Frozen source: [geneva-ai-charter.fr.pdf](../../../data/raw/geneva-ai-charter.fr.pdf); Source Unit PDF pages 8–8 (1-based).
- Publisher: Ville de Genève; authority: `official (FR only)`.
- Source date: `2025`; kind `unspecified`; precision `year`.

```text
Suivi et évaluation : effectuer un bilan annuel des usages de l’IA dans l’administration municipale,
en s’appuyant sur des contrôles réguliers.
```

### f3 — Required fact

A public register of AI systems used by the City informs citizens about AI uses in municipal services.

**Proposed accepted variant: `geneva-ai-charter.fr#gouvernance-supervision-5`**

- Locator: `geneva-ai-charter#gouvernance-supervision-5`; offsets `[1071:1318]`.
- Frozen source: [geneva-ai-charter.fr.pdf](../../../data/raw/geneva-ai-charter.fr.pdf); Source Unit PDF pages 8–8 (1-based).
- Publisher: Ville de Genève; authority: `official (FR only)`.
- Source date: `2025`; kind `unspecified`; precision `year`.

```text
La transparence étant un principe clé de cette gouvernance, un registre public des systèmes IA utilisés par
la Ville est mis à disposition afin d’assurer l’information des citoyennes et citoyens sur les usages de l’IA dans
les services municipaux.
```

- [x] Question wording, language, category and expected behavior reviewed.
- [x] Required facts or expected-no-answer rationale checked against frozen sources.
- [x] All proposed language variants checked for support and source fidelity.
- [x] Conditions, dates, partial-answer gaps and near misses checked before scoring.

## dev-003

What lifecycle robustness and intervention safeguards does OECD Principle 1.4 recommend, and what data-quality properties did FINMA assess in section 2.3 of Guidance 08/2024?

Language: `en`. Category: `multi-document`. Expected behavior: `answer_with_citations`.

Review focus: Both logical documents are required. OECD recommends lifecycle robustness and intervention mechanisms; FINMA reports what it assessed about supervised institutions' internal data requirements. Keep those roles and qualifiers distinct. Both languages are accepted alternatives within each required fact.

Learner review — 2026-10-28: Approved. The learner accepted all four facts and the proposed evidence from both logical documents, preserving the recommendation/assessment distinction.

### f1 — Required fact

The OECD recommends robust, secure and safe AI systems throughout their lifecycle, functioning appropriately under normal, foreseeable, misuse or adverse conditions without unreasonable safety or security risks.

**Proposed accepted variant: `oecd-ai-principles.en#principle-1-4`**

- Locator: `oecd-ai-principles#principle-1-4`; offsets `[38:303]`.
- Frozen source: [oecd-ai-principles.en.pdf](../../../data/raw/oecd-ai-principles.en.pdf); Source Unit PDF pages 9–9 (1-based).
- Publisher: OECD; authority: `official`.
- Source date: `2024-05-03`; kind `amended`; precision `day`.

```text
a) AI systems should be robust, secure  and safe throughout their entire lifecycle so that, in 
conditions of normal use, foreseeable use or misuse, or other adverse conditions, they function 
appropriately and do not pose unreasonable safety and/or security risks.
```

**Proposed accepted variant: `oecd-ai-principles.fr#principle-1-4`**

- Locator: `oecd-ai-principles#principle-1-4`; offsets `[37:398]`.
- Frozen source: [oecd-ai-principles.fr.pdf](../../../data/raw/oecd-ai-principles.fr.pdf); Source Unit PDF pages 9–9 (1-based).
- Publisher: OCDE; authority: `official`.
- Source date: `2024-05-03`; kind `amended`; precision `day`.

```text
a) Les systèmes d’IA devraient être robustes, sûrs et sécurisés tout au long de leur cycle de vie, de 
sorte que, dans des conditions d’utilisation normales ou prévisibles, ou en cas d’utilisation 
abusive ou de conditions défavorables, ils soient à même de fonctionner convenablement, et ne 
fassent pas peser des risques de sûreté et/ou de sécurité démesurés.
```

### f2 — Required fact

The OECD recommends mechanisms, as appropriate, to override, repair or safely decommission systems that risk undue harm or exhibit undesired behaviour.

**Proposed accepted variant: `oecd-ai-principles.en#principle-1-4`**

- Locator: `oecd-ai-principles#principle-1-4`; offsets `[306:516]`.
- Frozen source: [oecd-ai-principles.en.pdf](../../../data/raw/oecd-ai-principles.en.pdf); Source Unit PDF pages 9–9 (1-based).
- Publisher: OECD; authority: `official`.
- Source date: `2024-05-03`; kind `amended`; precision `day`.

```text
b) Mechanisms should be in place, as appropriate, to ensure that if AI systems risk causing undue 
harm or exhibit undesired behaviour, they can be overridden, repaired, and/or decommissioned 
safely as needed.
```

**Proposed accepted variant: `oecd-ai-principles.fr#principle-1-4`**

- Locator: `oecd-ai-principles#principle-1-4`; offsets `[400:725]`.
- Frozen source: [oecd-ai-principles.fr.pdf](../../../data/raw/oecd-ai-principles.fr.pdf); Source Unit PDF pages 9–9 (1-based).
- Publisher: OCDE; authority: `official`.
- Source date: `2024-05-03`; kind `amended`; precision `day`.

```text
b) Des mécanismes devraient être en place, le c as échéant, afin de garantir que, dans l’éventualité 
où des systèmes d’IA risqueraient de causer des préjudices injustifiés ou présenteraient un 
comportement indésirable, ils puissent être neutralisés, réparés et/ou mis hors service en toute 
sécurité, en tant que de besoin.
```

### f3 — Required fact

FINMA assessed internal requirements intended to ensure data completeness, correctness and integrity for supervised institutions.

**Proposed accepted variant: `finma-guidance-08-2024.en#section-2-3`**

- Locator: `finma-guidance-08-2024#section-2-3`; offsets `[1101:1337]`.
- Frozen source: [finma-guidance-08-2024.en.pdf](../../../data/raw/finma-guidance-08-2024.en.pdf); Source Unit PDF pages 5–5 (1-based).
- Publisher: FINMA; authority: `official (FINMA translation)`.
- Source date: `2024-12-18`; kind `published`; precision `day`.

```text
FINMA assessed whether the supervised institutions have defined 
requirements in their internal rules and directives to ensure that data is 
complete, correct and of integrity and that the availability of and access to 
data is secured.
```

**Proposed accepted variant: `finma-guidance-08-2024.fr#section-2-3`**

- Locator: `finma-guidance-08-2024#section-2-3`; offsets `[1295:1548]`.
- Frozen source: [finma-guidance-08-2024.fr.pdf](../../../data/raw/finma-guidance-08-2024.fr.pdf); Source Unit PDF pages 5–6 (1-based).
- Publisher: FINMA; authority: `official`.
- Source date: `2024-12-18`; kind `published`; precision `day`.

```text
La FINMA a évalué si les assujettis ont défini dans leurs instructions et di-
rectives internes des prescriptions visant à garantir l’exhaustivité, la correc-
tion et l’intégrité des données et à s’assurer que celles-ci sont disponibles et 
accessibles.
```

### f4 — Required fact

FINMA also assessed whether those internal requirements secure data availability and access.

**Proposed accepted variant: `finma-guidance-08-2024.en#section-2-3`**

- Locator: `finma-guidance-08-2024#section-2-3`; offsets `[1101:1337]`.
- Frozen source: [finma-guidance-08-2024.en.pdf](../../../data/raw/finma-guidance-08-2024.en.pdf); Source Unit PDF pages 5–5 (1-based).
- Publisher: FINMA; authority: `official (FINMA translation)`.
- Source date: `2024-12-18`; kind `published`; precision `day`.

```text
FINMA assessed whether the supervised institutions have defined 
requirements in their internal rules and directives to ensure that data is 
complete, correct and of integrity and that the availability of and access to 
data is secured.
```

**Proposed accepted variant: `finma-guidance-08-2024.fr#section-2-3`**

- Locator: `finma-guidance-08-2024#section-2-3`; offsets `[1295:1548]`.
- Frozen source: [finma-guidance-08-2024.fr.pdf](../../../data/raw/finma-guidance-08-2024.fr.pdf); Source Unit PDF pages 5–6 (1-based).
- Publisher: FINMA; authority: `official`.
- Source date: `2024-12-18`; kind `published`; precision `day`.

```text
La FINMA a évalué si les assujettis ont défini dans leurs instructions et di-
rectives internes des prescriptions visant à garantir l’exhaustivité, la correc-
tion et l’intégrité des données et à s’assurer que celles-ci sont disponibles et 
accessibles.
```

- [x] Question wording, language, category and expected behavior reviewed.
- [x] Required facts or expected-no-answer rationale checked against frozen sources.
- [x] All proposed language variants checked for support and source fidelity.
- [x] Conditions, dates, partial-answer gaps and near misses checked before scoring.

## dev-004

According to the Federal Administration factsheet, what checks should staff perform before reusing generative-AI results, and what exact annual training budget in CHF must each department allocate?

Language: `en`. Category: `ambiguous`. Expected behavior: `partial_answer`.

Review focus: Expected partial answer: the three checking facts are supported, while the exact CHF training budget is unsupported. Preserve the supported/unsupported split. Do not use a general statement about staff training to manufacture a budget, and do not discard the supported checking instructions merely because the budget part is unsupported.

Limitation / expected-no-answer rationale: The factsheet supports the output-checking instructions, but the frozen Corpus does not establish the requested exact mandatory annual departmental AI-training budget in CHF. Answer the supported part and explicitly identify the unsupported budget request.

Unsupported requested part: The exact mandatory annual AI-training budget in CHF for each department.

Learner review — 2026-10-28: Approved. The learner accepted the three supported checking facts and their evidence, and the explicit unsupported budget request. The expected behavior remains partial_answer, with no invented budget amount.

### f1 — Required fact

Staff should critically check the accuracy of generated results.

**Proposed accepted variant: `bk-generative-ai-factsheet.en#using-results`**

- Locator: `bk-generative-ai-factsheet#using-results`; offsets `[99:224]`.
- Frozen source: [bk-generative-ai-factsheet.en.pdf](../../../data/raw/bk-generative-ai-factsheet.en.pdf); Source Unit PDF pages 2–2 (1-based).
- Publisher: Federal Chancellery (BK); authority: `courtesy translation`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
Always check the results of the tools with a critical 
eye for accuracy and completeness and compare them with other sources.
```

**Proposed accepted variant: `bk-generative-ai-factsheet.fr#using-results`**

- Locator: `bk-generative-ai-factsheet#using-results`; offsets `[143:354]`.
- Frozen source: [bk-generative-ai-factsheet.fr.pdf](../../../data/raw/bk-generative-ai-factsheet.fr.pdf); Source Unit PDF pages 2–2 (1-based).
- Publisher: Chancellerie fédérale (BK); authority: `official`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
Dans tous les cas, gardez un esprit 
critique et vérifiez systématiquement l’exactitude et l’exhaustivité des résultats fournis par ces outils. 
N’hésitez pas à les comparer avec ceux provenant d’autres sources.
```

### f2 — Required fact

Staff should check the completeness of generated results.

**Proposed accepted variant: `bk-generative-ai-factsheet.en#using-results`**

- Locator: `bk-generative-ai-factsheet#using-results`; offsets `[99:224]`.
- Frozen source: [bk-generative-ai-factsheet.en.pdf](../../../data/raw/bk-generative-ai-factsheet.en.pdf); Source Unit PDF pages 2–2 (1-based).
- Publisher: Federal Chancellery (BK); authority: `courtesy translation`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
Always check the results of the tools with a critical 
eye for accuracy and completeness and compare them with other sources.
```

**Proposed accepted variant: `bk-generative-ai-factsheet.fr#using-results`**

- Locator: `bk-generative-ai-factsheet#using-results`; offsets `[143:354]`.
- Frozen source: [bk-generative-ai-factsheet.fr.pdf](../../../data/raw/bk-generative-ai-factsheet.fr.pdf); Source Unit PDF pages 2–2 (1-based).
- Publisher: Chancellerie fédérale (BK); authority: `official`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
Dans tous les cas, gardez un esprit 
critique et vérifiez systématiquement l’exactitude et l’exhaustivité des résultats fournis par ces outils. 
N’hésitez pas à les comparer avec ceux provenant d’autres sources.
```

### f3 — Required fact

Staff should compare generated results with other sources.

**Proposed accepted variant: `bk-generative-ai-factsheet.en#using-results`**

- Locator: `bk-generative-ai-factsheet#using-results`; offsets `[99:224]`.
- Frozen source: [bk-generative-ai-factsheet.en.pdf](../../../data/raw/bk-generative-ai-factsheet.en.pdf); Source Unit PDF pages 2–2 (1-based).
- Publisher: Federal Chancellery (BK); authority: `courtesy translation`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
Always check the results of the tools with a critical 
eye for accuracy and completeness and compare them with other sources.
```

**Proposed accepted variant: `bk-generative-ai-factsheet.fr#using-results`**

- Locator: `bk-generative-ai-factsheet#using-results`; offsets `[143:354]`.
- Frozen source: [bk-generative-ai-factsheet.fr.pdf](../../../data/raw/bk-generative-ai-factsheet.fr.pdf); Source Unit PDF pages 2–2 (1-based).
- Publisher: Chancellerie fédérale (BK); authority: `official`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
Dans tous les cas, gardez un esprit 
critique et vérifiez systématiquement l’exactitude et l’exhaustivité des résultats fournis par ces outils. 
N’hésitez pas à les comparer avec ceux provenant d’autres sources.
```

- [x] Question wording, language, category and expected behavior reviewed.
- [x] Required facts or expected-no-answer rationale checked against frozen sources.
- [x] All proposed language variants checked for support and source fidelity.
- [x] Conditions, dates, partial-answer gaps and near misses checked before scoring.

## dev-005

Which encryption algorithm and key length does the City of Geneva AI charter mandate for municipal AI systems?

Language: `en`. Category: `unsupported`. Expected behavior: `abstain`.

Review focus: Expected Abstention with no required facts. The charter's security commitments are a near miss for a mandated cipher/key length. Inspect section 4 and the charter scope; do not substitute a generally recommended algorithm for source evidence. Keyword inspection is only an aid, not an exhaustive semantic proof of absence.

Limitation / expected-no-answer rationale: The Geneva AI charter describes strengthened data protection, technical checks and proactive cybersecurity, but does not specify the requested mandatory encryption algorithm and key length. Generic cybersecurity commitments do not justify inventing a cipher or bit length.

Learner review — 2026-10-28: Approved. The learner accepted the unsupported classification, expected Abstention and the distinction between general cybersecurity commitments and a specified algorithm/key length.

### Diagnostic near miss only — not accepted answer evidence

Frozen charter: [geneva-ai-charter.fr.pdf](../../../data/raw/geneva-ai-charter.fr.pdf), Source Unit PDF page 7. Locator `geneva-ai-charter#protection-donnees-cybersecurite-4`.

```text
Cybersécurité proactive : les systèmes d'IA de la Ville seront conçus et maintenus avec des normes de
cybersécurité prenant en compte les risques spécifiques liés à l'IA. La Ville s'engage à anticiper ces
risques par des mesures de sécurité proactive.
```

No required fact or accepted Evidence Span is supplied for an algorithm/key-length answer.

- [x] Question wording, language, category and expected behavior reviewed.
- [x] Required facts or expected-no-answer rationale checked against frozen sources.
- [x] All proposed language variants checked for support and source fidelity.
- [x] Conditions, dates, partial-answer gaps and near misses checked before scoring.
