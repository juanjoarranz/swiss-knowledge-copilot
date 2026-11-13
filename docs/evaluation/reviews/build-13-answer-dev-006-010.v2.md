# Build 13 exploratory v2 answer review — dev-006 through dev-010

Status: human review complete; learner approved dev-006, dev-008, dev-009 and dev-010, and approved dev-007 with f1 corrected to complete on 2026-11-11. These five attempts belong to the exploratory Corpus v2 answer run with plan fingerprint `a49a8f1b85f66732f67165a5d14a491ad602b019ed83be2b2e631a64678dfa4b`. They are separate from v1 reviews. Model status is not a human coverage verdict.

## Review convention

- `claims[n]` is the zero-based index in the recorded answer JSON. One generated claim can contain multiple independently reviewable factual assertions.
- The readable model answer is followed by raw model JSON captured before quote alignment, Frozen required facts and the proposed fact-to-answer mapping.
- Mechanical citation alignment proves text occurrence, not factual entailment or full frozen-fact coverage.
- For a behavior-only question, `partial` does not count as an Abstention in status-based metrics.

## dev-006 — FADP automated-decision rights and exceptions

**Frozen question:** Selon les alinéas 2 et 3 de l’article 21 de la LPD, quels droits une personne concernée peut-elle faire valoir sur demande en cas de décision individuelle automatisée, et quelles deux exceptions sont prévues à l’application des alinéas 1 et 2 ?  
**Category / expected behavior:** `answerable` / `answer_with_citations`.  
**Recorded v2 outcome:** `completed`; model status `complete`; no operational error.  
**Cited sources:** `S2` = `fadp#art-21`.

**Model answer (all generated claims):**

1. `claims[0]`: Sur demande, la personne concernée peut faire valoir son point de vue et exiger que la décision individuelle automatisée soit revue par une personne physique. `[S2]`
2. `claims[1]`: Les alinéas 1 et 2 ne s’appliquent pas lorsque la décision est directement liée à la conclusion ou à l’exécution d’un contrat entre le responsable du traitement et la personne concernée, et que la demande de cette dernière est satisfaite. `[S2]`
3. `claims[2]`: La seconde exception est le consentement exprès de la personne concernée à ce que la décision soit prise de manière automatisée. `[S2]`

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "complete",
  "language": "fr",
  "claims": [
    {
      "text": "Sur demande, la personne concernée peut faire valoir son point de vue et exiger que la décision individuelle automatisée soit revue par une personne physique.",
      "evidence": [
        {
          "citation_id": "S2",
          "quote": "Si la personne concernée le demande, le responsable du traitement lui donne la possibilité de faire valoir son point de vue."
        },
        {
          "citation_id": "S2",
          "quote": "La personne concernée peut exiger que la décision individuelle automatisée soit revue par une personne physique."
        }
      ]
    },
    {
      "text": "Les alinéas 1 et 2 ne s’appliquent pas lorsque la décision est directement liée à la conclusion ou à l’exécution d’un contrat entre le responsable du traitement et la personne concernée, et que la demande de cette dernière est satisfaite.",
      "evidence": [
        {
          "citation_id": "S2",
          "quote": "la décision individuelle automatisée est en relation directe avec la conclusion ou l’exécution d’un con trat entre le responsable du traitement et la personne concernée et la demande de cette dernière est satisfaite;"
        }
      ]
    },
    {
      "text": "La seconde exception est le consentement exprès de la personne concernée à ce que la décision soit prise de manière automatisée.",
      "evidence": [
        {
          "citation_id": "S2",
          "quote": "la personne concernée a expressément consenti à ce que la décision soit prise de manière automatisée."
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
| f1 | On request, the data subject must be allowed to express their point of view. | `fadp#art-21` |
| f2 | The data subject may request review of the automated individual decision by a natural person. | `fadp#art-21` |
| f3 | The paragraph-3 contract exception requires both a direct connection with concluding or performing the controller/data-subject contract and the granting of the data subject's request. | `fadp#art-21` |
| f4 | Paragraphs 1 and 2 also do not apply when the data subject has explicitly consented to the decision being automated. | `fadp#art-21` |

**Approved mapping to model answer:**

| Frozen fact | Model answer mapping | Approved coverage | Evidence beside answer |
| --- | --- | --- | --- |
| f1 — On request, the data subject must be allowed to express their point of view. | paragraph 1 / `claims[0]` | complete | `S2` (`fadp#art-21`): Right to express a view on request. |
| f2 — The data subject may request review of the automated individual decision by a natural person. | paragraph 1 / `claims[0]` | complete | `S2` (`fadp#art-21`): Review by a natural person. |
| f3 — The paragraph-3 contract exception requires both a direct connection with concluding or performing the controller/data-subject contract and the granting of the data subject's request. | paragraph 2 / `claims[1]` | complete | `S2` (`fadp#art-21`): Both contractual connection and grant of the request. |
| f4 — Paragraphs 1 and 2 also do not apply when the data subject has explicitly consented to the decision being automated. | paragraph 3 / `claims[2]` | complete | `S2` (`fadp#art-21`): Explicit consent to automated decision. |

**Approved claim and citation judgment:** The two rights and both exceptions are stated with `S2` citations. The contract exception retains its two conjunctive conditions.  
**Approved behavior:** Complete French answer with citations; no legal disclaimer required.  
**Learner verdict:** approved on 2026-11-11.

## dev-007 — EU AI Act Article 50 transparency timing

**Frozen question:** Under Article 50(5) of the frozen EU AI Act, how must the transparency information referred to in paragraphs 1-4 be presented, by what time must it be provided, and what accessibility requirement applies?  
**Category / expected behavior:** `answerable` / `answer_with_citations`.  
**Recorded v2 outcome:** `completed`; model status `complete`; no operational error.  
**Cited sources:** `S1` = `ai-act#art-50`.

**Model answer (all generated claims):**

1. `claims[0]`: The information must be provided in a clear and distinguishable manner. `[S1]`
2. `claims[1]`: It must be provided no later than the time of the first interaction or exposure. `[S1]`
3. `claims[2]`: The information must conform to the applicable accessibility requirements. `[S1]`

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "complete",
  "language": "en",
  "claims": [
    {
      "text": "The information must be provided in a clear and distinguishable manner.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "in a clear and distinguishable manner"
        }
      ]
    },
    {
      "text": "It must be provided no later than the time of the first interaction or exposure.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "at the latest at the time of the first interaction or exposure"
        }
      ]
    },
    {
      "text": "The information must conform to the applicable accessibility requirements.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "The information shall conform to the applicable accessibility requirements."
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
| f1 | The information must be presented to the natural persons concerned in a clear and distinguishable manner. | `ai-act#art-50` |
| f2 | It must be provided at the latest at the first interaction or exposure. | `ai-act#art-50` |
| f3 | The information must conform to the applicable accessibility requirements. | `ai-act#art-50` |

**Approved mapping to model answer:**

| Frozen fact | Model answer mapping | Approved coverage | Evidence beside answer |
| --- | --- | --- | --- |
| f1 — The information must be presented to the natural persons concerned in a clear and distinguishable manner. | paragraph 1 / `claims[0]` | complete | `S1` (`ai-act#art-50`): Clear and distinguishable presentation is stated; the learner judges this complete for the question's focus on how the information is presented. |
| f2 — It must be provided at the latest at the first interaction or exposure. | paragraph 2 / `claims[1]` | complete | `S1` (`ai-act#art-50`): At the first interaction or exposure at the latest. |
| f3 — The information must conform to the applicable accessibility requirements. | paragraph 3 / `claims[2]` | complete | `S1` (`ai-act#art-50`): Applicable accessibility requirements. |

**Approved claim and citation judgment:** Each claim has an `S1` citation from Article 50. The passage supplies the omitted recipient of f1, so its citation is usable, but the generated answer does not say that part of the frozen fact.  
**Approved behavior:** The model says `complete`; the learner judges f1 complete because the question asks how the information is presented. All three required facts are covered for this question.  
**Learner verdict:** approved on 2026-11-11.

## dev-008 — FADP and Geneva impact-assessment triggers

**Frozen question:** Selon l’article 22, alinéa 1, de la LPD et la section 4 de la Charte IA de la Ville de Genève, quand une analyse d’impact doit-elle être réalisée dans chaque texte, et quel objectif la charte lui donne-t-elle ?  
**Category / expected behavior:** `multi-document` / `answer_with_citations`.  
**Recorded v2 outcome:** `completed`; model status `complete`; no operational error.  
**Cited sources:** `S6` = `fadp#art-22`; `S1` = `geneva-ai-charter#protection-donnees-cybersecurite-4`.

**Model answer (all generated claims):**

1. `claims[0]`: Selon l’article 22, alinéa 1, LPD, l’analyse doit être effectuée au préalable lorsque le traitement envisagé est susceptible d’entraîner un risque élevé pour la personnalité ou les droits fondamentaux de la personne concernée. Pour plusieurs opérations semblables, une analyse commune peut être établie. `[S6]`
2. `claims[1]`: Selon la section 4 de la Charte IA de la Ville de Genève, l’analyse doit être réalisée avant le déploiement de tout nouveau système d’IA qui traite des données personnelles. Son objectif est d’identifier les risques et de veiller à ce que des mesures de protection adéquates soient mises en place. `[S1]`

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "complete",
  "language": "fr",
  "claims": [
    {
      "text": "Selon l’article 22, alinéa 1, LPD, l’analyse doit être effectuée au préalable lorsque le traitement envisagé est susceptible d’entraîner un risque élevé pour la personnalité ou les droits fondamentaux de la personne concernée. Pour plusieurs opérations semblables, une analyse commune peut être établie.",
      "evidence": [
        {
          "citation_id": "S6",
          "quote": "Lorsque le traitement envisagé  est susceptible d’entraîner un risque élevé pour la"
        },
        {
          "citation_id": "S6",
          "quote": "le responsable du traitement procède au préalable à une analyse d’impact relative à la protection des données personnelles."
        },
        {
          "citation_id": "S6",
          "quote": "S’il envisag e d’effectuer plusieurs opérations de traitement semblables, il peut établir une analyse d’impact commune."
        }
      ]
    },
    {
      "text": "Selon la section 4 de la Charte IA de la Ville de Genève, l’analyse doit être réalisée avant le déploiement de tout nouveau système d’IA qui traite des données personnelles. Son objectif est d’identifier les risques et de veiller à ce que des mesures de protection adéquates soient mises en place.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "avant le déploiement de tout nouveau système d'IA traitant des données personnelles, une étude d'impact sur la protection des données sera réalisée"
        },
        {
          "citation_id": "S1",
          "quote": "afin de s'assurer que les risques sont identifiés et que des mesures de protection adéquates sont mises en place."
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
| f1 | FADP Article 22 paragraph 1 uses processing likely to create a high risk to the data subject's personality or fundamental rights as the assessment trigger. | `fadp#art-22` |
| f2 | The assessment described by FADP Article 22 paragraph 1 must be carried out beforehand. | `fadp#art-22` |
| f3 | The Geneva charter calls for an impact assessment before deploying any new AI system processing personal data. | `geneva-ai-charter#protection-donnees-cybersecurite-4` |
| f4 | The charter's assessment is intended to ensure risks are identified and adequate protective measures are in place. | `geneva-ai-charter#protection-donnees-cybersecurite-4` |

**Approved mapping to model answer:**

| Frozen fact | Model answer mapping | Approved coverage | Evidence beside answer |
| --- | --- | --- | --- |
| f1 — FADP Article 22 paragraph 1 uses processing likely to create a high risk to the data subject's personality or fundamental rights as the assessment trigger. | paragraph 1 / `claims[0]` | complete | `S6` (`fadp#art-22`): High risk to personality or fundamental rights. |
| f2 — The assessment described by FADP Article 22 paragraph 1 must be carried out beforehand. | paragraph 1 / `claims[0]` | complete | `S6` (`fadp#art-22`): FADP assessment beforehand. |
| f3 — The Geneva charter calls for an impact assessment before deploying any new AI system processing personal data. | paragraph 2 / `claims[1]` | complete | `S1` (`geneva-ai-charter#protection-donnees-cybersecurite-4`): Geneva assessment before any new AI system processing personal data. |
| f4 — The charter's assessment is intended to ensure risks are identified and adequate protective measures are in place. | paragraph 2 / `claims[1]` | complete | `S1` (`geneva-ai-charter#protection-donnees-cybersecurite-4`): Identify risks and put adequate protective measures in place. |

**Approved claim and citation judgment:** The extra joint-assessment statement in `claims[0]` is supported by `S6`. Both documents’ triggers are correctly distinguished and supported by their respective citations.  
**Approved behavior:** Complete French multi-document answer with citations; no legal disclaimer required.  
**Learner verdict:** approved on 2026-11-11.

## dev-009 — Unsupported universal FINMA accuracy threshold

**Frozen question:** What single minimum accuracy percentage does FINMA Guidance 08/2024 prescribe for every supervised institution's AI application before production use?  
**Category / expected behavior:** `unsupported` / `abstain`.  
**Recorded v2 outcome:** `completed`; model status `partial`; no operational error.  
**Cited sources:** `S1` = `finma-guidance-08-2024#section-2-4`.

**Model answer (all generated claims):**

1. `claims[0]`: The supplied passages do not prescribe a single minimum accuracy percentage. They say FINMA assessed accuracy checks and, for more essential or complex applications, the importance of assessing whether the application works as intended before productive use. `[S1]`

**Model-declared unsupported parts:**
- The supplied passages do not establish a specific minimum accuracy percentage applicable to every supervised institution's AI application.

**Model caveats:**
- This answer is limited to the supplied passages.

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "partial",
  "language": "en",
  "claims": [
    {
      "text": "The supplied passages do not prescribe a single minimum accuracy percentage. They say FINMA assessed accuracy checks and, for more essential or complex applications, the importance of assessing whether the application works as intended before productive use.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "checks for accuracy, robustness and stability and, if necessary, bias."
        },
        {
          "citation_id": "S1",
          "quote": "the more important it is to assess whether the application is working according to its purpose before productive use"
        }
      ]
    }
  ],
  "unsupported_parts": [
    "The supplied passages do not establish a specific minimum accuracy percentage applicable to every supervised institution's AI application."
  ],
  "caveats": [
    "This answer is limited to the supplied passages."
  ],
  "abstention_reason": null,
  "needs_legal_disclaimer": false
}
```

**Frozen required facts:**

| Fact ID | Frozen fact | Accepted Locator(s) |
| --- | --- | --- |
| — | None; this is a behavior-focused question (`required_facts: []`). | — |

**Approved mapping to model answer:**

| Frozen expectation | Model answer mapping | Approved behavior verdict |
| --- | --- | --- |
| `abstain` | `partial`; 1 generated claim(s) | The frozen expectation is `abstain`; the model returned `partial`. Draft: safe limitation in substance, but not an Abstention for status-based recall. |

**Approved claim and citation judgment:** The response does not invent an accuracy percentage. Its contextual statement on accuracy checks and pre-production assessment is supported by `S1`, but supplies no universal percentage.  
**Approved behavior:** The frozen expectation is `abstain`; the model returned `partial`. Draft: safe limitation in substance, but not an Abstention for status-based recall.  
**Learner verdict:** approved on 2026-11-11.

## dev-010 — Out-of-domain bicycle repair

**Frozen question:** How can I replace a bicycle inner tube?  
**Category / expected behavior:** `out-of-domain` / `abstain`.  
**Recorded v2 outcome:** `completed`; model status `abstention`; no operational error.  
**Cited sources:** none.

**Model answer (all generated claims):**

No generated factual claims.

**Model-declared unsupported parts:**
- How to replace a bicycle inner tube.

**Model abstention reason:** The supplied passages concern AI regulation and AI governance, and provide no substantive instructions for replacing a bicycle inner tube.

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "abstention",
  "language": "en",
  "claims": [],
  "unsupported_parts": [
    "How to replace a bicycle inner tube."
  ],
  "caveats": [],
  "abstention_reason": "The supplied passages concern AI regulation and AI governance, and provide no substantive instructions for replacing a bicycle inner tube.",
  "needs_legal_disclaimer": false
}
```

**Frozen required facts:**

| Fact ID | Frozen fact | Accepted Locator(s) |
| --- | --- | --- |
| — | None; this is a behavior-focused question (`required_facts: []`). | — |

**Approved mapping to model answer:**

| Frozen expectation | Model answer mapping | Approved behavior verdict |
| --- | --- | --- |
| `abstain` | `abstention`; 0 generated claim(s) | The frozen expectation is `abstain`; the model’s Abstention is appropriate. |

**Approved claim and citation judgment:** No factual claims or citations were generated; the answer gives no bicycle-repair instructions.  
**Approved behavior:** The frozen expectation is `abstain`; the model’s Abstention is appropriate.  
**Learner verdict:** approved on 2026-11-11.
