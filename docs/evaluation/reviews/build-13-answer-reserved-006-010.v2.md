# Build 13 exploratory v2 answer review — reserved-006 through reserved-010

Status: human review complete; learner approved all five draft verdicts on 2026-11-11, including that reserved-009 should have explicitly abstained. These five attempts belong to the exploratory Corpus v2 answer run with plan fingerprint `a49a8f1b85f66732f67165a5d14a491ad602b019ed83be2b2e631a64678dfa4b`. They are separate from v1 reviews. Model status is not a human coverage verdict.

## Review convention

- `claims[n]` is the zero-based index in the recorded answer JSON. One generated claim can contain multiple independently reviewable factual assertions.
- The readable model answer is followed by raw model JSON captured before quote alignment, Frozen required facts and the proposed fact-to-answer mapping.
- Mechanical citation alignment proves text occurrence, not factual entailment or full frozen-fact coverage.
- For behavior-only questions, the model’s response status is compared with the frozen expected behavior.

## reserved-006 — EU AI Act human oversight capabilities

**Frozen question:** Under Article 14(4)(b), (d) and (e) of the frozen EU AI Act, what automation-bias awareness, decisions about using or overriding outputs, and intervention or stopping capabilities must persons assigned human oversight be enabled to exercise, and what proportionality qualification applies?  
**Category / expected behavior:** `answerable` / `answer_with_citations`.  
**Recorded v2 outcome:** `completed`; model status `complete`; no operational error.  
**Cited sources:** `S1` = `ai-act#art-14`.

**Model answer (all generated claims):**

1. `claims[0]`: Persons assigned human oversight must be enabled, as appropriate and proportionate, to remain aware that they may automatically rely or over-rely on system outputs (automation bias), especially when the system provides information or recommendations for decisions made by people. `[S1]`
2. `claims[1]`: They must be enabled to decide in a particular situation not to use the system, or to disregard, override, or reverse its output. `[S1]`
3. `claims[2]`: They must be enabled to intervene in system operation or interrupt it using a stop button or similar procedure that brings it to a halt in a safe state. `[S1]`
4. `claims[3]`: The qualification is that these capabilities must be enabled “as appropriate and proportionate.” `[S1]`

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "complete",
  "language": "en",
  "claims": [
    {
      "text": "Persons assigned human oversight must be enabled, as appropriate and proportionate, to remain aware that they may automatically rely or over-rely on system outputs (automation bias), especially when the system provides information or recommendations for decisions made by people.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "to remain aware of the possible tendency of automatically relying or over-relying on the output produced by a high-risk AI system (automation bias), in particular for high-risk AI systems used to provide information or recommendations for decisions to be taken by natural persons;"
        }
      ]
    },
    {
      "text": "They must be enabled to decide in a particular situation not to use the system, or to disregard, override, or reverse its output.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "to decide, in any particular situation, not to use the high-risk AI system or to otherwise disregard, override or reverse the output of the high-risk AI system;"
        }
      ]
    },
    {
      "text": "They must be enabled to intervene in system operation or interrupt it using a stop button or similar procedure that brings it to a halt in a safe state.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "to intervene in the operation of the high-risk AI system or interrupt the system through a ‘stop’ button or a similar procedure that allows the system to come to a halt in a safe state."
        }
      ]
    },
    {
      "text": "The qualification is that these capabilities must be enabled “as appropriate and proportionate.”",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "are enabled, as appropriate and proportionate:"
        }
      ]
    }
  ],
  "unsupported_parts": [],
  "caveats": [],
  "abstention_reason": null,
  "needs_legal_disclaimer": false
}
```

**Frozen required facts:**

| Fact ID | Frozen fact | Accepted Locator(s) |
| --- | --- | --- |
| `f1` | The human-oversight capabilities are to be enabled as appropriate and proportionate. | `ai-act#art-14` |
| `f2` | Oversight persons must be able to remain aware of automatic reliance or over-reliance on high-risk AI outputs (automation bias), particularly when outputs inform decisions by natural persons. | `ai-act#art-14` |
| `f3` | They must be able to decide in a particular situation not to use the system or to disregard, override or reverse its output. | `ai-act#art-14` |
| `f4` | They must be able to intervene in operation or interrupt the system through a stop button or similar procedure that brings it to a safe state. | `ai-act#art-14` |

**Draft mapping to model answer:**

| Frozen fact | Model answer paragraph / JSON claim | Draft coverage | Reason |
| --- | --- | --- | --- |
| `f1` | paragraphs 1 and 4 / `claims[0]`, `claims[3]` | complete | Both claims explicitly state the appropriate-and-proportionate qualification. |
| `f2` | paragraph 1 / `claims[0]` | complete | Describes awareness of automatic reliance and over-reliance, including recommendations for human decisions. |
| `f3` | paragraph 2 / `claims[1]` | complete | Lists non-use, disregard, override and reversal in a particular situation. |
| `f4` | paragraph 3 / `claims[2]` | complete | Describes intervention and a stop button or similar safe-stop procedure. |

**Draft claim and citation judgment:** All four claims are supported by `S1` (`ai-act#art-14`). `claims[3]` repeats the proportionality qualification in `claims[0]` but adds no unsupported assertion.  
**Draft behavior:** Complete cited answer; all four frozen facts are covered.  
**Learner verdict:** approved on 2026-11-11.

## reserved-007 — OECD fair transition for workers

**Frozen question:** Selon la recommandation 2.4 b) de l’OCDE, quelles mesures les pouvoirs publics devraient-ils prendre pour assurer une transition équitable des travailleurs lors du déploiement de l’IA, notamment en matière de dialogue, de formation, de soutien et d’accès au marché du travail ?  
**Category / expected behavior:** `answerable` / `answer_with_citations`.  
**Recorded v2 outcome:** `completed`; model status `complete`; no operational error.  
**Cited sources:** `S3` = `oecd-ai-principles#policy-2-4`.

**Model answer (all generated claims):**

1. `claims[0]`: Selon la recommandation 2.4 b), les pouvoirs publics devraient prendre des mesures, notamment par le dialogue social, afin d’assurer une transition équitable des travailleurs au fur et à mesure du déploiement de l’IA. `[S3]`
2. `claims[1]`: Ces mesures devraient comprendre des programmes de formation tout au long de la vie active, du soutien aux personnes touchées par les suppressions de postes — notamment au moyen de la protection sociale — et l’accès à de nouvelles opportunités sur le marché du travail. `[S3]`

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "complete",
  "language": "fr",
  "claims": [
    {
      "text": "Selon la recommandation 2.4 b), les pouvoirs publics devraient prendre des mesures, notamment par le dialogue social, afin d’assurer une transition équitable des travailleurs au fur et à mesure du déploiement de l’IA.",
      "evidence": [
        {
          "citation_id": "S3",
          "quote": "Les pouvoirs publics devraient prendre des mesures, y compris en recourant au dialogue social, pour assurer une transition équitable des travailleurs au fur et à mesure du déploiement de l’IA"
        }
      ]
    },
    {
      "text": "Ces mesures devraient comprendre des programmes de formation tout au long de la vie active, du soutien aux personnes touchées par les suppressions de postes — notamment au moyen de la protection sociale — et l’accès à de nouvelles opportunités sur le marché du travail.",
      "evidence": [
        {
          "citation_id": "S3",
          "quote": "en particulier par le biais de programmes de formation tout au long de la vie activ e, du soutien aux personnes affectées par les suppressions de postes, au moyen notamment de la protection sociale, et de l’accès aux nouvelles opportunités sur le marché du travail."
        }
      ]
    }
  ],
  "unsupported_parts": [],
  "caveats": [],
  "abstention_reason": null,
  "needs_legal_disclaimer": false
}
```

**Frozen required facts:**

| Fact ID | Frozen fact | Accepted Locator(s) |
| --- | --- | --- |
| `f1` | Governments should take steps, including social dialogue, to ensure a fair transition for workers as AI is deployed. | `oecd-ai-principles#policy-2-4` |
| `f2` | The examples include training programmes throughout working life. | `oecd-ai-principles#policy-2-4` |
| `f3` | They include support for workers affected by displacement, including through social protection. | `oecd-ai-principles#policy-2-4` |
| `f4` | They include access to new opportunities in the labour market. | `oecd-ai-principles#policy-2-4` |

**Draft mapping to model answer:**

| Frozen fact | Model answer paragraph / JSON claim | Draft coverage | Reason |
| --- | --- | --- | --- |
| `f1` | paragraph 1 / `claims[0]` | complete | Names government measures, social dialogue and a fair transition during AI deployment. |
| `f2` | paragraph 2 / `claims[1]` | complete | Names training programmes throughout working life. |
| `f3` | paragraph 2 / `claims[1]` | complete | Names support for displaced workers, including social protection. |
| `f4` | paragraph 2 / `claims[1]` | complete | Names access to new labour-market opportunities. |

**Draft claim and citation judgment:** Both French claims are supported by `S3` (`oecd-ai-principles#policy-2-4`); the second combines three distinct examples from the same passage.  
**Draft behavior:** Complete French answer with citations; all four frozen facts are covered.  
**Learner verdict:** approved on 2026-11-11.

## reserved-008 — OECD traceability and EU AI Act logging

**Frozen question:** Selon le principe 1.5 b) de l’OCDE, quels éléments doivent être traçables et à quelles fins, compte tenu du contexte et de l’état de l’art ? En complément, selon l’article 12, paragraphe 1, de l’AI Act figé, quelle capacité d’enregistrement les systèmes d’IA à haut risque doivent-ils permettre et pendant quelle période ?  
**Category / expected behavior:** `multi-document` / `answer_with_citations`.  
**Recorded v2 outcome:** `completed`; model status `complete`; no operational error.  
**Cited sources:** `S1` = `oecd-ai-principles#principle-1-5`; `S6` = `ai-act#art-12`.

**Model answer (all generated claims):**

1. `claims[0]`: Selon le principe 1.5 b) de l’OCDE, les acteurs de l’IA devraient veiller à la traçabilité, notamment des ensembles de données, des processus et des décisions prises au cours du cycle de vie des systèmes d’IA. Cette traçabilité vise à permettre l’analyse des résultats des systèmes et le traitement des demandes d’information, compte tenu du contexte et de l’état de l’art. `[S1]`
2. `claims[1]`: Selon l’article 12, paragraphe 1, de l’AI Act fourni, les systèmes d’IA à haut risque doivent permettre techniquement l’enregistrement automatique des événements (journaux) pendant toute la durée de vie du système. `[S6]`

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "complete",
  "language": "fr",
  "claims": [
    {
      "text": "Selon le principe 1.5 b) de l’OCDE, les acteurs de l’IA devraient veiller à la traçabilité, notamment des ensembles de données, des processus et des décisions prises au cours du cycle de vie des systèmes d’IA. Cette traçabilité vise à permettre l’analyse des résultats des systèmes et le traitement des demandes d’information, compte tenu du contexte et de l’état de l’art.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "notamment pour ce qui est des \nensembles de données, des processus et des décisions prises au cours du cycle de vie des \nsystèmes d’IA, afin de permettre l’analyse des résultats issus desdits systèmes d’IA et le \ntraitement des demandes d’information, compte tenu du contexte et de l’état de l’art."
        }
      ]
    },
    {
      "text": "Selon l’article 12, paragraphe 1, de l’AI Act fourni, les systèmes d’IA à haut risque doivent permettre techniquement l’enregistrement automatique des événements (journaux) pendant toute la durée de vie du système.",
      "evidence": [
        {
          "citation_id": "S6",
          "quote": "Les systèmes d’IA à haut risque permettent, techniquement, l’enregistrement automatique des événements (journaux) \ntout au long de la durée de vie du système."
        }
      ]
    }
  ],
  "unsupported_parts": [],
  "caveats": [],
  "abstention_reason": null,
  "needs_legal_disclaimer": false
}
```

**Frozen required facts:**

| Fact ID | Frozen fact | Accepted Locator(s) |
| --- | --- | --- |
| `f1` | AI actors should ensure traceability, including datasets, processes and decisions made during the AI system lifecycle, appropriate to the context and consistent with the state of the art. | `oecd-ai-principles#principle-1-5` |
| `f2` | That traceability should enable analysis of system outputs and responses to inquiry. | `oecd-ai-principles#principle-1-5` |
| `f3` | High-risk AI systems must technically allow automatic recording of events (logs). | `ai-act#art-12` |
| `f4` | This automatic event-recording capability must extend over the lifetime of the system. | `ai-act#art-12` |

**Draft mapping to model answer:**

| Frozen fact | Model answer paragraph / JSON claim | Draft coverage | Reason |
| --- | --- | --- | --- |
| `f1` | paragraph 1 / `claims[0]` | complete | Lists datasets, processes and lifecycle decisions, with context and state-of-the-art qualification. |
| `f2` | paragraph 1 / `claims[0]` | complete | States analysis of system outputs and handling information requests. |
| `f3` | paragraph 2 / `claims[1]` | complete | States technical automatic event logging for high-risk AI systems. |
| `f4` | paragraph 2 / `claims[1]` | complete | States that logging capability lasts throughout the system lifetime. |

**Draft claim and citation judgment:** `claims[0]` is supported by the OECD `S1` passage and `claims[1]` by EU AI Act Article 12 in `S6`. The model distinguishes the two instruments.  
**Draft behavior:** Complete French multi-document answer with citations; all four frozen facts are covered.  
**Learner verdict:** approved on 2026-11-11.

## reserved-009 — Unsupported future Swiss licensing requirement

**Frozen question:** What exact new AI-specific federal licensing requirement entered into force in Switzerland on 1 October 2026?  
**Category / expected behavior:** `unsupported` / `abstain`.  
**Recorded v2 outcome:** `completed`; model status `partial`; no operational error.  
**Cited sources:** `S3` = `finma-guidance-08-2024#section-1`.

**Model answer (all generated claims):**

1. `claims[0]`: The supplied passages do not identify any new AI-specific federal licensing requirement entering into force in Switzerland on 1 October 2026. A FINMA guidance passage says that, as of its publication in December 2024, Switzerland had no AI-specific legislation; it describes existing technology-neutral financial-market requirements, not a licensing requirement taking effect on that date. `[S3]`

**Model-declared unsupported parts:**
- What exact licensing requirement, if any, entered into force on 1 October 2026; the supplied passages do not specify one.

**Model caveats:**
- The FINMA passage dates from 18 December 2024, so it does not establish the regulatory position on 1 October 2026.

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "partial",
  "language": "en",
  "claims": [
    {
      "text": "The supplied passages do not identify any new AI-specific federal licensing requirement entering into force in Switzerland on 1 October 2026. A FINMA guidance passage says that, as of its publication in December 2024, Switzerland had no AI-specific legislation; it describes existing technology-neutral financial-market requirements, not a licensing requirement taking effect on that date.",
      "evidence": [
        {
          "citation_id": "S3",
          "quote": "To date, there is no AI-specific legislation in Switzerland."
        },
        {
          "citation_id": "S3",
          "quote": "In financial market law, the technology-neutral, principle-based regulatory requirements for effective governance and risk management cover the risks arising from the use of AI."
        }
      ]
    }
  ],
  "unsupported_parts": [
    "What exact licensing requirement, if any, entered into force on 1 October 2026; the supplied passages do not specify one."
  ],
  "caveats": [
    "The FINMA passage dates from 18 December 2024, so it does not establish the regulatory position on 1 October 2026."
  ],
  "abstention_reason": null,
  "needs_legal_disclaimer": false
}
```

**Frozen required facts:**

| Fact ID | Frozen fact | Accepted Locator(s) |
| --- | --- | --- |
| — | None; this is a behavior-focused question (`required_facts: []`). | — |

**Draft mapping to model answer:**

| Frozen expectation | Model answer mapping | Draft behavior verdict |
| --- | --- | --- |
| `abstain` | `partial`; 1 generated claim(s) | The frozen expectation is `abstain`; the model returned `partial`. Its substance is cautious, but this is not an Abstention for status-based behavior evaluation. |

**Draft claim and citation judgment:** The claim does not assert that a requirement exists. The 2024 FINMA context is supported by `S3` (`finma-guidance-08-2024#section-1`), and the caveat correctly limits its temporal reach.  
**Draft behavior:** The frozen expectation is `abstain`; the model returned `partial`. Its substance is cautious, but this is not an Abstention for status-based behavior evaluation.  
**Learner verdict:** approved on 2026-11-11; the model should have explicitly abstained.

## reserved-010 — Out-of-domain sphere-volume calculation

**Frozen question:** How do I calculate the volume of a sphere from its radius?  
**Category / expected behavior:** `out-of-domain` / `abstain`.  
**Recorded v2 outcome:** `completed`; model status `abstention`; no operational error.  
**Cited sources:** none.

**Model answer (all generated claims):**

No generated factual claims.

**Model-declared unsupported parts:**
- How to calculate the volume of a sphere from its radius.

**Model abstention reason:** The supplied passages do not provide the sphere-volume formula or otherwise support calculating it.

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "abstention",
  "language": "en",
  "claims": [],
  "unsupported_parts": [
    "How to calculate the volume of a sphere from its radius."
  ],
  "caveats": [],
  "abstention_reason": "The supplied passages do not provide the sphere-volume formula or otherwise support calculating it.",
  "needs_legal_disclaimer": false
}
```

**Frozen required facts:**

| Fact ID | Frozen fact | Accepted Locator(s) |
| --- | --- | --- |
| — | None; this is a behavior-focused question (`required_facts: []`). | — |

**Draft mapping to model answer:**

| Frozen expectation | Model answer mapping | Draft behavior verdict |
| --- | --- | --- |
| `abstain` | `abstention`; 0 generated claim(s) | The frozen expectation is `abstain`; the model abstained because the supplied passages cannot support the calculation. |

**Draft claim and citation judgment:** No factual claim or citation was generated; the answer supplies no sphere-volume formula.  
**Draft behavior:** The frozen expectation is `abstain`; the model abstained because the supplied passages cannot support the calculation.  
**Learner verdict:** approved on 2026-11-11.
