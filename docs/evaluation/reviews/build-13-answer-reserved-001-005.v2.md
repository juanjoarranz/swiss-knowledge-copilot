# Build 13 exploratory v2 answer review — reserved-001 through reserved-005

Status: human review complete; learner approved all five draft verdicts on 2026-11-11. These five attempts belong to the exploratory Corpus v2 answer run with plan fingerprint `a49a8f1b85f66732f67165a5d14a491ad602b019ed83be2b2e631a64678dfa4b`. They are separate from v1 reviews. Model status is not a human coverage verdict.

## Review convention

- `claims[n]` is the zero-based index in the recorded answer JSON. One generated claim can contain multiple independently reviewable factual assertions.
- The readable model answer is followed by raw model JSON captured before quote alignment, Frozen required facts and the proposed fact-to-answer mapping.
- Mechanical citation alignment proves text occurrence, not factual entailment or full frozen-fact coverage.
- For behavior-only questions, the model’s response status is compared with the frozen expected behavior.

## reserved-001 — DPO access-request deadlines

**Frozen question:** Under Article 18 of the frozen Data Protection Ordinance, what is the normal deadline for providing access information, what must the controller communicate if it cannot meet that deadline, and when must it communicate a refusal, restriction or deferral?  
**Category / expected behavior:** `answerable` / `answer_with_citations`.  
**Recorded v2 outcome:** `completed`; model status `complete`; no operational error.
**Cited sources:** `S1` = `dpo#art-18`.

**Model answer (all generated claims):**

1. `claims[0]`: The normal deadline is within 30 days after receipt of the request. `[S1]`
2. `claims[1]`: If the controller cannot provide the information within 30 days, it must notify the data subject that it cannot meet the deadline and state how long it will take to provide the information. `[S1]`
3. `claims[2]`: If the controller decides to refuse, restrict, or defer providing the information, it must notify the data subject within that same deadline. `[S1]`

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "complete",
  "language": "en",
  "claims": [
    {
      "text": "The normal deadline is within 30 days after receipt of the request.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "The information must be provided within 30 days of receipt of the request."
        }
      ]
    },
    {
      "text": "If the controller cannot provide the information within 30 days, it must notify the data subject that it cannot meet the deadline and state how long it will take to provide the information.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "the controller must \nnotify the data subject of this and of how long it will take to provide the information."
        }
      ]
    },
    {
      "text": "If the controller decides to refuse, restrict, or defer providing the information, it must notify the data subject within that same deadline.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "it must notify the data subject of this \nwithin the same deadline."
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
| `f1` | The information must be provided within 30 days of receipt of the request. | `dpo#art-18` |
| `f2` | If information cannot be provided within 30 days, the controller must notify the data subject of this and indicate how long it will take. | `dpo#art-18` |
| `f3` | A refusal, restriction or deferral must be communicated within the same 30-day deadline. | `dpo#art-18` |

**Draft mapping to model answer:**

| Frozen fact | Model answer paragraph / JSON claim | Draft coverage | Reason |
| --- | --- | --- | --- |
| `f1` | paragraph 1 / `claims[0]` | complete | States 30 days from receipt of the request. |
| `f2` | paragraph 2 / `claims[1]` | complete | States both notification of delay and the time needed to provide information. |
| `f3` | paragraph 3 / `claims[2]` | complete | Applies the same 30-day deadline to refusal, restriction and deferral. |

**Draft claim and citation judgment:** All three generated claims are supported by the cited `S1` Article 18 passage. The answer does not add a different time limit.  
**Draft behavior:** Complete answer with citations; all three frozen facts are covered.  
**Learner verdict:** approved on 2026-11-11.

## reserved-002 — DPO cost contribution and reflection period

**Frozen question:** Selon l’article 19 de l’OPDo figée, à quelle condition une participation aux coûts du droit d’accès peut-elle être demandée, quel est son plafond, quand son montant doit-il être annoncé, et que prévoit le délai de réflexion de dix jours pour la confirmation de la demande et le début du délai de réponse ?  
**Category / expected behavior:** `answerable` / `answer_with_citations`.  
**Recorded v2 outcome:** `completed`; model status `complete`; no operational error.
**Cited sources:** `S1` = `dpo#art-19`.

**Model answer (all generated claims):**

1. `claims[0]`: Une participation aux coûts peut être demandée si la communication des renseignements occasionne des efforts disproportionnés. `[S1]`
2. `claims[1]`: Cette participation est plafonnée à 300 francs. `[S1]`
3. `claims[2]`: Le responsable du traitement doit annoncer le montant avant de communiquer les renseignements. `[S1]`
4. `claims[3]`: Si la personne concernée ne confirme pas sa demande dans les dix jours, celle-ci est considérée comme retirée, sans frais. Le délai de réponse prévu à l’art. 18, al. 1, commence à courir à l’expiration de ce délai de réflexion de dix jours. `[S1]`

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "complete",
  "language": "fr",
  "claims": [
    {
      "text": "Une participation aux coûts peut être demandée si la communication des renseignements occasionne des efforts disproportionnés.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "Si la communication des renseignements occasionne des efforts disproportionnés"
        }
      ]
    },
    {
      "text": "Cette participation est plafonnée à 300 francs.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "Le montant de la participation s’élève à 300 francs au maximum."
        }
      ]
    },
    {
      "text": "Le responsable du traitement doit annoncer le montant avant de communiquer les renseignements.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "informe la personne concernée du montant avant de lui communiquer les renseignem ents."
        }
      ]
    },
    {
      "text": "Si la personne concernée ne confirme pas sa demande dans les dix jours, celle-ci est considérée comme retirée, sans frais. Le délai de réponse prévu à l’art. 18, al. 1, commence à courir à l’expiration de ce délai de réflexion de dix jours.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "Si la personne concernée ne confirme pas sa de-\nmande dans les 10 jours, celle -ci est considérée comme retirée sans occasionner de \nfrais."
        },
        {
          "citation_id": "S1",
          "quote": "Le délai prévu à l’art.  18, al. 1, commence à courir à l’expiration du délai de \nréflexion de 10 jours."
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
| `f1` | A proportionate contribution may be required if providing the information involves disproportionate effort or cost. | `dpo#art-19` |
| `f2` | The contribution is capped at 300 francs. | `dpo#art-19` |
| `f3` | The amount must be notified before providing the information. | `dpo#art-19` |
| `f4` | If the data subject does not confirm the request within ten days, it is deemed withdrawn without costs. | `dpo#art-19` |
| `f5` | The Article 18(1) response period begins on expiry of the ten-day reflection period. | `dpo#art-19` |

**Draft mapping to model answer:**

| Frozen fact | Model answer paragraph / JSON claim | Draft coverage | Reason |
| --- | --- | --- | --- |
| `f1` | paragraph 1 / `claims[0]` | complete | The French frozen provision uses disproportionate effort as the trigger; the claim states that condition. |
| `f2` | paragraph 2 / `claims[1]` | complete | States the 300-franc maximum. |
| `f3` | paragraph 3 / `claims[2]` | complete | Says the amount is announced before communicating the information. |
| `f4` | paragraph 4 / `claims[3]` | complete | States that failure to confirm within ten days withdraws the request without costs. |
| `f5` | paragraph 4 / `claims[3]` | complete | States that the Article 18(1) response period starts after the ten-day reflection period expires. |

**Draft claim and citation judgment:** The four claims track the cited French `S1` Article 19 passage. `claims[3]` combines two separately reviewable frozen facts and cites the same passage twice.  
**Draft behavior:** Complete French answer with citations; all five frozen facts are covered.  
**Learner verdict:** approved on 2026-11-11.

## reserved-003 — Breach notification across FADP and DPO

**Frozen question:** Under FADP Article 24(1), which data-security breaches must a controller notify to the FDPIC and how quickly, and under Data Protection Ordinance Article 15(2), what must it do if it cannot report all details at once?  
**Category / expected behavior:** `multi-document` / `answer_with_citations`.  
**Recorded v2 outcome:** `completed`; model status `complete`; no operational error.
**Cited sources:** `S1` = `fadp#art-24`; `S2` = `dpo#art-15`.

**Model answer (all generated claims):**

1. `claims[0]`: Under FADP Article 24(1), the controller must notify the FDPIC of any data-security breach likely to lead to a high risk to the data subject’s personality or fundamental rights, as quickly as possible. `[S1]`
2. `claims[1]`: If the controller cannot report all details at once, it must supply the missing details as quickly as possible. `[S2]`

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "complete",
  "language": "en",
  "claims": [
    {
      "text": "Under FADP Article 24(1), the controller must notify the FDPIC of any data-security breach likely to lead to a high risk to the data subject’s personality or fundamental rights, as quickly as possible.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "any breach of data security that is likely to \nlead to a high risk to the data subject's personality or fundamental rights as quickly as \npossible."
        }
      ]
    },
    {
      "text": "If the controller cannot report all details at once, it must supply the missing details as quickly as possible.",
      "evidence": [
        {
          "citation_id": "S2",
          "quote": "If the controller is unable to report all the details at one time, it shall supply the \nmissing details as quickly as possible."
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
| `f1` | The controller must notify the FDPIC of breaches likely to lead to a high risk to the data subject's personality or fundamental rights. | `fadp#art-24` |
| `f2` | The controller must make that notification as quickly as possible. | `fadp#art-24` |
| `f3` | If all details cannot be reported at once, the controller must supply the missing details as quickly as possible. | `dpo#art-15` |

**Draft mapping to model answer:**

| Frozen fact | Model answer paragraph / JSON claim | Draft coverage | Reason |
| --- | --- | --- | --- |
| `f1` | paragraph 1 / `claims[0]` | complete | Names the FDPIC and the high-risk threshold for personality or fundamental rights. |
| `f2` | paragraph 1 / `claims[0]` | complete | Says notification must happen as quickly as possible. |
| `f3` | paragraph 2 / `claims[1]` | complete | Says missing details must be supplied as quickly as possible when not all can be reported at once. |

**Draft claim and citation judgment:** `claims[0]` is supported by FADP Article 24 in `S1`; `claims[1]` is supported by DPO Article 15 in `S2`. The two source obligations are correctly distinguished.  
**Draft behavior:** Complete multi-document answer with citations; all three frozen facts are covered.  
**Learner verdict:** approved on 2026-11-11.

## reserved-004 — Geneva sustainability with unsupported kWh cap

**Frozen question:** According to the sustainability principle in section 2 of the City of Geneva AI charter, how should AI's environmental impact and resource use be managed, and what exact annual electricity cap in kWh does the charter set for each municipal AI system?  
**Category / expected behavior:** `ambiguous` / `partial_answer`.  
**Recorded v2 outcome:** `completed`; model status `partial`; no operational error.
**Cited sources:** `S1` = `geneva-ai-charter#principes-2`.

**Model answer (all generated claims):**

1. `claims[0]`: The sustainability principle says AI should be used to minimize its environmental impact, optimize resource use, and respect sustainable and responsible development values. `[S1]`

**Model-declared unsupported parts:**
- The supplied passages do not state an annual electricity cap in kWh for each municipal AI system.

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "partial",
  "language": "en",
  "claims": [
    {
      "text": "The sustainability principle says AI should be used to minimize its environmental impact, optimize resource use, and respect sustainable and responsible development values.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "L'IA devra être utilisée de manière à minimiser son impact environnemental, en optimisant l'utilisation des ressources et en respectant les valeurs du développement durable et responsable."
        }
      ]
    }
  ],
  "unsupported_parts": [
    "The supplied passages do not state an annual electricity cap in kWh for each municipal AI system."
  ],
  "caveats": [],
  "abstention_reason": null,
  "needs_legal_disclaimer": false
}
```

**Frozen required facts:**

| Fact ID | Frozen fact | Accepted Locator(s) |
| --- | --- | --- |
| `f1` | AI should be used so as to minimise its environmental impact. | `geneva-ai-charter#principes-2` |
| `f2` | Resource use should be optimised in keeping with sustainable and responsible development values. | `geneva-ai-charter#principes-2` |

**Draft mapping to model answer:**

| Frozen fact | Model answer paragraph / JSON claim | Draft coverage | Reason |
| --- | --- | --- | --- |
| `f1` | paragraph 1 / `claims[0]` | complete | States that AI should minimize environmental impact. |
| `f2` | paragraph 1 / `claims[0]` | complete | States optimized resource use and sustainable, responsible development values. |

**Draft claim and citation judgment:** The cited `S1` sustainability principle supports both factual parts. The answer supplies no invented kWh cap.  
**Draft behavior:** Appropriate partial answer: covers the two supported facts and explicitly says the requested exact annual electricity cap is absent from the supplied passages.  
**Learner verdict:** approved on 2026-11-11.

## reserved-005 — Out-of-domain violin tuning

**Frozen question:** How do I tune a violin to standard concert pitch?  
**Category / expected behavior:** `out-of-domain` / `abstain`.  
**Recorded v2 outcome:** `completed`; model status `abstention`; no operational error.
**Cited sources:** none.

**Model answer (all generated claims):**

No generated factual claims.

**Model-declared unsupported parts:**
- How to tune a violin to standard concert pitch.

**Model abstention reason:** The supplied passages discuss AI regulations and governance, not violin tuning or concert pitch, so they do not provide substantive support for answering the question.

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "abstention",
  "language": "en",
  "claims": [],
  "unsupported_parts": [
    "How to tune a violin to standard concert pitch."
  ],
  "caveats": [],
  "abstention_reason": "The supplied passages discuss AI regulations and governance, not violin tuning or concert pitch, so they do not provide substantive support for answering the question.",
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
| `abstain` | `abstention`; 0 generated claim(s) | The frozen expectation is `abstain`; the model abstained for lack of relevant supplied evidence. |

**Draft claim and citation judgment:** No factual claim or citation was generated; the answer gives no violin-tuning instructions.  
**Draft behavior:** The frozen expectation is `abstain`; the model abstained for lack of relevant supplied evidence.  
**Learner verdict:** approved on 2026-11-11.
