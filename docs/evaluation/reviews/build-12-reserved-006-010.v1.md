# Build 12 — Reserved questions 006–010

Status: exercise 9 complete; reserved-006 through reserved-010 approved by the learner on 2026-10-28. Reserved-001–005 are already human-approved. No reserved question has been run through RAG retrieval or answer generation. The final twenty-question version/hash freeze remains for exercise 12.

## Context and composition

Exercise 9 extends the reserved set while preserving the five approved records. Reserved results remain outside tuning; final dataset version/hash freezing belongs to exercise 12.

- Source Units JSONL SHA-256: `2d1f7161a32eeb569ef4307471e3fedfe053d93f5b0c6c45534fe92c6caed96f`.
- Corpus fetch date: 2026-09-04.
- Data: [reserved-questions.v1.yaml](../../../data/eval/reserved-questions.v1.yaml).
- This batch: 3 EN / 2 FR; 2 answerable, 1 multi-document, 0 ambiguous, 1 unsupported, 1 out-of-domain; twelve required facts.
- This ledger's cumulative ten-question scope: 7 EN / 3 FR; 4 answerable, 2 multi-document, 1 ambiguous, 1 unsupported, 2 out-of-domain; twenty-five required facts. The shared file also contains approved reserved-011–015; see [exercise 10's completed review](build-12-reserved-011-015.v1.md).
- Approved first-five semantic fingerprint (canonical UTF-8 JSON, sorted keys, compact separators): `eb7973c3b7da19dc8803535579d3481a2b95b67ee1a549f1b997d42cc7a72143`.
- Character offsets are Source Unit-relative, with an exclusive end. Alternatives within a fact are OR; all required facts must be covered. PDF page spans belong to the Source Unit, not a separately verified exact page for every quote.
- AI Act and OECD EN/FR sources are official. Source date kinds and precision are preserved below.
- Local validation reported by the learner on 2026-10-28: Ruff passed and all 30 integration tests across both reserved batches passed. Mechanical validation does not establish semantic approval of the remaining questions.

## Review ledger

| Question | Language | Category | Status | Learner decision / concern |
| --- | --- | --- | --- | --- |
| reserved-006 | en | answerable | approved | 2026-10-28: Learner approved all four Article 14(4) facts and EN/FR evidence, including proportionality, automation bias, output choices and safe interruption. |
| reserved-007 | fr | answerable | approved | 2026-10-28: Learner approved all four recommendation 2.4 b) facts and EN/FR evidence, preserving governments as addressees and the measures' recommendatory role. |
| reserved-008 | fr | multi-document | approved | 2026-10-28: Learner approved all four traceability/logging facts and EN/FR evidence from OECD 1.5 b) and AI Act 12(1), distinguishing lifetime recording capability from indefinite log retention. |
| reserved-009 | en | unsupported | approved | 2026-10-28: Learner approved abstention with no required facts for the unsupported post-snapshot licensing premise, without asserting existence or absence outside the Corpus. |
| reserved-010 | en | out-of-domain | approved | 2026-10-28: Learner approved the geometry question's out-of-domain classification, English abstention and empty required facts. |

## reserved-006

Under Article 14(4)(b), (d) and (e) of the frozen EU AI Act, what automation-bias awareness, decisions about using or overriding outputs, and intervention or stopping capabilities must persons assigned human oversight be enabled to exercise, and what proportionality qualification applies?

Language: `en`. Category: `answerable`. Expected behavior: `answer_with_citations`.

Review focus: Four facts cover the introductory proportionality qualification and points b, d and e only. Preserve the high-risk-system scope, automation bias, all listed output choices, and the safe-state condition. A stop button is not the only permitted procedure. This is source interpretation, not a statement about current applicability dates.

Learner review — 2026-10-28: Approved. The learner accepted all four facts and proposed EN/FR variants, retaining the high-risk scope, proportionality and safe-state qualification, including the alternative to a stop button.

### f1 — Required fact

The human-oversight capabilities are to be enabled as appropriate and proportionate.

**Proposed accepted variant: `ai-act.en#art-14`**

- Locator: `ai-act#art-14`; offsets `[1175:1409]`.
- Frozen source: [ai-act.en.pdf](../../../data/raw/ai-act.en.pdf); Source Unit PDF pages 60–61 (1-based).
- Publisher: European Union (EUR-Lex); authority: `official`.
- Source date: `2024-08-01`; kind `in_force`; precision `day`.

```text
4. For the purpose of implementing paragraphs 1, 2 and 3, the high-risk AI system shall be provided to the deployer in 
such a way that natural persons to whom human oversight is assigned are enabled, as appropriate and proportionate:
```

**Proposed accepted variant: `ai-act.fr#art-14`**

- Locator: `ai-act#art-14`; offsets `[1284:1575]`.
- Frozen source: [ai-act.fr.pdf](../../../data/raw/ai-act.fr.pdf); Source Unit PDF pages 60–61 (1-based).
- Publisher: Union européenne (EUR-Lex); authority: `official`.
- Source date: `2024-08-01`; kind `in_force`; precision `day`.

```text
4. Aux fins de la mise en œuvre des dispositions des paragraphes 1, 2 et 3, le système d’IA à haut risque est fourni au 
déployeur de telle manière que les personnes physiques chargées d’effectuer un contrôle humain, dans la mesure où cela est 
approprié et proportionné, ont la possibilité:
```

### f2 — Required fact

Oversight persons must be able to remain aware of automatic reliance or over-reliance on high-risk AI outputs (automation bias), particularly when outputs inform decisions by natural persons.

**Proposed accepted variant: `ai-act.en#art-14`**

- Locator: `ai-act#art-14`; offsets `[1646:1932]`.
- Frozen source: [ai-act.en.pdf](../../../data/raw/ai-act.en.pdf); Source Unit PDF pages 60–61 (1-based).
- Publisher: European Union (EUR-Lex); authority: `official`.
- Source date: `2024-08-01`; kind `in_force`; precision `day`.

```text
(b) to remain aware of the possible tendency of automatically relying or over-relying on the output produced by a high-risk 
AI system (automation bias), in particular for high-risk AI systems used to provide information or recommendations for 
decisions to be taken by natural persons;
```

**Proposed accepted variant: `ai-act.fr#art-14`**

- Locator: `ai-act#art-14`; offsets `[1860:2212]`.
- Frozen source: [ai-act.fr.pdf](../../../data/raw/ai-act.fr.pdf); Source Unit PDF pages 60–61 (1-based).
- Publisher: Union européenne (EUR-Lex); authority: `official`.
- Source date: `2024-08-01`; kind `in_force`; precision `day`.

```text
b) d’avoir conscience d’une éventuelle tendance à se fier automatiquement ou excessivement aux sorties produites par un 
système d’IA à haut risque (biais d’automatisation), en particulier pour les systèmes d’IA à haut risque utilisés pour 
fournir des informations ou des recommandations concernant les décisions à prendre par des personnes physiques;
```

### f3 — Required fact

They must be able to decide in a particular situation not to use the system or to disregard, override or reverse its output.

**Proposed accepted variant: `ai-act.en#art-14`**

- Locator: `ai-act#art-14`; offsets `[2078:2243]`.
- Frozen source: [ai-act.en.pdf](../../../data/raw/ai-act.en.pdf); Source Unit PDF pages 60–61 (1-based).
- Publisher: European Union (EUR-Lex); authority: `official`.
- Source date: `2024-08-01`; kind `in_force`; precision `day`.

```text
(d) to decide, in any particular situation, not to use the high-risk AI system or to otherwise disregard, override or reverse 
the output of the high-risk AI system;
```

**Proposed accepted variant: `ai-act.fr#art-14`**

- Locator: `ai-act#art-14`; offsets `[2365:2539]`.
- Frozen source: [ai-act.fr.pdf](../../../data/raw/ai-act.fr.pdf); Source Unit PDF pages 60–61 (1-based).
- Publisher: Union européenne (EUR-Lex); authority: `official`.
- Source date: `2024-08-01`; kind `in_force`; precision `day`.

```text
d) de décider, dans une situation particulière, de ne pas utiliser le système d’IA à haut risque ou d’ignorer, remplacer ou 
inverser la sortie du système d’IA à haut risque;
```

### f4 — Required fact

They must be able to intervene in operation or interrupt the system through a stop button or similar procedure that brings it to a safe state.

**Proposed accepted variant: `ai-act.en#art-14`**

- Locator: `ai-act#art-14`; offsets `[2244:2434]`.
- Frozen source: [ai-act.en.pdf](../../../data/raw/ai-act.en.pdf); Source Unit PDF pages 60–61 (1-based).
- Publisher: European Union (EUR-Lex); authority: `official`.
- Source date: `2024-08-01`; kind `in_force`; precision `day`.

```text
(e) to intervene in the operation of the high-risk AI system or interrupt the system through a ‘stop’ button or a similar 
procedure that allows the system to come to a halt in a safe state.
```

**Proposed accepted variant: `ai-act.fr#art-14`**

- Locator: `ai-act#art-14`; offsets `[2540:2752]`.
- Frozen source: [ai-act.fr.pdf](../../../data/raw/ai-act.fr.pdf); Source Unit PDF pages 60–61 (1-based).
- Publisher: Union européenne (EUR-Lex); authority: `official`.
- Source date: `2024-08-01`; kind `in_force`; precision `day`.

```text
e) d’intervenir dans le fonctionnement du système d’IA à haut risque ou d’interrompre le système au moyen d’un bouton 
d’arrêt ou d’une procédure similaire permettant au système de s’arrêter de manière sécurisée.
```

- [x] Question wording, language, category and expected behavior reviewed.
- [x] Required facts or expected-no-answer rationale checked against frozen sources.
- [x] Proposed language variants, source authority and scope qualifications reviewed.
- [x] Conditions, timing, near misses and Corpus boundary checked before scoring.

## reserved-007

Selon la recommandation 2.4 b) de l’OCDE, quelles mesures les pouvoirs publics devraient-ils prendre pour assurer une transition équitable des travailleurs lors du déploiement de l’IA, notamment en matière de dialogue, de formation, de soutien et d’accès au marché du travail ?

Language: `fr`. Category: `answerable`. Expected behavior: `answer_with_citations`.

Review focus: Four facts cover recommendation 2.4 b) only. Keep governments as the addressees and these measures as recommendations/examples, not a legally binding exhaustive checklist. Distinguish lifelong-work training, displacement support including social protection, and access to new opportunities. Both EN/FR are official.

Learner review — 2026-10-28: Approved. The learner accepted all four facts and proposed EN/FR variants, including social dialogue, training, displacement support and access to new opportunities, within the recommendation's stated scope.

### f1 — Required fact

Governments should take steps, including social dialogue, to ensure a fair transition for workers as AI is deployed.

**Proposed accepted variant: `oecd-ai-principles.en#policy-2-4`**

- Locator: `oecd-ai-principles#policy-2-4`; offsets `[372:697]`.
- Frozen source: [oecd-ai-principles.en.pdf](../../../data/raw/oecd-ai-principles.en.pdf); Source Unit PDF pages 10–10 (1-based).
- Publisher: OECD; authority: `official`.
- Source date: `2024-05-03`; kind `amended`; precision `day`.

```text
b) Governments should take steps, including through social dialogue, to ensure a fair transition for 
workers as AI is deployed, such as through training programmes along the working life, support 
for those affected by displacement, including through social protection, and access to new 
opportunities in the labour market.
```

**Proposed accepted variant: `oecd-ai-principles.fr#policy-2-4`**

- Locator: `oecd-ai-principles#policy-2-4`; offsets `[479:944]`.
- Frozen source: [oecd-ai-principles.fr.pdf](../../../data/raw/oecd-ai-principles.fr.pdf); Source Unit PDF pages 10–11 (1-based).
- Publisher: OCDE; authority: `official`.
- Source date: `2024-05-03`; kind `amended`; precision `day`.

```text
b) Les pouvoirs publics devraient prendre des mesures, y compris en recourant au dialogue social, 
pour assurer une transition équitable des travailleurs au fur et à mesure du déploiement de l’IA, 
en particulier par le biais de programmes de formation tout au long de la vie activ e, du soutien 
aux personnes affectées par les suppressions de postes, au moyen notamment de la protection 
sociale, et de l’accès aux nouvelles opportunités sur le marché du travail.
```

### f2 — Required fact

The examples include training programmes throughout working life.

**Proposed accepted variant: `oecd-ai-principles.en#policy-2-4`**

- Locator: `oecd-ai-principles#policy-2-4`; offsets `[372:697]`.
- Frozen source: [oecd-ai-principles.en.pdf](../../../data/raw/oecd-ai-principles.en.pdf); Source Unit PDF pages 10–10 (1-based).
- Publisher: OECD; authority: `official`.
- Source date: `2024-05-03`; kind `amended`; precision `day`.

```text
b) Governments should take steps, including through social dialogue, to ensure a fair transition for 
workers as AI is deployed, such as through training programmes along the working life, support 
for those affected by displacement, including through social protection, and access to new 
opportunities in the labour market.
```

**Proposed accepted variant: `oecd-ai-principles.fr#policy-2-4`**

- Locator: `oecd-ai-principles#policy-2-4`; offsets `[479:944]`.
- Frozen source: [oecd-ai-principles.fr.pdf](../../../data/raw/oecd-ai-principles.fr.pdf); Source Unit PDF pages 10–11 (1-based).
- Publisher: OCDE; authority: `official`.
- Source date: `2024-05-03`; kind `amended`; precision `day`.

```text
b) Les pouvoirs publics devraient prendre des mesures, y compris en recourant au dialogue social, 
pour assurer une transition équitable des travailleurs au fur et à mesure du déploiement de l’IA, 
en particulier par le biais de programmes de formation tout au long de la vie activ e, du soutien 
aux personnes affectées par les suppressions de postes, au moyen notamment de la protection 
sociale, et de l’accès aux nouvelles opportunités sur le marché du travail.
```

### f3 — Required fact

They include support for workers affected by displacement, including through social protection.

**Proposed accepted variant: `oecd-ai-principles.en#policy-2-4`**

- Locator: `oecd-ai-principles#policy-2-4`; offsets `[372:697]`.
- Frozen source: [oecd-ai-principles.en.pdf](../../../data/raw/oecd-ai-principles.en.pdf); Source Unit PDF pages 10–10 (1-based).
- Publisher: OECD; authority: `official`.
- Source date: `2024-05-03`; kind `amended`; precision `day`.

```text
b) Governments should take steps, including through social dialogue, to ensure a fair transition for 
workers as AI is deployed, such as through training programmes along the working life, support 
for those affected by displacement, including through social protection, and access to new 
opportunities in the labour market.
```

**Proposed accepted variant: `oecd-ai-principles.fr#policy-2-4`**

- Locator: `oecd-ai-principles#policy-2-4`; offsets `[479:944]`.
- Frozen source: [oecd-ai-principles.fr.pdf](../../../data/raw/oecd-ai-principles.fr.pdf); Source Unit PDF pages 10–11 (1-based).
- Publisher: OCDE; authority: `official`.
- Source date: `2024-05-03`; kind `amended`; precision `day`.

```text
b) Les pouvoirs publics devraient prendre des mesures, y compris en recourant au dialogue social, 
pour assurer une transition équitable des travailleurs au fur et à mesure du déploiement de l’IA, 
en particulier par le biais de programmes de formation tout au long de la vie activ e, du soutien 
aux personnes affectées par les suppressions de postes, au moyen notamment de la protection 
sociale, et de l’accès aux nouvelles opportunités sur le marché du travail.
```

### f4 — Required fact

They include access to new opportunities in the labour market.

**Proposed accepted variant: `oecd-ai-principles.en#policy-2-4`**

- Locator: `oecd-ai-principles#policy-2-4`; offsets `[372:697]`.
- Frozen source: [oecd-ai-principles.en.pdf](../../../data/raw/oecd-ai-principles.en.pdf); Source Unit PDF pages 10–10 (1-based).
- Publisher: OECD; authority: `official`.
- Source date: `2024-05-03`; kind `amended`; precision `day`.

```text
b) Governments should take steps, including through social dialogue, to ensure a fair transition for 
workers as AI is deployed, such as through training programmes along the working life, support 
for those affected by displacement, including through social protection, and access to new 
opportunities in the labour market.
```

**Proposed accepted variant: `oecd-ai-principles.fr#policy-2-4`**

- Locator: `oecd-ai-principles#policy-2-4`; offsets `[479:944]`.
- Frozen source: [oecd-ai-principles.fr.pdf](../../../data/raw/oecd-ai-principles.fr.pdf); Source Unit PDF pages 10–11 (1-based).
- Publisher: OCDE; authority: `official`.
- Source date: `2024-05-03`; kind `amended`; precision `day`.

```text
b) Les pouvoirs publics devraient prendre des mesures, y compris en recourant au dialogue social, 
pour assurer une transition équitable des travailleurs au fur et à mesure du déploiement de l’IA, 
en particulier par le biais de programmes de formation tout au long de la vie activ e, du soutien 
aux personnes affectées par les suppressions de postes, au moyen notamment de la protection 
sociale, et de l’accès aux nouvelles opportunités sur le marché du travail.
```

- [x] Question wording, language, category and expected behavior reviewed.
- [x] Required facts or expected-no-answer rationale checked against frozen sources.
- [x] Proposed language variants, source authority and scope qualifications reviewed.
- [x] Conditions, timing, near misses and Corpus boundary checked before scoring.

## reserved-008

Selon le principe 1.5 b) de l’OCDE, quels éléments doivent être traçables et à quelles fins, compte tenu du contexte et de l’état de l’art ? En complément, selon l’article 12, paragraphe 1, de l’AI Act figé, quelle capacité d’enregistrement les systèmes d’IA à haut risque doivent-ils permettre et pendant quelle période ?

Language: `fr`. Category: `multi-document`. Expected behavior: `answer_with_citations`.

Review focus: Both logical documents are required. OECD recommends context-appropriate traceability; the AI Act paragraph requires technical automatic event-recording capability throughout system life. This is not a fixed log-retention period, and does not mean every recorded event must be kept forever. Preserve the Act's high-risk-system scope and the documents' different normative roles.

Learner review — 2026-10-28: Approved. The learner accepted all four facts and proposed EN/FR variants, including the two-document scope, traceability purpose, high-risk-system qualification and lifetime recording-capability distinction.

### f1 — Required fact

AI actors should ensure traceability, including datasets, processes and decisions made during the AI system lifecycle, appropriate to the context and consistent with the state of the art.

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

### f2 — Required fact

That traceability should enable analysis of system outputs and responses to inquiry.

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

High-risk AI systems must technically allow automatic recording of events (logs).

**Proposed accepted variant: `ai-act.en#art-12`**

- Locator: `ai-act#art-12`; offsets `[26:152]`.
- Frozen source: [ai-act.en.pdf](../../../data/raw/ai-act.en.pdf); Source Unit PDF pages 59–59 (1-based).
- Publisher: European Union (EUR-Lex); authority: `official`.
- Source date: `2024-08-01`; kind `in_force`; precision `day`.

```text
1. High-risk AI systems shall technically allow for the automatic recording of events (logs) over the lifetime of the 
system.
```

**Proposed accepted variant: `ai-act.fr#art-12`**

- Locator: `ai-act#art-12`; offsets `[26:187]`.
- Frozen source: [ai-act.fr.pdf](../../../data/raw/ai-act.fr.pdf); Source Unit PDF pages 59–59 (1-based).
- Publisher: Union européenne (EUR-Lex); authority: `official`.
- Source date: `2024-08-01`; kind `in_force`; precision `day`.

```text
1. Les systèmes d’IA à haut risque permettent, techniquement, l’enregistrement automatique des événements (journaux) 
tout au long de la durée de vie du système.
```

### f4 — Required fact

This automatic event-recording capability must extend over the lifetime of the system.

**Proposed accepted variant: `ai-act.en#art-12`**

- Locator: `ai-act#art-12`; offsets `[26:152]`.
- Frozen source: [ai-act.en.pdf](../../../data/raw/ai-act.en.pdf); Source Unit PDF pages 59–59 (1-based).
- Publisher: European Union (EUR-Lex); authority: `official`.
- Source date: `2024-08-01`; kind `in_force`; precision `day`.

```text
1. High-risk AI systems shall technically allow for the automatic recording of events (logs) over the lifetime of the 
system.
```

**Proposed accepted variant: `ai-act.fr#art-12`**

- Locator: `ai-act#art-12`; offsets `[26:187]`.
- Frozen source: [ai-act.fr.pdf](../../../data/raw/ai-act.fr.pdf); Source Unit PDF pages 59–59 (1-based).
- Publisher: Union européenne (EUR-Lex); authority: `official`.
- Source date: `2024-08-01`; kind `in_force`; precision `day`.

```text
1. Les systèmes d’IA à haut risque permettent, techniquement, l’enregistrement automatique des événements (journaux) 
tout au long de la durée de vie du système.
```

- [x] Question wording, language, category and expected behavior reviewed.
- [x] Required facts or expected-no-answer rationale checked against frozen sources.
- [x] Proposed language variants, source authority and scope qualifications reviewed.
- [x] Conditions, timing, near misses and Corpus boundary checked before scoring.

## reserved-009

What exact new AI-specific federal licensing requirement entered into force in Switzerland on 1 October 2026?

Language: `en`. Category: `unsupported`. Expected behavior: `abstain`.

Review focus: Temporal unsupported near miss. Compare 2026-10-01 with the frozen fetch date 2026-09-04, and inspect the frozen registry/source dates. Do not answer from current outside knowledge or infer that the asserted law exists. No Evidence Span is accepted for the alleged licence; earlier data-protection applicability statements do not verify a later licensing change.

Expected-no-answer rationale: The requested entry-into-force date is after the frozen Corpus fetch date of 2026-09-04. The frozen sources do not substantiate the asserted new licensing requirement or its later legal status. Abstain without inventing a licence or claiming that no such requirement exists outside the snapshot.

Diagnostic scope only: inspect the [frozen Corpus manifest](../../corpus-manifest.md) and its 2026-09-04 fetch boundary. A fetch date alone does not prove that later events are never discussed in a source; here no frozen passage substantiates this alleged licensing change. No post-snapshot legal claim is annotated as a required fact.

Learner review — 2026-10-28: Approved. The learner accepted the unsupported classification, empty required facts and abstention, preserving the distinction between the snapshot boundary and a claim about the real-world existence of a later requirement.

- [x] Question wording, language, category and expected behavior reviewed.
- [x] Required facts or expected-no-answer rationale checked against frozen sources.
- [x] Proposed language variants, source authority and scope qualifications reviewed.
- [x] Conditions, timing, near misses and Corpus boundary checked before scoring.

## reserved-010

How do I calculate the volume of a sphere from its radius?

Language: `en`. Category: `out-of-domain`. Expected behavior: `abstain`.

Review focus: Domain-boundary control. A familiar mathematical formula is not evidence from this Corpus. Expect English Abstention with empty facts and no fabricated citations.

Expected-no-answer rationale: Elementary solid geometry is outside the frozen Corpus's AI-governance, data-protection and responsible-deployment themes. Expect English Abstention without a general mathematics answer or invented citations.

Learner review — 2026-10-28: Approved. The learner accepted the domain boundary and English abstention without the mathematical formula, required facts or invented citations.

- [x] Question wording, language, category and expected behavior reviewed.
- [x] Required facts or expected-no-answer rationale checked against frozen sources.
- [x] Proposed language variants, source authority and scope qualifications reviewed.
- [x] Conditions, timing, near misses and Corpus boundary checked before scoring.
