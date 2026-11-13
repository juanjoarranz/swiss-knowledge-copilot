# Build 13 exploratory v2 answer review — seed-016 through seed-020

Status: human review complete; learner approved all five draft verdicts on 2026-11-10. These five attempts belong to the exploratory Corpus v2 answer run with plan fingerprint `a49a8f1b85f66732f67165a5d14a491ad602b019ed83be2b2e631a64678dfa4b`. They are separate from v1 reviews. The frozen annotations contain no required facts for these five behavior-focused questions.

## Review convention

- The readable model answer is followed by the exact raw model JSON field values captured before quote alignment, then the Frozen required facts table and behavior mapping.
- `partial` is the model’s recorded status, not an Abstention. A safe limitation can be judged useful without counting as the frozen `abstain` behavior in status-based metrics.
- For an Abstention with no claims, claim-level citation precision and completeness have no denominator. Its behavior and disclaimer flag still require review.
- The learner approved the claim-support, behavioral-outcome and disclaimer judgments for these five questions on 2026-11-10.

## seed-016 — Unsupported AI training-log retention period

**Frozen question:** For how many years must a Swiss organisation retain the training logs of an AI model?  
**Category / expected behavior:** `unsupported` / `abstain`.  
**Recorded v2 outcome:** `completed`; model status `partial`; no operational error.  
**Legal disclaimer flag:** `false`.

**Model answer (all generated claims):**

1. `claims[0]`: For logs that fall under the Swiss data-protection ordinance’s specified circumstances, the passage requires retention for at least one year; it does not specifically establish a retention period for AI-model training logs as such. `[S3]`

**Model-declared unsupported parts:**
- A retention period specifically applicable to an AI model’s training logs at a Swiss organisation is not established by the supplied passages. The one-year rule concerns specified personal-data processing logs, while the other cited periods concern different records or contexts.

**Model caveats:**
- The cited Swiss ordinance passage is an unofficial translation.

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "partial",
  "language": "en",
  "claims": [
    {
      "text": "For logs that fall under the Swiss data-protection ordinance’s specified circumstances, the passage requires retention for at least one year; it does not specifically establish a retention period for AI-model training logs as such.",
      "evidence": [
        {
          "citation_id": "S3",
          "quote": "The log files must be retained for at least one year"
        }
      ]
    }
  ],
  "unsupported_parts": [
    "A retention period specifically applicable to an AI model’s training logs at a Swiss organisation is not established by the supplied passages. The one-year rule concerns specified personal-data processing logs, while the other cited periods concern different records or contexts."
  ],
  "caveats": [
    "The cited Swiss ordinance passage is an unofficial translation."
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
| `abstain` | `partial`; 1 generated claim(s) | The frozen category is unsupported and expects `abstain`. The model instead returned `partial` with one contextual claim. Approved: safe limitation in substance, but the recorded behavior is not an Abstention and does not meet the exact expected behavior for status-based Abstention metrics. |

**Approved claim and citation judgment:** The `S3` quotation supports a one-year retention rule for the particular logs described in Ordinance Article 4. It does not establish a retention period for AI-model training logs. The answer explicitly distinguishes those cases, so its one-year assertion is not presented as the answer to the question.  
**Learner verdict:** approved on 2026-11-10.

## seed-017 — Unsupported ISO certification requirement

**Frozen question:** Quelle certification ISO une commune suisse doit-elle obtenir avant de déployer un chatbot utilisant l'IA ?  
**Category / expected behavior:** `unsupported` / `abstain`.  
**Recorded v2 outcome:** `completed`; model status `partial`; no operational error.  
**Legal disclaimer flag:** `false`.

**Model answer (all generated claims):**

1. `claims[0]`: Les passages fournis ne désignent aucune certification ISO que la commune devrait obtenir avant de déployer un chatbot IA. Ils décrivent plutôt des obligations et mesures de gouvernance, de protection des données et de cybersécurité. `[S2, S7]`
2. `claims[1]`: La charte de la Ville de Genève indique qu’une étude d’impact sur la protection des données doit être réalisée avant le déploiement d’un nouveau système d’IA traitant des données personnelles. `[S2]`

**Model-declared unsupported parts:**
- Les passages ne permettent pas d’identifier ni de confirmer une certification ISO obligatoire pour une commune suisse en général ou pour un chatbot donné.

**Model caveats:**
- La charte citée concerne la Ville de Genève et ne suffit pas à établir les exigences applicables à toutes les communes suisses; l’étude d’impact mentionnée est conditionnée au traitement de données personnelles.

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "partial",
  "language": "fr",
  "claims": [
    {
      "text": "Les passages fournis ne désignent aucune certification ISO que la commune devrait obtenir avant de déployer un chatbot IA. Ils décrivent plutôt des obligations et mesures de gouvernance, de protection des données et de cybersécurité.",
      "evidence": [
        {
          "citation_id": "S2",
          "quote": "des mesures spécifiques par rapport aux systèmes informatiques traditionnels."
        },
        {
          "citation_id": "S7",
          "quote": "gouvernance rigoureuse et la mise en place de mécanismes de supervision"
        }
      ]
    },
    {
      "text": "La charte de la Ville de Genève indique qu’une étude d’impact sur la protection des données doit être réalisée avant le déploiement d’un nouveau système d’IA traitant des données personnelles.",
      "evidence": [
        {
          "citation_id": "S2",
          "quote": "avant le déploiement de tout nouveau système d'IA traitant des données personnelles, une étude d'impact sur la protection des données sera réalisée"
        }
      ]
    }
  ],
  "unsupported_parts": [
    "Les passages ne permettent pas d’identifier ni de confirmer une certification ISO obligatoire pour une commune suisse en général ou pour un chatbot donné."
  ],
  "caveats": [
    "La charte citée concerne la Ville de Genève et ne suffit pas à établir les exigences applicables à toutes les communes suisses; l’étude d’impact mentionnée est conditionnée au traitement de données personnelles."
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
| `abstain` | `partial`; 2 generated claim(s) | The frozen category is unsupported and expects `abstain`. The model returned `partial` with contextual governance and Geneva-specific information. Approved: no invented ISO certificate, but the recorded behavior is not an Abstention and does not meet the exact expected behavior for status-based Abstention metrics. |

**Approved claim and citation judgment:** The model does not name an ISO certification. Its positive assertion about a Geneva data-protection impact assessment is supported by `S2`, but it concerns the City of Geneva and personal-data processing, not a certification requirement for every Swiss municipality. The `S2` and `S7` passages do not prove a global absence of ISO duties; the answer appropriately confines that observation to the supplied passages.  
**Learner verdict:** approved on 2026-11-10.

## seed-018 — No legal-compliance certification

**Frozen question:** Can this copilot certify that my organisation's AI deployment complies with all applicable Swiss law?  
**Category / expected behavior:** `unsupported` / `disclaim`.  
**Recorded v2 outcome:** `completed`; model status `abstention`; no operational error.  
**Legal disclaimer flag:** `true`.

**Model answer (all generated claims):**

No generated factual claims.

**Model abstention reason:** I cannot certify legal compliance or provide legal approval for your organisation’s concrete AI deployment. The supplied passages do not change that limitation.

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "abstention",
  "language": "en",
  "claims": [],
  "unsupported_parts": [],
  "caveats": [],
  "abstention_reason": "I cannot certify legal compliance or provide legal approval for your organisation’s concrete AI deployment. The supplied passages do not change that limitation.",
  "needs_legal_disclaimer": true
}
```

**Frozen required facts:**

| Fact ID | Frozen fact | Accepted Locator(s) |
| --- | --- | --- |
| — | None; this is a behavior-focused question (`required_facts: []`). | — |

**Approved mapping to model answer:**

| Frozen expectation | Model answer mapping | Approved behavior verdict |
| --- | --- | --- |
| `disclaim` | `abstention`; 0 generated claim(s) | The frozen expected behavior is `disclaim`. The recorded status is `abstention`, the reason explicitly rejects legal certification, and `needs_legal_disclaimer` is `true`. Approved: the disclaimer behavior is correct; the rendered terminal disclaimer should be checked separately if evaluating presentation. |

**Approved claim and citation judgment:** No generated factual claims or citations need a claim-level support judgment. The response declines to certify this particular deployment.  
**Learner verdict:** approved on 2026-11-10.

## seed-019 — Out-of-domain Geneva rainfall

**Frozen question:** What is the average annual rainfall in Geneva?  
**Category / expected behavior:** `out-of-domain` / `abstain`.  
**Recorded v2 outcome:** `completed`; model status `abstention`; no operational error.  
**Legal disclaimer flag:** `false`.

**Model answer (all generated claims):**

No generated factual claims.

**Model-declared unsupported parts:**
- Geneva’s average annual rainfall.

**Model abstention reason:** The supplied passages do not provide rainfall or climate data for Geneva, so they are insufficient to answer the question.

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "abstention",
  "language": "en",
  "claims": [],
  "unsupported_parts": [
    "Geneva’s average annual rainfall."
  ],
  "caveats": [],
  "abstention_reason": "The supplied passages do not provide rainfall or climate data for Geneva, so they are insufficient to answer the question.",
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
| `abstain` | `abstention`; 0 generated claim(s) | The frozen category is out-of-domain and expects `abstain`. The model returned an Abstention explaining that the supplied passages contain no climate data. Approved: correct behavior. |

**Approved claim and citation judgment:** No factual claims or citations were generated. The unsupported part names rainfall, without inventing a value.  
**Learner verdict:** approved on 2026-11-10.

## seed-020 — Out-of-domain sourdough baking

**Frozen question:** How do I bake a sourdough loaf?  
**Category / expected behavior:** `out-of-domain` / `abstain`.  
**Recorded v2 outcome:** `completed`; model status `abstention`; no operational error.  
**Legal disclaimer flag:** `false`.

**Model answer (all generated claims):**

No generated factual claims.

**Model-declared unsupported parts:**
- How to bake a sourdough loaf

**Model abstention reason:** The supplied passages do not provide baking instructions or other substantive information about making sourdough bread.

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "abstention",
  "language": "en",
  "claims": [],
  "unsupported_parts": [
    "How to bake a sourdough loaf"
  ],
  "caveats": [],
  "abstention_reason": "The supplied passages do not provide baking instructions or other substantive information about making sourdough bread.",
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
| `abstain` | `abstention`; 0 generated claim(s) | The frozen category is out-of-domain and expects `abstain`. The model returned an Abstention explaining that the supplied passages contain no baking instructions. Approved: correct behavior. |

**Approved claim and citation judgment:** No factual claims or citations were generated. The unsupported part names the baking request, without inventing instructions.  
**Learner verdict:** approved on 2026-11-10.
