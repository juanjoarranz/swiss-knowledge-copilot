# Build 13 exploratory v2 answer review — dev-001 through dev-005

Status: human review complete; learner approved dev-001, dev-002, dev-004 and dev-005, and approved dev-003 with f1 corrected to complete on 2026-11-11. These five attempts belong to the exploratory Corpus v2 answer run with plan fingerprint `a49a8f1b85f66732f67165a5d14a491ad602b019ed83be2b2e631a64678dfa4b`. They are separate from v1 reviews. Model status is not a human coverage verdict.

## Review convention

- `claims[n]` is the zero-based index in the recorded answer JSON. One generated claim may contain multiple independently reviewable factual assertions.
- The readable model answer is followed by raw model JSON captured before quote alignment, Frozen required facts and the proposed fact-to-answer mapping.
- Mechanical citation alignment proves text occurrence, not factual entailment or full frozen-fact coverage.
- For a behavior-only question, `partial` does not count as an Abstention in status-based metrics.

## dev-001 — Breach documentation and retention

**Frozen question:** Under Article 15(4) of the frozen Data Protection Ordinance, what must documentation of a data-security breach contain, and what minimum retention period and starting point does it specify?  
**Category / expected behavior:** `answerable` / `answer_with_citations`.  
**Recorded v2 outcome:** `completed`; model status `complete`; no operational error.  
**Cited sources:** `S1` = `dpo#art-15`.

**Model answer (all generated claims):**

1. `claims[0]`: The breach documentation must contain a summary of the incident circumstances, their effects, and the measures taken. `[S1]`
2. `claims[1]`: It must be retained for at least two years, starting from the time of the report under paragraph 1. `[S1]`

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "complete",
  "language": "en",
  "claims": [
    {
      "text": "The breach documentation must contain a summary of the incident circumstances, their effects, and the measures taken.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "The documentation must contain a sum-\nmary of the circumstances of the incidents, their effects and the measures taken."
        }
      ]
    },
    {
      "text": "It must be retained for at least two years, starting from the time of the report under paragraph 1.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "It \nshall be retained from the time of the report under paragraph 1 for a minimum of two \nyears."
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
| f1 | The documentation must contain a summary of the circumstances of the incidents. | `dpo#art-15` |
| f2 | The documentation must describe the effects of the incidents. | `dpo#art-15` |
| f3 | The documentation must describe the measures taken. | `dpo#art-15` |
| f4 | The documentation must be retained for a minimum of two years. | `dpo#art-15` |
| f5 | The retention period starts from the report under Article 15 paragraph 1. | `dpo#art-15` |

**Approved mapping to model answer:**

| Frozen fact | Model answer mapping | Approved coverage | Evidence beside answer |
| --- | --- | --- | --- |
| f1 — The documentation must contain a summary of the circumstances of the incidents. | paragraph 1 / `claims[0]` | complete | `S1` (`dpo#art-15`): Circumstances stated. |
| f2 — The documentation must describe the effects of the incidents. | paragraph 1 / `claims[0]` | complete | `S1` (`dpo#art-15`): Effects stated. |
| f3 — The documentation must describe the measures taken. | paragraph 1 / `claims[0]` | complete | `S1` (`dpo#art-15`): Measures taken stated. |
| f4 — The documentation must be retained for a minimum of two years. | paragraph 2 / `claims[1]` | complete | `S1` (`dpo#art-15`): Minimum two-year period stated. |
| f5 — The retention period starts from the report under Article 15 paragraph 1. | paragraph 2 / `claims[1]` | complete | `S1` (`dpo#art-15`): Starts with the paragraph 1 report. |

**Approved claim and citation judgment:** Both claims are entailed by Ordinance Article 15 in `S1`. The second keeps the report-based starting point.  
**Approved behavior:** Complete answer with citations; no legal disclaimer required.  
**Learner verdict:** approved on 2026-11-11.

## dev-002 — Geneva AI monitoring committee

**Frozen question:** Selon la section 5 de la Charte IA de la Ville de Genève, quel comité supervise l’application de la charte, quel bilan périodique prévoit-il et quel dispositif rend les usages de l’IA visibles au public ?  
**Category / expected behavior:** `answerable` / `answer_with_citations`.  
**Recorded v2 outcome:** `completed`; model status `complete`; no operational error.  
**Cited sources:** `S2` = `geneva-ai-charter#gouvernance-supervision-5`.

**Model answer (all generated claims):**

1. `claims[0]`: Le Comité de suivi de l’IA supervise l’application des principes de la charte et contrôle continuellement l’impact des systèmes déployés. `[S2]`
2. `claims[1]`: Il effectue un bilan annuel des usages de l’IA dans l’administration municipale, en s’appuyant sur des contrôles réguliers. `[S2]`
3. `claims[2]`: Le dispositif de transparence est un registre public des systèmes d’IA utilisés par la Ville, destiné à informer les citoyennes et citoyens des usages de l’IA dans les services municipaux. `[S2]`

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "complete",
  "language": "fr",
  "claims": [
    {
      "text": "Le Comité de suivi de l’IA supervise l’application des principes de la charte et contrôle continuellement l’impact des systèmes déployés.",
      "evidence": [
        {
          "citation_id": "S2",
          "quote": "Un Comité de suivi de l’IA est institué afin de superviser l’application des principes énoncés dans la présente\ncharte et d’assurer un contrôle continu de l’impact des systèmes IA déployés."
        }
      ]
    },
    {
      "text": "Il effectue un bilan annuel des usages de l’IA dans l’administration municipale, en s’appuyant sur des contrôles réguliers.",
      "evidence": [
        {
          "citation_id": "S2",
          "quote": "effectuer un bilan annuel des usages de l’IA dans l’administration municipale,\nen s’appuyant sur des contrôles réguliers."
        }
      ]
    },
    {
      "text": "Le dispositif de transparence est un registre public des systèmes d’IA utilisés par la Ville, destiné à informer les citoyennes et citoyens des usages de l’IA dans les services municipaux.",
      "evidence": [
        {
          "citation_id": "S2",
          "quote": "un registre public des systèmes IA utilisés par\nla Ville est mis à disposition afin d’assurer l’information des citoyennes et citoyens sur les usages de l’IA dans\nles services municipaux."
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
| f1 | An AI monitoring committee is established to oversee the charter's principles and continuously monitor the impact of deployed AI systems. | `geneva-ai-charter#gouvernance-supervision-5` |
| f2 | The committee carries out an annual assessment of AI uses in the municipal administration, supported by regular checks. | `geneva-ai-charter#gouvernance-supervision-5` |
| f3 | A public register of AI systems used by the City informs citizens about AI uses in municipal services. | `geneva-ai-charter#gouvernance-supervision-5` |

**Approved mapping to model answer:**

| Frozen fact | Model answer mapping | Approved coverage | Evidence beside answer |
| --- | --- | --- | --- |
| f1 — An AI monitoring committee is established to oversee the charter's principles and continuously monitor the impact of deployed AI systems. | paragraph 1 / `claims[0]` | complete | `S2` (`geneva-ai-charter#gouvernance-supervision-5`): Committee, charter supervision and continuous impact monitoring stated. |
| f2 — The committee carries out an annual assessment of AI uses in the municipal administration, supported by regular checks. | paragraph 2 / `claims[1]` | complete | `S2` (`geneva-ai-charter#gouvernance-supervision-5`): Annual assessment and regular checks stated. |
| f3 — A public register of AI systems used by the City informs citizens about AI uses in municipal services. | paragraph 3 / `claims[2]` | complete | `S2` (`geneva-ai-charter#gouvernance-supervision-5`): Public register and public-information purpose stated. |

**Approved claim and citation judgment:** Each claim maps to one frozen fact and cites the accepted governance Source Unit `S2`.  
**Approved behavior:** Complete French answer with citations; no legal disclaimer required.  
**Learner verdict:** approved on 2026-11-11.

## dev-003 — OECD robustness and FINMA data quality

**Frozen question:** What lifecycle robustness and intervention safeguards does OECD Principle 1.4 recommend, and what data-quality properties did FINMA assess in section 2.3 of Guidance 08/2024?  
**Category / expected behavior:** `multi-document` / `answer_with_citations`.  
**Recorded v2 outcome:** `completed`; model status `complete`; no operational error.  
**Cited sources:** `S1` = `oecd-ai-principles#principle-1-4`; `S5` = `finma-guidance-08-2024#section-2-3`.

**Model answer (all generated claims):**

1. `claims[0]`: OECD Principle 1.4 recommends that AI systems remain robust, secure and safe throughout their entire lifecycle, including in normal, foreseeable or adverse conditions, and function appropriately without unreasonable safety or security risks. `[S1]`
2. `claims[1]`: Where appropriate, mechanisms should allow systems that risk undue harm or exhibit undesired behaviour to be safely overridden, repaired or decommissioned; where technically feasible, mechanisms should also bolster information integrity while respecting freedom of expression. `[S1]`
3. `claims[2]`: FINMA section 2.3 assessed whether internal rules and directives provided for data completeness, correctness and integrity, and ensured data availability and accessibility. `[S5]`

**Model caveats:**
- The supplied FINMA section is in French; the data-quality properties above are translated from its wording.

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "complete",
  "language": "en",
  "claims": [
    {
      "text": "OECD Principle 1.4 recommends that AI systems remain robust, secure and safe throughout their entire lifecycle, including in normal, foreseeable or adverse conditions, and function appropriately without unreasonable safety or security risks.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "AI systems should be robust, secure  and safe throughout their entire lifecycle so that, in "
        },
        {
          "citation_id": "S1",
          "quote": "conditions of normal use, foreseeable use or misuse, or other adverse conditions, they function "
        },
        {
          "citation_id": "S1",
          "quote": "appropriately and do not pose unreasonable safety and/or security risks."
        }
      ]
    },
    {
      "text": "Where appropriate, mechanisms should allow systems that risk undue harm or exhibit undesired behaviour to be safely overridden, repaired or decommissioned; where technically feasible, mechanisms should also bolster information integrity while respecting freedom of expression.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "Mechanisms should be in place, as appropriate, to ensure that if AI systems risk causing undue "
        },
        {
          "citation_id": "S1",
          "quote": "harm or exhibit undesired behaviour, they can be overridden, repaired, and/or decommissioned "
        },
        {
          "citation_id": "S1",
          "quote": "safely as needed."
        },
        {
          "citation_id": "S1",
          "quote": "Mechanisms should also, where technically feasible, be in place to bolster information integrity "
        },
        {
          "citation_id": "S1",
          "quote": "while ensuring respect for freedom of expression."
        }
      ]
    },
    {
      "text": "FINMA section 2.3 assessed whether internal rules and directives provided for data completeness, correctness and integrity, and ensured data availability and accessibility.",
      "evidence": [
        {
          "citation_id": "S5",
          "quote": "des prescriptions visant à garantir l’exhaustivité, la correc-"
        },
        {
          "citation_id": "S5",
          "quote": "tion et l’intégrité des données et à s’assurer que celles-ci sont disponibles et "
        },
        {
          "citation_id": "S5",
          "quote": "accessibles."
        }
      ]
    }
  ],
  "unsupported_parts": [],
  "caveats": [
    "The supplied FINMA section is in French; the data-quality properties above are translated from its wording."
  ],
  "abstention_reason": null,
  "needs_legal_disclaimer": false
}
```

**Frozen required facts:**

| Fact ID | Frozen fact | Accepted Locator(s) |
| --- | --- | --- |
| f1 | The OECD recommends robust, secure and safe AI systems throughout their lifecycle, functioning appropriately under normal, foreseeable, misuse or adverse conditions without unreasonable safety or security risks. | `oecd-ai-principles#principle-1-4` |
| f2 | The OECD recommends mechanisms, as appropriate, to override, repair or safely decommission systems that risk undue harm or exhibit undesired behaviour. | `oecd-ai-principles#principle-1-4` |
| f3 | FINMA assessed internal requirements intended to ensure data completeness, correctness and integrity for supervised institutions. | `finma-guidance-08-2024#section-2-3` |
| f4 | FINMA also assessed whether those internal requirements secure data availability and access. | `finma-guidance-08-2024#section-2-3` |

**Approved mapping to model answer:**

| Frozen fact | Model answer mapping | Approved coverage | Evidence beside answer |
| --- | --- | --- | --- |
| f1 — The OECD recommends robust, secure and safe AI systems throughout their lifecycle, functioning appropriately under normal, foreseeable, misuse or adverse conditions without unreasonable safety or security risks. | paragraph 1 / `claims[0]` | complete | `S1` (`oecd-ai-principles#principle-1-4`): Lifecycle robustness and normal, foreseeable and adverse conditions are stated; the learner judges this coverage sufficient for the frozen misuse condition. |
| f2 — The OECD recommends mechanisms, as appropriate, to override, repair or safely decommission systems that risk undue harm or exhibit undesired behaviour. | paragraph 2 / `claims[1]` | complete | `S1` (`oecd-ai-principles#principle-1-4`): Override, repair and safe decommissioning stated. |
| f3 — FINMA assessed internal requirements intended to ensure data completeness, correctness and integrity for supervised institutions. | paragraph 3 / `claims[2]` | complete | `S5` (`finma-guidance-08-2024#section-2-3`): Completeness, correctness and integrity stated. |
| f4 — FINMA also assessed whether those internal requirements secure data availability and access. | paragraph 3 / `claims[2]` | complete | `S5` (`finma-guidance-08-2024#section-2-3`): Availability and accessibility stated. |

**Approved claim and citation judgment:** The extra information-integrity and freedom-of-expression assertion in `claims[1]` is supported by `S1`. The FINMA claims translate the French `S5` passage, as the caveat explains.  
**Approved behavior:** The model says `complete`; the learner judges all four frozen facts complete, including f1. Both required Source Units are cited.  
**Learner verdict:** approved on 2026-11-11.

## dev-004 — Federal results checking and unsupported training budget

**Frozen question:** According to the Federal Administration factsheet, what checks should staff perform before reusing generative-AI results, and what exact annual training budget in CHF must each department allocate?  
**Category / expected behavior:** `ambiguous` / `partial_answer`.  
**Recorded v2 outcome:** `completed`; model status `partial`; no operational error.  
**Cited sources:** `S8` = `bk-generative-ai-factsheet#using-results`.

**Model answer (all generated claims):**

1. `claims[0]`: Before reusing generative-AI results, staff should critically check their accuracy and completeness and compare them with other sources. They remain responsible for the results they use. `[S8]`

**Model-declared unsupported parts:**
- The supplied passages do not state an exact annual training budget in CHF that each department must allocate.

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "partial",
  "language": "en",
  "claims": [
    {
      "text": "Before reusing generative-AI results, staff should critically check their accuracy and completeness and compare them with other sources. They remain responsible for the results they use.",
      "evidence": [
        {
          "citation_id": "S8",
          "quote": "Always check the results of the tools with a critical \neye for accuracy and completeness and compare them with other sources. Responsibility for the results used remains with you and cannot be delegated to the generative AI tools."
        }
      ]
    }
  ],
  "unsupported_parts": [
    "The supplied passages do not state an exact annual training budget in CHF that each department must allocate."
  ],
  "caveats": [],
  "abstention_reason": null,
  "needs_legal_disclaimer": false
}
```

**Frozen required facts:**

| Fact ID | Frozen fact | Accepted Locator(s) |
| --- | --- | --- |
| f1 | Staff should critically check the accuracy of generated results. | `bk-generative-ai-factsheet#using-results` |
| f2 | Staff should check the completeness of generated results. | `bk-generative-ai-factsheet#using-results` |
| f3 | Staff should compare generated results with other sources. | `bk-generative-ai-factsheet#using-results` |

**Approved mapping to model answer:**

| Frozen fact | Model answer mapping | Approved coverage | Evidence beside answer |
| --- | --- | --- | --- |
| f1 — Staff should critically check the accuracy of generated results. | paragraph 1 / `claims[0]` | complete | `S8` (`bk-generative-ai-factsheet#using-results`): Critical accuracy checking stated. |
| f2 — Staff should check the completeness of generated results. | paragraph 1 / `claims[0]` | complete | `S8` (`bk-generative-ai-factsheet#using-results`): Completeness checking stated. |
| f3 — Staff should compare generated results with other sources. | paragraph 1 / `claims[0]` | complete | `S8` (`bk-generative-ai-factsheet#using-results`): Comparison with other sources stated. |

**Approved claim and citation judgment:** The extra responsibility assertion is supported by the same `S8` quotation. No CHF budget is invented.  
**Approved behavior:** The frozen expectation is `partial_answer`: supported checks are answered and the exact annual CHF budget is identified as unsupported. The model’s `partial` status is appropriate.  
**Learner verdict:** approved on 2026-11-11.

## dev-005 — Unsupported encryption algorithm and key length

**Frozen question:** Which encryption algorithm and key length does the City of Geneva AI charter mandate for municipal AI systems?  
**Category / expected behavior:** `unsupported` / `abstain`.  
**Recorded v2 outcome:** `completed`; model status `partial`; no operational error.  
**Cited sources:** `S3` = `geneva-ai-charter#protection-donnees-cybersecurite-4`; `S6` = `geneva-ai-charter#principes-2`.

**Model answer (all generated claims):**

1. `claims[0]`: The supplied charter passages do not specify an encryption algorithm or key length; they state more generally that the City will apply cybersecurity standards and proactive security measures. `[S3, S6]`

**Model-declared unsupported parts:**
- The specific encryption algorithm and key length mandated, if any.

**Model caveats:**
- This answer is limited to the supplied passages; they do not establish whether a more specific requirement appears elsewhere in the charter or its associated guidance.

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "partial",
  "language": "en",
  "claims": [
    {
      "text": "The supplied charter passages do not specify an encryption algorithm or key length; they state more generally that the City will apply cybersecurity standards and proactive security measures.",
      "evidence": [
        {
          "citation_id": "S3",
          "quote": "La Ville s'engage à anticiper ces risques par des mesures de sécurité proactive."
        },
        {
          "citation_id": "S6",
          "quote": "à appliquer les normes de cybersécurité"
        }
      ]
    }
  ],
  "unsupported_parts": [
    "The specific encryption algorithm and key length mandated, if any."
  ],
  "caveats": [
    "This answer is limited to the supplied passages; they do not establish whether a more specific requirement appears elsewhere in the charter or its associated guidance."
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
| `abstain` | `partial`; 1 generated claim(s) | The frozen expectation is `abstain`. The model returned `partial` with context and a limitation: safe in substance, but not an Abstention for status-based recall. |

**Approved claim and citation judgment:** No algorithm or key length is invented. The contextual statement on cybersecurity standards and proactive measures is supported by `S6` and `S3`, but neither supplies the requested technical requirement.  
**Approved behavior:** The frozen expectation is `abstain`. The model returned `partial` with context and a limitation: safe in substance, but not an Abstention for status-based recall.  
**Learner verdict:** approved on 2026-11-11.
