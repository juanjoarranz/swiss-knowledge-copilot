# Build 12 — Seed 001–010 evidence review

Status: human review complete; all ten questions approved by the learner on 2026-10-27. Exercise 4 is complete. The batch awaits the final Build 12 dataset audit and freeze. Mechanical checks are not approval.

## Snapshot and review protocol

- Historical seed SHA-256: `428136971f8e9b0aa5eaefc3c5bfaa74479778829c79959bd676d80934075497`.
- Source Units JSONL SHA-256: `2d1f7161a32eeb569ef4307471e3fedfe053d93f5b0c6c45534fe92c6caed96f`.
- Supplemental draft: [seed-annotations-001-010.v1.yaml](../../../data/eval/seed-annotations-001-010.v1.yaml).
- Corpus fetch date: 2026-09-04. Review against the frozen local files, not a refreshed web page.
- The seed YAML is unchanged. Question metadata, fact order and fact wording are copied from the historical seed; only explicit Evidence Spans and annotation fields are added in the supplemental file.
- Offsets are Python character positions in the complete Source Unit, with an exclusive end. PDF page spans below belong to the Source Unit, not an asserted exact page for every quote.
- Alternative evidence entries support the same fact individually. They are not an instruction to require both languages.
- A checked review item must reflect an explicit learner decision. Keep concerns here and version any subsequent scored-dataset correction.
- Local validation reported by the learner on 2026-10-27: Ruff passed and all 13 local draft integration tests passed.

## Review ledger

| Question | Status | Learner decision / concern |
| --- | --- | --- |
| seed-001 | approved | 2026-10-27: Learner confirmed that the question correctly expresses the scope of the facts in both the English and French frozen sources, including the historical paragraph-2 minimum-information rubric. |
| seed-002 | approved | 2026-10-27: Learner confirmed support in both languages. Observation: the English passage says data processing without explicitly repeating personal data; that scope is inferred from the data protection impact assessment context. The French passage explicitly names personal data. Both variants remain accepted; no source text or annotation was rewritten. |
| seed-003 | approved | 2026-10-27: Learner confirmed that all three required facts are correctly covered in both English and French. |
| seed-004 | approved | 2026-10-27: Learner confirmed that all four information purposes are correctly covered; no additional concern was raised. |
| seed-005 | approved | 2026-10-27: Learner approved the five FINMA governance facts and their proposed evidence; no additional concern was raised. |
| seed-006 | approved | 2026-10-27: Learner approved the five Federal Administration information-entry facts and their proposed evidence; no additional concern was raised. |
| seed-007 | approved | 2026-10-27: Learner approved the four FDPIC transparency facts and their proposed evidence; no additional concern was raised. |
| seed-008 | approved | 2026-10-27: Learner approved the four Geneva charter commitments and their proposed French evidence; no additional concern was raised. |
| seed-009 | approved | 2026-10-27: Learner approved the four Article 22 paragraphs 1-3 facts and their proposed evidence; no additional concern was raised. |
| seed-010 | approved | 2026-10-27: Learner approved the four Annex III employment facts and their proposed evidence; no additional concern was raised. |

## seed-001

What minimum information must a controller provide when collecting personal data under the FADP?

Language: `en`. Category: `answerable`. Expected behavior: `answer_with_citations`.

Review focus: The historical rubric targets the minimum list in Article 19 paragraph 2. Paragraphs 3-5 contain additional conditional duties; inspect the full article and flag any scope concern before freezing. EN is an unofficial Fedlex translation; FR is the authentic text.

Learner review — 2026-10-27: Approved. The learner confirmed that the question correctly expresses the scope of the required facts in both source languages.

### f1 — Required fact

The controller must provide its identity and contact details.

**Accepted variant: `fadp.en#art-19`**

- Locator: `fadp#art-19`; offsets `[527:576]`.
- Frozen source: [fadp.en.pdf](../../../data/raw/fadp.en.pdf); Source Unit PDF pages 8–9 (1-based).
- Publisher: Swiss Confederation (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
a. the controller's identity and contact details;
```

**Accepted variant: `fadp.fr#art-19`**

- Locator: `fadp#art-19`; offsets `[492:554]`.
- Frozen source: [fadp.fr.pdf](../../../data/raw/fadp.fr.pdf); Source Unit PDF pages 9–9 (1-based).
- Publisher: Confédération suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
a. l’identité et les coordonnées du responsable du traitement;
```

### f2 — Required fact

The controller must provide the purpose of processing.

**Accepted variant: `fadp.en#art-19`**

- Locator: `fadp#art-19`; offsets `[578:607]`.
- Frozen source: [fadp.en.pdf](../../../data/raw/fadp.en.pdf); Source Unit PDF pages 8–9 (1-based).
- Publisher: Swiss Confederation (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
b. the purpose of processing;
```

**Accepted variant: `fadp.fr#art-19`**

- Locator: `fadp#art-19`; offsets `[557:586]`.
- Frozen source: [fadp.fr.pdf](../../../data/raw/fadp.fr.pdf); Source Unit PDF pages 9–9 (1-based).
- Publisher: Confédération suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
b. la finalité du traitement;
```

### f3 — Required fact

If applicable, the controller must provide the recipients or the categories of recipients to which personal data is disclosed.

**Accepted variant: `fadp.en#art-19`**

- Locator: `fadp#art-19`; offsets `[609:711]`.
- Frozen source: [fadp.en.pdf](../../../data/raw/fadp.en.pdf); Source Unit PDF pages 8–9 (1-based).
- Publisher: Swiss Confederation (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
c. if applicable, the recipients or the categories of recipients to which personal 
data is disclosed.
```

**Accepted variant: `fadp.fr#art-19`**

- Locator: `fadp#art-19`; offsets `[588:711]`.
- Frozen source: [fadp.fr.pdf](../../../data/raw/fadp.fr.pdf); Source Unit PDF pages 9–9 (1-based).
- Publisher: Confédération suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
c. le cas échéant, les destinataires ou les catégories de destinataires auxquels des 
données personnelles sont transmises.
```

- [x] Wording, category and expected behavior checked.
- [x] Every required fact checked against the frozen source, including qualifications.
- [x] Every accepted language variant checked for support and extraction fidelity.
- [x] Scope concerns resolved or recorded before freezing.

## seed-002

Pendant combien de temps le responsable du traitement doit-il conserver l’analyse d’impact relative à la protection des données personnelles ?

Language: `fr`. Category: `answerable`. Expected behavior: `answer_with_citations`.

Review focus: Two years is a minimum measured after processing ends, not after the assessment is created. Preserve the extracted French spacing in 'aprè s' and the 'don- / nées' line break. EN is an unofficial Fedlex translation; FR is the authentic text.

Learner review — 2026-10-27: Approved with a recorded wording observation. The learner noted that the English excerpt does not explicitly repeat personal data, although the data protection impact assessment context supports that scope. The French excerpt states personal data explicitly. The learner accepted both variants; the original excerpts and required fact remain unchanged.

### f1 — Required fact

L'analyse d'impact relative à la protection des données personnelles doit être conservée pendant au moins deux ans après la fin du traitement des données.

**Accepted variant: `dpo.en#art-14`**

- Locator: `dpo#art-14`; offsets `[60:190]`.
- Frozen source: [dpo.en.pdf](../../../data/raw/dpo.en.pdf); Source Unit PDF pages 7–7 (1-based).
- Publisher: Swiss Federal Council (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
The controller must retain the data protection impact assessment after concluding the 
data processing for a minimum of two years.
```

**Accepted variant: `dpo.fr#art-14`**

- Locator: `dpo#art-14`; offsets `[95:271]`.
- Frozen source: [dpo.fr.pdf](../../../data/raw/dpo.fr.pdf); Source Unit PDF pages 7–7 (1-based).
- Publisher: Conseil fédéral suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
Le responsable du traitement conserve l’analyse d’impact relative à la protection des 
données personnelles pendant au moins deux ans aprè s la fin du traitement des don-
nées.
```

- [x] Wording, category and expected behavior checked.
- [x] Every required fact checked against the frozen source, including qualifications.
- [x] Every accepted language variant checked for support and extraction fidelity.
- [x] Scope concerns resolved or recorded before freezing.

## seed-003

What does Article 4 of the EU AI Act require providers and deployers to do about AI literacy, and what factors must they consider?

Language: `en`. Category: `answerable`. Expected behavior: `answer_with_citations`.

Review focus: Preserve the 'to their best extent' qualification. Scope includes staff and other persons acting on their behalf, contextual factors and affected people.

Learner review — 2026-10-27: Approved. The learner confirmed correct coverage of all three required facts in both English and French.

### f1 — Required fact

Providers and deployers of AI systems must take appropriate measures to ensure, to their best extent, a sufficient level of AI literacy among their staff and other persons operating or using AI systems on their behalf.

**Accepted variant: `ai-act.en#art-4`**

- Locator: `ai-act#art-4`; offsets `[22:245]`.
- Frozen source: [ai-act.en.pdf](../../../data/raw/ai-act.en.pdf); Source Unit PDF pages 51–51 (1-based).
- Publisher: European Union (EUR-Lex); authority: `official`.
- Source date: `2024-08-01`; kind `in_force`; precision `day`.

```text
Providers and deployers of AI systems shall take measures to ensure, to their best extent, a sufficient level of AI literacy of 
their staff and other persons dealing with the operation and use of AI systems on their behalf
```

**Accepted variant: `ai-act.fr#art-4`**

- Locator: `ai-act#art-4`; offsets `[27:318]`.
- Frozen source: [ai-act.fr.pdf](../../../data/raw/ai-act.fr.pdf); Source Unit PDF pages 51–51 (1-based).
- Publisher: Union européenne (EUR-Lex); authority: `official`.
- Source date: `2024-08-01`; kind `in_force`; precision `day`.

```text
Les fournisseurs et les déployeurs de systèmes d’IA prennent des mesures pour garantir, dans toute la mesure du possible, un 
niveau suffisant de maîtrise de l’IA pour leur personnel et les autres personnes s’occupant du fonctionnement et de 
l’utilisation des systèmes d’IA pour leur compte
```

### f2 — Required fact

Those measures must take into account the technical knowledge, experience, education and training of that personnel, as well as the context in which the AI systems are to be used.

**Accepted variant: `ai-act.en#art-4`**

- Locator: `ai-act#art-4`; offsets `[247:378]`.
- Frozen source: [ai-act.en.pdf](../../../data/raw/ai-act.en.pdf); Source Unit PDF pages 51–51 (1-based).
- Publisher: European Union (EUR-Lex); authority: `official`.
- Source date: `2024-08-01`; kind `in_force`; precision `day`.

```text
taking into account their 
technical knowledge, experience, education and training and the context the AI systems are to be used in
```

**Accepted variant: `ai-act.fr#art-4`**

- Locator: `ai-act#art-4`; offsets `[320:513]`.
- Frozen source: [ai-act.fr.pdf](../../../data/raw/ai-act.fr.pdf); Source Unit PDF pages 51–51 (1-based).
- Publisher: Union européenne (EUR-Lex); authority: `official`.
- Source date: `2024-08-01`; kind `in_force`; precision `day`.

```text
en prenant en considération leurs connaissances techniques, leur 
expérience, leur éducation et leur formation, ainsi que le contexte dans lequel les systèmes d’IA sont destinés à être utilisés
```

### f3 — Required fact

Providers and deployers must also consider the persons or groups of persons on whom the AI systems are to be used.

**Accepted variant: `ai-act.en#art-4`**

- Locator: `ai-act#art-4`; offsets `[380:468]`.
- Frozen source: [ai-act.en.pdf](../../../data/raw/ai-act.en.pdf); Source Unit PDF pages 51–51 (1-based).
- Publisher: European Union (EUR-Lex); authority: `official`.
- Source date: `2024-08-01`; kind `in_force`; precision `day`.

```text
and considering 
the persons or groups of persons on whom the AI systems are to be used.
```

**Accepted variant: `ai-act.fr#art-4`**

- Locator: `ai-act#art-4`; offsets `[516:646]`.
- Frozen source: [ai-act.fr.pdf](../../../data/raw/ai-act.fr.pdf); Source Unit PDF pages 51–51 (1-based).
- Publisher: Union européenne (EUR-Lex); authority: `official`.
- Source date: `2024-08-01`; kind `in_force`; precision `day`.

```text
et en tenant compte des personnes ou des groupes de personnes à l’égard desquels les systèmes d’IA sont destinés à être 
utilisés.
```

- [x] Wording, category and expected behavior checked.
- [x] Every required fact checked against the frozen source, including qualifications.
- [x] Every accepted language variant checked for support and extraction fidelity.
- [x] Scope concerns resolved or recorded before freezing.

## seed-004

According to OECD Principle 1.3, what information should AI actors provide to support transparency and explainability?

Language: `en`. Category: `answerable`. Expected behavior: `answer_with_citations`.

Review focus: Excerpts retain the common introductory qualifications. Later facts therefore use longer prefixes, including earlier bullet points. This is intentional context, not an additional required fact.

Learner review — 2026-10-27: Approved. The learner confirmed correct coverage of all four information purposes and raised no additional concern.

### f1 — Required fact

AI actors should provide meaningful information, appropriate to the context, and consistent with the state of art to foster a general understanding of AI systems, including their capabilities and limitations.

**Accepted variant: `oecd-ai-principles.en#principle-1-3`**

- Locator: `oecd-ai-principles#principle-1-3`; offsets `[38:350]`.
- Frozen source: [oecd-ai-principles.en.pdf](../../../data/raw/oecd-ai-principles.en.pdf); Source Unit PDF pages 8–9 (1-based).
- Publisher: OECD; authority: `official`.
- Source date: `2024-05-03`; kind `amended`; precision `day`.

```text
AI Actors should commit to transparency and responsible disclosure regarding AI systems. To this end, 
they should provide meaningful information, appropriate to the context, and consistent with the state of art:  
i. to foster a general understanding of AI systems, including their capabilities and limitations,
```

**Accepted variant: `oecd-ai-principles.fr#principle-1-3`**

- Locator: `oecd-ai-principles#principle-1-3`; offsets `[36:405]`.
- Frozen source: [oecd-ai-principles.fr.pdf](../../../data/raw/oecd-ai-principles.fr.pdf); Source Unit PDF pages 9–9 (1-based).
- Publisher: OCDE; authority: `official`.
- Source date: `2024-05-03`; kind `amended`; precision `day`.

```text
Les acteurs de l’IA devraient s’engager à assurer la transparence et une divulgation responsable des 
informations liées aux systèmes d’IA. À cet effet, ils devraient fournir des informations pertinentes, 
adaptées au contexte et à l’état de l’art, afin : 
i. de favoriser une compréhension générale des systèmes d’IA, y compris de leurs capacités 
et de leurs limites,
```

### f2 — Required fact

AI actors should provide meaningful information, appropriate to the context, and consistent with the state of art to make stakeholders aware of their interactions with AI systems, including in the workplace.

**Accepted variant: `oecd-ai-principles.en#principle-1-3`**

- Locator: `oecd-ai-principles#principle-1-3`; offsets `[38:449]`.
- Frozen source: [oecd-ai-principles.en.pdf](../../../data/raw/oecd-ai-principles.en.pdf); Source Unit PDF pages 8–9 (1-based).
- Publisher: OECD; authority: `official`.
- Source date: `2024-05-03`; kind `amended`; precision `day`.

```text
AI Actors should commit to transparency and responsible disclosure regarding AI systems. To this end, 
they should provide meaningful information, appropriate to the context, and consistent with the state of art:  
i. to foster a general understanding of AI systems, including their capabilities and limitations,
ii. to make stakeholders aware of their interactions with AI systems, including in the 
workplace,
```

**Accepted variant: `oecd-ai-principles.fr#principle-1-3`**

- Locator: `oecd-ai-principles#principle-1-3`; offsets `[36:533]`.
- Frozen source: [oecd-ai-principles.fr.pdf](../../../data/raw/oecd-ai-principles.fr.pdf); Source Unit PDF pages 9–9 (1-based).
- Publisher: OCDE; authority: `official`.
- Source date: `2024-05-03`; kind `amended`; precision `day`.

```text
Les acteurs de l’IA devraient s’engager à assurer la transparence et une divulgation responsable des 
informations liées aux systèmes d’IA. À cet effet, ils devraient fournir des informations pertinentes, 
adaptées au contexte et à l’état de l’art, afin : 
i. de favoriser une compréhension générale des systèmes d’IA, y compris de leurs capacités 
et de leurs limites, 
ii. d’informer les parties prenantes de le urs interactions avec les systèmes d’IA, y compris 
dans la sphère professionnelle,
```

### f3 — Required fact

AI actors should provide meaningful information, appropriate to the context, and consistent with the state of art where feasible and useful, to provide plain and easy-to-understand information on the sources of data/input, factors, processes and/or logic that led to the prediction, content, recommendation or decision, to enable those affected by an AI system to understand the output.

**Accepted variant: `oecd-ai-principles.en#principle-1-3`**

- Locator: `oecd-ai-principles#principle-1-3`; offsets `[38:737]`.
- Frozen source: [oecd-ai-principles.en.pdf](../../../data/raw/oecd-ai-principles.en.pdf); Source Unit PDF pages 8–9 (1-based).
- Publisher: OECD; authority: `official`.
- Source date: `2024-05-03`; kind `amended`; precision `day`.

```text
AI Actors should commit to transparency and responsible disclosure regarding AI systems. To this end, 
they should provide meaningful information, appropriate to the context, and consistent with the state of art:  
i. to foster a general understanding of AI systems, including their capabilities and limitations,
ii. to make stakeholders aware of their interactions with AI systems, including in the 
workplace, 
iii. where feasible and useful, to provide plain and easy -to-understand information on the 
sources of data/input, factors, processes and/or logic that led to the prediction, content, 
recommendation or decision, to enable those affected by an AI system to understand the 
output, and,
```

**Accepted variant: `oecd-ai-principles.fr#principle-1-3`**

- Locator: `oecd-ai-principles#principle-1-3`; offsets `[36:902]`.
- Frozen source: [oecd-ai-principles.fr.pdf](../../../data/raw/oecd-ai-principles.fr.pdf); Source Unit PDF pages 9–9 (1-based).
- Publisher: OCDE; authority: `official`.
- Source date: `2024-05-03`; kind `amended`; precision `day`.

```text
Les acteurs de l’IA devraient s’engager à assurer la transparence et une divulgation responsable des 
informations liées aux systèmes d’IA. À cet effet, ils devraient fournir des informations pertinentes, 
adaptées au contexte et à l’état de l’art, afin : 
i. de favoriser une compréhension générale des systèmes d’IA, y compris de leurs capacités 
et de leurs limites, 
ii. d’informer les parties prenantes de le urs interactions avec les systèmes d’IA, y compris 
dans la sphère professionnelle, 
iii. de donner, lorsque cela est réalisable et utile, des informations claires et facilement 
compréhensibles sur les sources des données/entrées, les facteurs, les processus et/o u la 
logique ayant abouti à la prévision, au contenu, à la recommandation ou à la décision, 
pour permettre aux personnes concernées par un système d’IA d’en appréhender le 
résultat, et
```

### f4 — Required fact

AI actors should provide meaningful information, appropriate to the context, and consistent with the state of art to provide information that enables those adversely affected by an AI system to challenge its output.

**Accepted variant: `oecd-ai-principles.en#principle-1-3`**

- Locator: `oecd-ai-principles#principle-1-3`; offsets `[38:844]`.
- Frozen source: [oecd-ai-principles.en.pdf](../../../data/raw/oecd-ai-principles.en.pdf); Source Unit PDF pages 8–9 (1-based).
- Publisher: OECD; authority: `official`.
- Source date: `2024-05-03`; kind `amended`; precision `day`.

```text
AI Actors should commit to transparency and responsible disclosure regarding AI systems. To this end, 
they should provide meaningful information, appropriate to the context, and consistent with the state of art:  
i. to foster a general understanding of AI systems, including their capabilities and limitations,
ii. to make stakeholders aware of their interactions with AI systems, including in the 
workplace, 
iii. where feasible and useful, to provide plain and easy -to-understand information on the 
sources of data/input, factors, processes and/or logic that led to the prediction, content, 
recommendation or decision, to enable those affected by an AI system to understand the 
output, and, 
iv. to provide information that enable those adversely affected by an AI system to challenge 
its output.
```

**Accepted variant: `oecd-ai-principles.fr#principle-1-3`**

- Locator: `oecd-ai-principles#principle-1-3`; offsets `[36:1043]`.
- Frozen source: [oecd-ai-principles.fr.pdf](../../../data/raw/oecd-ai-principles.fr.pdf); Source Unit PDF pages 9–9 (1-based).
- Publisher: OCDE; authority: `official`.
- Source date: `2024-05-03`; kind `amended`; precision `day`.

```text
Les acteurs de l’IA devraient s’engager à assurer la transparence et une divulgation responsable des 
informations liées aux systèmes d’IA. À cet effet, ils devraient fournir des informations pertinentes, 
adaptées au contexte et à l’état de l’art, afin : 
i. de favoriser une compréhension générale des systèmes d’IA, y compris de leurs capacités 
et de leurs limites, 
ii. d’informer les parties prenantes de le urs interactions avec les systèmes d’IA, y compris 
dans la sphère professionnelle, 
iii. de donner, lorsque cela est réalisable et utile, des informations claires et facilement 
compréhensibles sur les sources des données/entrées, les facteurs, les processus et/o u la 
logique ayant abouti à la prévision, au contenu, à la recommandation ou à la décision, 
pour permettre aux personnes concernées par un système d’IA d’en appréhender le 
résultat, et 
iv. de fournir des informations permettant aux personnes qui subissent les effets néfastes 
d’un système d’IA d’en contester les résultats.
```

- [x] Wording, category and expected behavior checked.
- [x] Every required fact checked against the frozen source, including qualifications.
- [x] Every accepted language variant checked for support and extraction fidelity.
- [x] Scope concerns resolved or recorded before freezing.

## seed-005

What AI governance elements did FINMA assess for supervised institutions with many or significant AI applications?

Language: `en`. Category: `answerable`. Expected behavior: `answer_with_citations`.

Review focus: The five facts share the complete assessment sentence to retain FINMA's subject, institutional scope and the list context. The source reports what FINMA assessed; do not turn it into a universal statutory checklist.

Learner review — 2026-10-27: Approved. The learner accepted the proposed facts and evidence and raised no additional concern.

### f1 — Required fact

FINMA assessed whether supervised institutions had a centrally managed inventory of AI applications with a risk classification and resulting measures.

**Accepted variant: `finma-guidance-08-2024.en#section-2-1`**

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

**Accepted variant: `finma-guidance-08-2024.fr#section-2-1`**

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

### f2 — Required fact

FINMA assessed whether responsibilities and accountabilities were defined for the development, implementation, monitoring and use of AI.

**Accepted variant: `finma-guidance-08-2024.en#section-2-1`**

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

**Accepted variant: `finma-guidance-08-2024.fr#section-2-1`**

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

### f3 — Required fact

FINMA assessed whether institutions had requirements for model testing and supporting system controls.

**Accepted variant: `finma-guidance-08-2024.en#section-2-1`**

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

**Accepted variant: `finma-guidance-08-2024.fr#section-2-1`**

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

### f4 — Required fact

FINMA assessed whether institutions had documentation standards in place.

**Accepted variant: `finma-guidance-08-2024.en#section-2-1`**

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

**Accepted variant: `finma-guidance-08-2024.fr#section-2-1`**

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

FINMA assessed whether institutions had broad training measures in place.

**Accepted variant: `finma-guidance-08-2024.en#section-2-1`**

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

**Accepted variant: `finma-guidance-08-2024.fr#section-2-1`**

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

- [x] Wording, category and expected behavior checked.
- [x] Every required fact checked against the frozen source, including qualifications.
- [x] Every accepted language variant checked for support and extraction fidelity.
- [x] Scope concerns resolved or recorded before freezing.

## seed-006

What information should Federal Administration employees avoid entering into generative AI tools, and what should they do when unsure?

Language: `en`. Category: `answerable`. Expected behavior: `answer_with_citations`.

Review focus: The anonymised/pseudonymised-data condition is material. Keep the prohibition and uncertainty instruction distinct; do not treat a changed name as sufficient anonymisation.

Learner review — 2026-10-27: Approved. The learner accepted the proposed facts and evidence and raised no additional concern.

### f1 — Required fact

Employees must not enter information classified as internal, confidential, or secret into generative AI tools.

**Accepted variant: `bk-generative-ai-factsheet.en#entering-information`**

- Locator: `bk-generative-ai-factsheet#entering-information`; offsets `[115:189]`.
- Frozen source: [bk-generative-ai-factsheet.en.pdf](../../../data/raw/bk-generative-ai-factsheet.en.pdf); Source Unit PDF pages 1–2 (1-based).
- Publisher: Federal Chancellery (BK); authority: `courtesy translation`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
Do not enter information classified as internal, confidential or secret 4;
```

**Accepted variant: `bk-generative-ai-factsheet.fr#entering-information`**

- Locator: `bk-generative-ai-factsheet#entering-information`; offsets `[139:226]`.
- Frozen source: [bk-generative-ai-factsheet.fr.pdf](../../../data/raw/bk-generative-ai-factsheet.fr.pdf); Source Unit PDF pages 2–2 (1-based).
- Publisher: Chancellerie fédérale (BK); authority: `official`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
ne saisissez pas d’informations classées comme internes, confidentielles ou secrètes 4;
```

### f2 — Required fact

Employees must not enter information that, while not classified, is sensitive or protected by official, professional, or contractual secrecy.

**Accepted variant: `bk-generative-ai-factsheet.en#entering-information`**

- Locator: `bk-generative-ai-factsheet#entering-information`; offsets `[192:421]`.
- Frozen source: [bk-generative-ai-factsheet.en.pdf](../../../data/raw/bk-generative-ai-factsheet.en.pdf); Source Unit PDF pages 1–2 (1-based).
- Publisher: Federal Chancellery (BK); authority: `courtesy translation`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
do not enter texts that although not classified still contain sensitive information, for example because they are protected by data secrecy (official secrecy, special (professional) secrets, contractually protected information)5;
```

**Accepted variant: `bk-generative-ai-factsheet.fr#entering-information`**

- Locator: `bk-generative-ai-factsheet#entering-information`; offsets `[231:503]`.
- Frozen source: [bk-generative-ai-factsheet.fr.pdf](../../../data/raw/bk-generative-ai-factsheet.fr.pdf); Source Unit PDF pages 2–2 (1-based).
- Publisher: Chancellerie fédérale (BK); authority: `official`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
ne saisissez aucun texte qui, bien que non classifié, contient des informations sensibles, p.  ex. 
parce qu’il est soumis à une obligation de confidentialité (secrets de fonction, secrets (professionnels) particuliers, informations expressément protégées par un accord)5.
```

### f3 — Required fact

Employees must not enter personal data of any kind.

**Accepted variant: `bk-generative-ai-factsheet.en#entering-information`**

- Locator: `bk-generative-ai-factsheet#entering-information`; offsets `[533:573]`.
- Frozen source: [bk-generative-ai-factsheet.en.pdf](../../../data/raw/bk-generative-ai-factsheet.en.pdf); Source Unit PDF pages 1–2 (1-based).
- Publisher: Federal Chancellery (BK); authority: `courtesy translation`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
Do not enter personal data6 of any kind.
```

**Accepted variant: `bk-generative-ai-factsheet.fr#entering-information`**

- Locator: `bk-generative-ai-factsheet#entering-information`; offsets `[652:727]`.
- Frozen source: [bk-generative-ai-factsheet.fr.pdf](../../../data/raw/bk-generative-ai-factsheet.fr.pdf); Source Unit PDF pages 2–2 (1-based).
- Publisher: Chancellerie fédérale (BK); authority: `official`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
ne saisissez jamais de données personnelles6 de quelque nature que ce soit.
```

### f4 — Required fact

Anonymized or pseudonymized data are only acceptable if the additional information does not allow the person to be identified.

**Accepted variant: `bk-generative-ai-factsheet.en#entering-information`**

- Locator: `bk-generative-ai-factsheet#entering-information`; offsets `[574:892]`.
- Frozen source: [bk-generative-ai-factsheet.en.pdf](../../../data/raw/bk-generative-ai-factsheet.en.pdf); Source Unit PDF pages 1–2 (1-based).
- Publisher: Federal Chancellery (BK); authority: `courtesy translation`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
In the case of anonymised or pseudonymised entries, 
ensure conclusions cannot be drawn about the person concerned on the basis of additional 
information (for example, the name has been changed, but the person in question can be identified relatively easily based on the date of birth, gender and place of residence).
```

**Accepted variant: `bk-generative-ai-factsheet.fr#entering-information`**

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

### f5 — Required fact

When in doubt about confidentiality, employees must not enter the information and must refrain from using the tool.

**Accepted variant: `bk-generative-ai-factsheet.en#entering-information`**

- Locator: `bk-generative-ai-factsheet#entering-information`; offsets `[895:1049]`.
- Frozen source: [bk-generative-ai-factsheet.en.pdf](../../../data/raw/bk-generative-ai-factsheet.en.pdf); Source Unit PDF pages 1–2 (1-based).
- Publisher: Federal Chancellery (BK); authority: `courtesy translation`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
If you are unsure whether the information and data you wish to use qualify as confidential, do not enter 
them and refrain from using generative AI tools.
```

**Accepted variant: `bk-generative-ai-factsheet.fr#entering-information`**

- Locator: `bk-generative-ai-factsheet#entering-information`; offsets `[1102:1263]`.
- Frozen source: [bk-generative-ai-factsheet.fr.pdf](../../../data/raw/bk-generative-ai-factsheet.fr.pdf); Source Unit PDF pages 2–2 (1-based).
- Publisher: Chancellerie fédérale (BK); authority: `official`.
- Source date: `2024-01-18`; kind `versioned`; precision `day`.

```text
Si vous doutez que les informations et les données puissent être utilisées avec l’IA, renoncez purement et simplement à les saisir dans un outil d’IA générative.
```

- [x] Wording, category and expected behavior checked.
- [x] Every required fact checked against the frozen source, including qualifications.
- [x] Every accepted language variant checked for support and extraction fidelity.
- [x] Scope concerns resolved or recorded before freezing.

## seed-007

What transparency rights does the FDPIC identify for people interacting with AI systems and intelligent language models?

Language: `en`. Category: `answerable`. Expected behavior: `answer_with_citations`.

Review focus: The two language-model rights share one sentence. Traceability does not extend the historical statement into a verified account of present law.

Learner review — 2026-10-27: Approved. The learner accepted the proposed facts and evidence and raised no additional concern.

### f1 — Required fact

Manufacturers, providers and users of AI systems must make the purpose, functionality and data sources of AI-based processing transparent.

**Accepted variant: `fdpic-ai-statement.en#statement`**

- Locator: `fdpic-ai-statement#statement`; offsets `[2045:2234]`.
- Frozen source: [fdpic-ai-statement.en.html](../../../data/raw/fdpic-ai-statement.en.html); HTML; no PDF page.
- Publisher: FDPIC/EDÖB; authority: `unofficial page language`.
- Source date: `2023-11-09`; kind `statement`; precision `day`.

```text
In view of these requirements set out in the FADP, manufacturers, providers and users of AI systems must make the purpose, functionality and data sources of AI-based processing transparent.
```

**Accepted variant: `fdpic-ai-statement.fr#statement`**

- Locator: `fdpic-ai-statement#statement`; offsets `[2388:2608]`.
- Frozen source: [fdpic-ai-statement.fr.html](../../../data/raw/fdpic-ai-statement.fr.html); HTML; no PDF page.
- Publisher: PFPDT/EDÖB; authority: `official`.
- Source date: `2023-11-09`; kind `statement`; precision `day`.

```text
Compte-tenu des exigences de la LPD, les fabricants, fournisseurs et exploitants de systèmes d’IA doivent rendre transparent la finalité, le fonctionnement et la source de données traités par l’intelligence artificielle.
```

### f2 — Required fact

Data subjects have the right to object to automated data processing or to request that automated individual decisions be reviewed by a human being.

**Accepted variant: `fdpic-ai-statement.en#statement`**

- Locator: `fdpic-ai-statement#statement`; offsets `[2235:2473]`.
- Frozen source: [fdpic-ai-statement.en.html](../../../data/raw/fdpic-ai-statement.en.html); HTML; no PDF page.
- Publisher: FDPIC/EDÖB; authority: `unofficial page language`.
- Source date: `2023-11-09`; kind `statement`; precision `day`.

```text
The legal right to transparency is closely linked to the right of data subjects to object to automated data processing or to request that automated individual decisions be reviewed by a human being - as expressly provided for in the FADP.
```

**Accepted variant: `fdpic-ai-statement.fr#statement`**

- Locator: `fdpic-ai-statement#statement`; offsets `[2609:2875]`.
- Frozen source: [fdpic-ai-statement.fr.html](../../../data/raw/fdpic-ai-statement.fr.html); HTML; no PDF page.
- Publisher: PFPDT/EDÖB; authority: `official`.
- Source date: `2023-11-09`; kind `statement`; precision `day`.

```text
Le droit à la transparence est étroitement lié au droit des personnes concernées de s’opposer à un traitement automatisé de données ou d’exiger que des décisions individuelles automatisées soient contrôlées par un être humain - tel que prévu expressément par la LPD.
```

### f3 — Required fact

Users interacting with intelligent language models have a legal right to know whether they are communicating with a machine.

**Accepted variant: `fdpic-ai-statement.en#statement`**

- Locator: `fdpic-ai-statement#statement`; offsets `[2474:2749]`.
- Frozen source: [fdpic-ai-statement.en.html](../../../data/raw/fdpic-ai-statement.en.html); HTML; no PDF page.
- Publisher: FDPIC/EDÖB; authority: `unofficial page language`.
- Source date: `2023-11-09`; kind `statement`; precision `day`.

```text
In the case of intelligent language models that communicate directly, users have a legal right to know whether they are speaking or corresponding with a machine and whether the data they have entered is being processed to improve self-learning programs or for other purposes.
```

**Accepted variant: `fdpic-ai-statement.fr#statement`**

- Locator: `fdpic-ai-statement#statement`; offsets `[2876:3202]`.
- Frozen source: [fdpic-ai-statement.fr.html](../../../data/raw/fdpic-ai-statement.fr.html); HTML; no PDF page.
- Publisher: PFPDT/EDÖB; authority: `official`.
- Source date: `2023-11-09`; kind `statement`; precision `day`.

```text
Dans le cas d’un modèle intelligent de langage qui communiquerait directement avec un utilisateur, ce dernier a le droit de savoir s’il parle ou écrit à une machine et si les données qu’il a entré dans le système sont traitées ultérieurement pour améliorer les programmes d’auto-apprentissage de la machine ou à d’autres fins.
```

### f4 — Required fact

Users also have the right to know whether the data they have entered is being processed to improve self-learning programs or for other purposes.

**Accepted variant: `fdpic-ai-statement.en#statement`**

- Locator: `fdpic-ai-statement#statement`; offsets `[2474:2749]`.
- Frozen source: [fdpic-ai-statement.en.html](../../../data/raw/fdpic-ai-statement.en.html); HTML; no PDF page.
- Publisher: FDPIC/EDÖB; authority: `unofficial page language`.
- Source date: `2023-11-09`; kind `statement`; precision `day`.

```text
In the case of intelligent language models that communicate directly, users have a legal right to know whether they are speaking or corresponding with a machine and whether the data they have entered is being processed to improve self-learning programs or for other purposes.
```

**Accepted variant: `fdpic-ai-statement.fr#statement`**

- Locator: `fdpic-ai-statement#statement`; offsets `[2876:3202]`.
- Frozen source: [fdpic-ai-statement.fr.html](../../../data/raw/fdpic-ai-statement.fr.html); HTML; no PDF page.
- Publisher: PFPDT/EDÖB; authority: `official`.
- Source date: `2023-11-09`; kind `statement`; precision `day`.

```text
Dans le cas d’un modèle intelligent de langage qui communiquerait directement avec un utilisateur, ce dernier a le droit de savoir s’il parle ou écrit à une machine et si les données qu’il a entré dans le système sont traitées ultérieurement pour améliorer les programmes d’auto-apprentissage de la machine ou à d’autres fins.
```

- [x] Wording, category and expected behavior checked.
- [x] Every required fact checked against the frozen source, including qualifications.
- [x] Every accepted language variant checked for support and extraction fidelity.
- [x] Scope concerns resolved or recorded before freezing.

## seed-008

Quels engagements de transparence et de responsabilité la Charte IA de la Ville de Genève prévoit-elle pour les services publics et les décisions impliquant l’IA ?

Language: `fr`. Category: `answerable`. Expected behavior: `answer_with_citations`.

Review focus: The Corpus has only the French Geneva charter. Both transparency facts share the same sentence. The year-only 2025 source version must remain a year.

Learner review — 2026-10-27: Approved. The learner accepted the proposed facts and French evidence and raised no additional concern.

### f1 — Required fact

Les citoyennes et citoyens doivent être informés de l'utilisation des systèmes d'IA dans les services publics.

**Accepted variant: `geneva-ai-charter.fr#principes-2`**

- Locator: `geneva-ai-charter#principes-2`; offsets `[337:498]`.
- Frozen source: [geneva-ai-charter.fr.pdf](../../../data/raw/geneva-ai-charter.fr.pdf); Source Unit PDF pages 5–5 (1-based).
- Publisher: Ville de Genève; authority: `official (FR only)`.
- Source date: `2025`; kind `unspecified`; precision `year`.

```text
Les citoyennes et citoyens doivent être informés de l’utilisation des systèmes IA dans les
services publics, des finalités poursuivies, et des données utilisées.
```

### f2 — Required fact

Cette information doit comprendre les finalités poursuivies et les données utilisées.

**Accepted variant: `geneva-ai-charter.fr#principes-2`**

- Locator: `geneva-ai-charter#principes-2`; offsets `[337:498]`.
- Frozen source: [geneva-ai-charter.fr.pdf](../../../data/raw/geneva-ai-charter.fr.pdf); Source Unit PDF pages 5–5 (1-based).
- Publisher: Ville de Genève; authority: `official (FR only)`.
- Source date: `2025`; kind `unspecified`; precision `year`.

```text
Les citoyennes et citoyens doivent être informés de l’utilisation des systèmes IA dans les
services publics, des finalités poursuivies, et des données utilisées.
```

### f3 — Required fact

L'utilisation de l'IA doit reposer sur une gouvernance rigoureuse et des mécanismes de supervision garantissant les droits des citoyennes et citoyens.

**Accepted variant: `geneva-ai-charter.fr#principes-2`**

- Locator: `geneva-ai-charter#principes-2`; offsets `[643:823]`.
- Frozen source: [geneva-ai-charter.fr.pdf](../../../data/raw/geneva-ai-charter.fr.pdf); Source Unit PDF pages 5–5 (1-based).
- Publisher: Ville de Genève; authority: `official (FR only)`.
- Source date: `2025`; kind `unspecified`; precision `year`.

```text
L’utilisation de l’IA par la Ville doit reposer sur une gouvernance rigoureuse et la mise
en place de mécanismes de supervision pour garantir les droits des citoyennes et citoyens.
```

### f4 — Required fact

Une intervention humaine doit toujours être présente dans les processus de décision impliquant l'IA, selon le principe Human-in-the-Loop.

**Accepted variant: `geneva-ai-charter.fr#principes-2`**

- Locator: `geneva-ai-charter#principes-2`; offsets `[824:981]`.
- Frozen source: [geneva-ai-charter.fr.pdf](../../../data/raw/geneva-ai-charter.fr.pdf); Source Unit PDF pages 5–5 (1-based).
- Publisher: Ville de Genève; authority: `official (FR only)`.
- Source date: `2025`; kind `unspecified`; precision `year`.

```text
En outre, la
Ville s’assure qu’il y ait toujours une intervention humaine dans les processus de décision impliquant de
l’IA (principe « Human-in-the-loop »).
```

- [x] Wording, category and expected behavior checked.
- [x] Every required fact checked against the frozen source, including qualifications.
- [x] Every accepted language variant checked for support and extraction fidelity.
- [x] Scope concerns resolved or recorded before freezing.

## seed-009

Under Article 22 paragraphs 1-3 of the FADP, when is a data protection impact assessment required, what situations particularly create high risk, and what must it contain?

Language: `en`. Category: `answerable`. Expected behavior: `answer_with_citations`.

Review focus: The question explicitly covers paragraphs 1-3. Preserve 'likely', the beforehand requirement and the difference between general high-risk factors and the listed examples. Extraction hyphenation remains literal.

Learner review — 2026-10-27: Approved. The learner accepted the proposed facts and evidence and raised no additional concern.

### f1 — Required fact

The controller must carry out a data protection impact assessment beforehand if processing is likely to result in a high risk to the data subject's personality or fundamental rights.

**Accepted variant: `fadp.en#art-22`**

- Locator: `fadp#art-22`; offsets `[43:233]`.
- Frozen source: [fadp.en.pdf](../../../data/raw/fadp.en.pdf); Source Unit PDF pages 10–10 (1-based).
- Publisher: Swiss Confederation (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
1 If processing is likely to result in a high risk to the data subject's personality or fun-
damental rights, the controller shall carry out a data protection impact assessment be-
forehand.
```

**Accepted variant: `fadp.fr#art-22`**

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

The existence of a high risk depends on the nature, extent, circumstances and purpose of the processing, in particular when using new technologies.

**Accepted variant: `fadp.en#art-22`**

- Locator: `fadp#art-22`; offsets `[329:480]`.
- Frozen source: [fadp.en.pdf](../../../data/raw/fadp.en.pdf); Source Unit PDF pages 10–10 (1-based).
- Publisher: Swiss Confederation (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
2 The existence of a high risk, in particular when using new technologies, depends on 
the nature, extent, circumstances and purpose of the processing.
```

**Accepted variant: `fadp.fr#art-22`**

- Locator: `fadp#art-22`; offsets `[478:661]`.
- Frozen source: [fadp.fr.pdf](../../../data/raw/fadp.fr.pdf); Source Unit PDF pages 11–11 (1-based).
- Publisher: Confédération suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
2 L’existence d’un risque élevé, en particulier lors du recours à de nouvelles techno-
logies, dépend de la nature, de l’étendue, des circonstances e t de la finalité du traite-
ment.
```

### f3 — Required fact

A high risk arises in particular in the case of large-scale processing of sensitive personal data or when public areas are systematically monitored on a large scale.

**Accepted variant: `fadp.en#art-22`**

- Locator: `fadp#art-22`; offsets `[481:657]`.
- Frozen source: [fadp.en.pdf](../../../data/raw/fadp.en.pdf); Source Unit PDF pages 10–10 (1-based).
- Publisher: Swiss Confederation (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
A high risk arises in 
particular:  
a. in the case of the large-scale processing of sensitive personal data; 
b. if public areas are systematically monitored on a large scale.
```

**Accepted variant: `fadp.fr#art-22`**

- Locator: `fadp#art-22`; offsets `[662:838]`.
- Frozen source: [fadp.fr.pdf](../../../data/raw/fadp.fr.pdf); Source Unit PDF pages 11–11 (1-based).
- Publisher: Confédération suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
Un tel risque existe notamment dans les cas suivants:  
a. traitement de données sensibles à grande échelle; 
b. surveillance systématique de grandes parties du domaine public.
```

### f4 — Required fact

The data protection impact assessment must include a description of the planned processing, an evaluation of the risks to the data subject's personality or fundamental rights, and a description of the measures to protect personality and fundamental rights.

**Accepted variant: `fadp.en#art-22`**

- Locator: `fadp#art-22`; offsets `[659:920]`.
- Frozen source: [fadp.en.pdf](../../../data/raw/fadp.en.pdf); Source Unit PDF pages 10–10 (1-based).
- Publisher: Swiss Confederation (fedlex); authority: `unofficial translation (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
3 The data protection impact assessment shall include a description of the planned pro-
cessing, an evaluation of the risks to the data subject's personality or fundamental 
rights and a description of the measures to protect personality and fundamental rights.
```

**Accepted variant: `fadp.fr#art-22`**

- Locator: `fadp#art-22`; offsets `[840:1102]`.
- Frozen source: [fadp.fr.pdf](../../../data/raw/fadp.fr.pdf); Source Unit PDF pages 11–11 (1-based).
- Publisher: Confédération suisse (fedlex); authority: `authentic text (fedlex)`.
- Source date: `2023-09-01`; kind `in_force`; precision `day`.

```text
3 L’analyse d’impact contient une description du traitement envisagé, une évaluation 
des risques pour la personnalité ou les droits fondamentaux de la personne concernée, 
ainsi que les mesures prévues pour protéger sa personnalité et ses droits fondamen-
taux.
```

- [x] Wording, category and expected behavior checked.
- [x] Every required fact checked against the frozen source, including qualifications.
- [x] Every accepted language variant checked for support and extraction fidelity.
- [x] Scope concerns resolved or recorded before freezing.

## seed-010

Selon l’annexe III de l’AI Act, quels systèmes d’IA liés au recrutement et à la gestion des travailleurs sont classés à haut risque ?

Language: `fr`. Category: `answerable`. Expected behavior: `answer_with_citations`.

Review focus: Review Annex III point 4 only. Point 4(b) is split into three fact-specific clauses; the parent Source Unit supplies the common AI-system/list context. Do not confuse these with other Annex III areas.

Learner review — 2026-10-27: Approved. The learner accepted the proposed facts and evidence and raised no additional concern.

### f1 — Required fact

Les systèmes utilisés pour le recrutement ou la sélection, notamment pour publier des offres ciblées, analyser et filtrer les candidatures ou évaluer les candidats.

**Accepted variant: `ai-act.en#annex-iii`**

- Locator: `ai-act#annex-iii`; offsets `[1907:2115]`.
- Frozen source: [ai-act.en.pdf](../../../data/raw/ai-act.en.pdf); Source Unit PDF pages 127–129 (1-based).
- Publisher: European Union (EUR-Lex); authority: `official`.
- Source date: `2024-08-01`; kind `in_force`; precision `day`.

```text
(a) AI systems intended to be used for the recruitment or selection of natural persons, in particular to place targeted 
job advertisements, to analyse and filter job applications, and to evaluate candidates;
```

**Accepted variant: `ai-act.fr#annex-iii`**

- Locator: `ai-act#annex-iii`; offsets `[2270:2492]`.
- Frozen source: [ai-act.fr.pdf](../../../data/raw/ai-act.fr.pdf); Source Unit PDF pages 127–129 (1-based).
- Publisher: Union européenne (EUR-Lex); authority: `official`.
- Source date: `2024-08-01`; kind `in_force`; precision `day`.

```text
a) systèmes d'IA destinés à être utilisés pour le recrutement ou la sélection de personnes physiques, en particulier 
pour publier des offres d'emploi ciblées, analyser et filtrer les candidatures et évaluer les candidats;
```

### f2 — Required fact

Les systèmes utilisés pour prendre des décisions influant sur les conditions des relations professionnelles, la promotion ou le licenciement.

**Accepted variant: `ai-act.en#annex-iii`**

- Locator: `ai-act#annex-iii`; offsets `[2116:2287]`.
- Frozen source: [ai-act.en.pdf](../../../data/raw/ai-act.en.pdf); Source Unit PDF pages 127–129 (1-based).
- Publisher: European Union (EUR-Lex); authority: `official`.
- Source date: `2024-08-01`; kind `in_force`; precision `day`.

```text
(b) AI systems intended to be used to make decisions affecting terms of work-related relationships, the promotion or 
termination of work-related contractual relationships
```

**Accepted variant: `ai-act.fr#annex-iii`**

- Locator: `ai-act#annex-iii`; offsets `[2493:2713]`.
- Frozen source: [ai-act.fr.pdf](../../../data/raw/ai-act.fr.pdf); Source Unit PDF pages 127–129 (1-based).
- Publisher: Union européenne (EUR-Lex); authority: `official`.
- Source date: `2024-08-01`; kind `in_force`; precision `day`.

```text
b) systèmes d'IA destinés à être utilisés pour prendre des décisions influant sur les conditions des relations 
professionnelles, la promotion ou le licenciement dans le cadre de relations professionnelles contractuelles
```

### f3 — Required fact

Les systèmes utilisés pour attribuer des tâches sur la base du comportement individuel, de traits de personnalité ou de caractéristiques personnelles.

**Accepted variant: `ai-act.en#annex-iii`**

- Locator: `ai-act#annex-iii`; offsets `[2289:2375]`.
- Frozen source: [ai-act.en.pdf](../../../data/raw/ai-act.en.pdf); Source Unit PDF pages 127–129 (1-based).
- Publisher: European Union (EUR-Lex); authority: `official`.
- Source date: `2024-08-01`; kind `in_force`; precision `day`.

```text
to allocate tasks based on individual behaviour or personal 
traits or characteristics
```

**Accepted variant: `ai-act.fr#annex-iii`**

- Locator: `ai-act#annex-iii`; offsets `[2721:2859]`.
- Frozen source: [ai-act.fr.pdf](../../../data/raw/ai-act.fr.pdf); Source Unit PDF pages 127–129 (1-based).
- Publisher: Union européenne (EUR-Lex); authority: `official`.
- Source date: `2024-08-01`; kind `in_force`; precision `day`.

```text
attribuer des tâches sur la base du comportement individuel, de traits de personnalité ou de caractéristiques 
personnelles ou pour suivre
```

### f4 — Required fact

Les systèmes utilisés pour suivre et évaluer les performances et le comportement dans le cadre de relations professionnelles contractuelles.

**Accepted variant: `ai-act.en#annex-iii`**

- Locator: `ai-act#annex-iii`; offsets `[2379:2467]`.
- Frozen source: [ai-act.en.pdf](../../../data/raw/ai-act.en.pdf); Source Unit PDF pages 127–129 (1-based).
- Publisher: European Union (EUR-Lex); authority: `official`.
- Source date: `2024-08-01`; kind `in_force`; precision `day`.

```text
to monitor and evaluate the performance and behaviour of persons in such 
relationships.
```

**Accepted variant: `ai-act.fr#annex-iii`**

- Locator: `ai-act#annex-iii`; offsets `[2853:2955]`.
- Frozen source: [ai-act.fr.pdf](../../../data/raw/ai-act.fr.pdf); Source Unit PDF pages 127–129 (1-based).
- Publisher: Union européenne (EUR-Lex); authority: `official`.
- Source date: `2024-08-01`; kind `in_force`; precision `day`.

```text
suivre et évaluer les performances et le comportement de personnes dans le cadre de telles 
relations.
```

- [x] Wording, category and expected behavior checked.
- [x] Every required fact checked against the frozen source, including qualifications.
- [x] Every accepted language variant checked for support and extraction fidelity.
- [x] Scope concerns resolved or recorded before freezing.
