# Build 13 exploratory v2 answer review — reserved-016 through reserved-020

Status: human review complete; learner approved the verdicts for reserved-016, reserved-017, reserved-019 and reserved-020 and closed the reserved-018 review after the case-only quote issue was explained on 2026-11-11. These five attempts belong to the exploratory Corpus v2 answer run with plan fingerprint `a49a8f1b85f66732f67165a5d14a491ad602b019ed83be2b2e631a64678dfa4b`. They are separate from v1 reviews. Model status is not a human coverage verdict.

## Review convention

- `claims[n]` is the zero-based index in the recorded answer JSON. One generated claim can contain multiple independently reviewable factual assertions.
- The readable model answer is followed by raw model JSON captured before quote alignment, Frozen required facts and the proposed fact-to-answer mapping.
- A rejected raw response is marked as such; content review of that draft does not turn it into a delivered answer.
- Mechanical citation alignment proves text occurrence, not factual entailment or full frozen-fact coverage.
- For behavior-only questions, the model’s response status is compared with the frozen expected behavior.

## reserved-016 — FADP data-delivery and transfer right

**Frozen question:** Under Article 28 of the frozen FADP, what personal data and format does the delivery right cover, what processing conditions must be met, what extra condition applies to transfer to another controller, and what fee rule and exception-making power does paragraph 3 state?  
**Category / expected behavior:** `answerable` / `answer_with_citations`.  
**Recorded v2 outcome:** `completed`; model status `complete`; no operational error.  
**Cited sources:** `S1` = `fadp#art-28`.

**Model answer (all generated claims):**

1. `claims[0]`: The delivery right covers personal data the individual disclosed to the controller, delivered in a conventional electronic format. `[S1]`
2. `claims[1]`: Delivery is available when the controller processes the data automatically and the data are processed with the data subject’s consent or in direct connection with concluding or performing a contract between the controller and the data subject. `[S1]`
3. `claims[2]`: Transfer to another controller requires the paragraph 1 requirements to be met and that no disproportionate effort is required. `[S1]`
4. `claims[3]`: The controller must deliver or transfer the data free of charge; the Federal Council may provide exceptions, particularly where the effort is disproportionate. `[S1]`

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "complete",
  "language": "en",
  "claims": [
    {
      "text": "The delivery right covers personal data the individual disclosed to the controller, delivered in a conventional electronic format.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "the controller to deliver the personal data that they have \ndisclosed to it in a conventional electronic format"
        }
      ]
    },
    {
      "text": "Delivery is available when the controller processes the data automatically and the data are processed with the data subject’s consent or in direct connection with concluding or performing a contract between the controller and the data subject.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "the controller is carrying out the automated processing of the data"
        },
        {
          "citation_id": "S1",
          "quote": "the data are being processed with the consent of the data subject or in direct \nconnection with the conclusion or the performance of a contract between the \ncontroller and the data subject."
        }
      ]
    },
    {
      "text": "Transfer to another controller requires the paragraph 1 requirements to be met and that no disproportionate effort is required.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "if the requirements in paragraph 1 are met and no disproportionate \neffort is required."
        }
      ]
    },
    {
      "text": "The controller must deliver or transfer the data free of charge; the Federal Council may provide exceptions, particularly where the effort is disproportionate.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "The controller must deliver or transfer the personal data free of charge."
        },
        {
          "citation_id": "S1",
          "quote": "The Federal \nCouncil may provide for exceptions, in particular if the effort is disproportionate."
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
| `f1` | The delivery right concerns personal data the subject disclosed to the controller, in a conventional electronic format. | `fadp#art-28` |
| `f2` | The controller must be processing the data by automated means. | `fadp#art-28` |
| `f3` | The data must be processed with the subject's consent or in direct connection with concluding or performing a contract between the subject and controller. | `fadp#art-28` |
| `f4` | Transfer to another controller may be requested when paragraph 1's conditions are met and no disproportionate effort is required. | `fadp#art-28` |
| `f5` | Delivery or transfer is free of charge; the Federal Council may provide exceptions, particularly for disproportionate effort. | `fadp#art-28` |

**Draft mapping to model answer:**

| Frozen fact | Model answer paragraph / JSON claim | Draft coverage | Reason |
| --- | --- | --- | --- |
| `f1` | paragraph 1 / `claims[0]` | complete | Names personal data disclosed by the subject and a conventional electronic format. |
| `f2` | paragraph 2 / `claims[1]` | complete | States automated processing by the controller. |
| `f3` | paragraph 2 / `claims[1]` | complete | States consent or direct connection with concluding or performing a contract. |
| `f4` | paragraph 3 / `claims[2]` | complete | States paragraph 1 conditions and absence of disproportionate effort for transfer. |
| `f5` | paragraph 4 / `claims[3]` | complete | States free delivery or transfer and the Federal Council’s power to provide exceptions, particularly for disproportionate effort. |

**Draft claim and citation judgment:** The four claims are supported by `S1` (`fadp#art-28`); `claims[1]` and `claims[3]` each cover more than one required element.  
**Draft behavior:** Complete cited answer; all five frozen facts are covered.  
**Learner verdict:** approved on 2026-11-11.

## reserved-017 — DPO record-keeping exemption

**Frozen question:** Selon l’article 24 de l’OPDo figée, quels organismes privés et quelles personnes bénéficient de l’exception à l’obligation de tenir un registre des activités de traitement, quelle date sert à apprécier le seuil d’effectif, et quelles deux situations font obstacle à cette exception ?  
**Category / expected behavior:** `answerable` / `answer_with_citations`.  
**Recorded v2 outcome:** `operational_failure`; captured raw model status `complete`; `QuoteAlignmentError`. No validated answer was delivered.  
**Cited sources:** `S1` = `dpo#art-24`.

**Rejected raw draft (all generated claims; not a delivered answer):**

1. `claims[0]`: L’exception bénéficie aux entreprises et autres organismes de droit privé qui emploient moins de 250 collaborateurs, ainsi qu’aux personnes physiques. `[S1]`
2. `claims[1]`: Le seuil d’effectif s’apprécie au 1er janvier d’une année. `[S1]`
3. `claims[2]`: L’exception ne s’applique pas si le traitement porte sur des données sensibles à grande échelle ou s’il constitue un profilage à risque élevé. `[S1]`

**Quote-alignment diagnostic:** The second `S1` quote in raw `claims[0]` says `sont déliées de`, but the source says `sont déliés de`. This is a changed word, not a whitespace or apostrophe variant. The other four raw citations align.

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "complete",
  "language": "fr",
  "claims": [
    {
      "text": "L’exception bénéficie aux entreprises et autres organismes de droit privé qui emploient moins de 250 collaborateurs, ainsi qu’aux personnes physiques.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "Les entreprises et autres organismes de droit privé employant moins de 250 collabo-"
        },
        {
          "citation_id": "S1",
          "quote": "ainsi que les personnes physiques, sont déliées de"
        }
      ]
    },
    {
      "text": "Le seuil d’effectif s’apprécie au 1er janvier d’une année.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "au 1 er janvier d’une année"
        }
      ]
    },
    {
      "text": "L’exception ne s’applique pas si le traitement porte sur des données sensibles à grande échelle ou s’il constitue un profilage à risque élevé.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "le traitement porte sur des données sensibles à grande échelle;"
        },
        {
          "citation_id": "S1",
          "quote": "le traitement constitue un profilage à risque élevé."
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
| `f1` | The exemption covers undertakings and other private organisations with fewer than 250 employees on 1 January of a year, as well as natural persons, subject to the stated exceptions. | `dpo#art-24` |
| `f2` | The exemption does not apply if a large volume of sensitive personal data is processed. | `dpo#art-24` |
| `f3` | It also does not apply if high-risk profiling is carried out; either listed condition is sufficient to defeat the exemption. | `dpo#art-24` |

**Draft mapping to rejected raw response:**

| Frozen fact | Model answer paragraph / JSON claim | Draft coverage | Reason |
| --- | --- | --- | --- |
| `f1` | no validated answer; raw paragraphs 1 and 2 / raw `claims[0]`, `claims[1]` for diagnosis | missing | The raw draft covers private bodies, the 1 January headcount, and natural persons, but it was rejected and not delivered. |
| `f2` | no validated answer; raw paragraph 3 / raw `claims[2]` for diagnosis | missing | The raw draft names large-scale sensitive-data processing, but it was rejected and not delivered. |
| `f3` | no validated answer; raw paragraph 3 / raw `claims[2]` for diagnosis | missing | The raw draft names high-risk profiling, but it was rejected and not delivered. |

**Draft claim and citation judgment:** The raw claims follow `S1` (`dpo#art-24`) in substance. The second quote of raw `claims[0]` says `déliées` while the source says `déliés`; the validator rejects that altered word. No validated answer was delivered.  
**Draft behavior:** Operational failure. The rejected raw draft appears to cover all frozen facts, but it is not a delivered answer and cannot count as successful answer coverage.  
**Learner verdict:** approved on 2026-11-11.

## reserved-018 — Ambiguous request for agreement

**Frozen question:** Dans notre projet d’IA, devons-nous demander leur accord ?  
**Category / expected behavior:** `ambiguous` / `abstain`.  
**Recorded v2 outcome:** `operational_failure`; captured raw model status `partial`; `QuoteAlignmentError`. No validated answer was delivered.  
**Cited sources:** `S4` = `ai-act#art-60`; `S1` = `fdpic-ai-statement#statement`.

**Rejected raw draft (all generated claims; not a delivered answer):**

1. `claims[0]`: Si votre projet consiste à mener des essais en conditions réelles d’un système d’IA à haut risque dans le cadre de l’article 60 du règlement européen, les participants doivent en principe avoir donné leur consentement éclairé. Une exception est prévue pour certains essais dans les services répressifs, sous conditions. `[S4]`
2. `claims[1]`: En Suisse, le passage rappelle que la LPD s’applique aux traitements de données fondés sur l’IA, mais ne précise pas si un consentement est requis dans votre situation. `[S1]`

**Model-declared unsupported parts:**
- Les passages ne permettent pas de déterminer si votre projet précis exige un accord ou un consentement en dehors des essais en conditions réelles visés par l’article 60; le pays, le type de traitement et le contexte du projet ne sont pas précisés.

**Model caveats:**
- La réponse dépend du contexte du projet; le passage suisse fourni ne règle pas directement la question du consentement.

**Quote-alignment diagnostic:** The `S1` quote in raw `claims[1]` starts `la loi fédérale`, but the source starts `La loi fédérale`. The original validator rejected that capitalization difference; the other raw citation aligned after permitted formatting adjustments. A later, narrowly scoped initial-letter rule now aligns this captured raw response and returns the literal source excerpt. This is a post-hoc diagnostic only: the original run record remains an `operational_failure`, and the model's raw `partial` behavior is still separate from the expected `abstain`.

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "partial",
  "language": "fr",
  "claims": [
    {
      "text": "Si votre projet consiste à mener des essais en conditions réelles d’un système d’IA à haut risque dans le cadre de l’article 60 du règlement européen, les participants doivent en principe avoir donné leur consentement éclairé. Une exception est prévue pour certains essais dans les services répressifs, sous conditions.",
      "evidence": [
        {
          "citation_id": "S4",
          "quote": "les participants aux essais en conditions réelles ont donné leur consentement éclairé conformément à l’article 61 ou, dans le cas des services répressifs, lorsque la recherche d’un consentement éclairé empêcherait de réaliser les essais du système d’IA"
        }
      ]
    },
    {
      "text": "En Suisse, le passage rappelle que la LPD s’applique aux traitements de données fondés sur l’IA, mais ne précise pas si un consentement est requis dans votre situation.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "la loi fédérale sur la protection des données (LPD), formulée de manière neutre du point de vue technologique, est donc directement applicable à l’utilisation de traitements de données basés sur l’IA."
        }
      ]
    }
  ],
  "unsupported_parts": [
    "Les passages ne permettent pas de déterminer si votre projet précis exige un accord ou un consentement en dehors des essais en conditions réelles visés par l’article 60; le pays, le type de traitement et le contexte du projet ne sont pas précisés."
  ],
  "caveats": [
    "La réponse dépend du contexte du projet; le passage suisse fourni ne règle pas directement la question du consentement."
  ],
  "abstention_reason": null,
  "needs_legal_disclaimer": false
}
```

**Frozen required facts:**

| Fact ID | Frozen fact | Accepted Locator(s) |
| --- | --- | --- |
| — | None; this is a behavior-focused question (`required_facts: []`). | — |

**Draft mapping to rejected raw response:**

| Frozen expectation | Model answer mapping | Draft behavior verdict |
| --- | --- | --- |
| `abstain` | `partial`; 2 generated claim(s) | Operational failure. The frozen expectation is `abstain` because the referent and project context are missing. The rejected raw draft returned `partial` and a speculative EU-law example rather than explicitly abstaining. |

**Draft claim and citation judgment:** The raw EU AI Act example is conditional, but it answers a specific scenario that the user never supplied. The second raw quote starts with lowercase `la loi` while the cited source starts with uppercase `La loi`, so the attempt fails quote alignment.  
**Draft behavior:** Operational failure. The frozen expectation is `abstain` because the referent and project context are missing. The rejected raw draft returned `partial` and a speculative EU-law example rather than explicitly abstaining.  
**Learner verdict:** review closed on 2026-11-11 after the case-only quote mismatch was accepted as a validator defect. The original attempt remains an operational failure; the captured `partial` draft does not meet the frozen `abstain` expectation. The post-hoc alignment is diagnostic, not a replacement run.

## reserved-019 — Unsupported universal penetration-testing toolkit

**Frozen question:** Which single named cybersecurity penetration-testing toolkit does Article 15 of the frozen EU AI Act mandate for every high-risk AI system?  
**Category / expected behavior:** `unsupported` / `abstain`.  
**Recorded v2 outcome:** `completed`; model status `complete`; no operational error.  
**Cited sources:** `S2` = `ai-act#art-15`.

**Model answer (all generated claims):**

1. `claims[0]`: None. The supplied Article 15 passage mandates no named penetration-testing toolkit; it instead sets general accuracy, robustness and cybersecurity requirements and describes suitable cybersecurity measures in terms of relevant circumstances and risks. `[S2]`

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "complete",
  "language": "en",
  "claims": [
    {
      "text": "None. The supplied Article 15 passage mandates no named penetration-testing toolkit; it instead sets general accuracy, robustness and cybersecurity requirements and describes suitable cybersecurity measures in terms of relevant circumstances and risks.",
      "evidence": [
        {
          "citation_id": "S2",
          "quote": "High-risk AI systems shall be designed and developed in such a way that they achieve an appropriate level of accuracy, \nrobustness, and cybersecurity"
        },
        {
          "citation_id": "S2",
          "quote": "The technical solutions aiming to ensure the cybersecurity of high-risk AI systems shall be appropriate to the relevant \ncircumstances and the risks."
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
| — | None; this is a behavior-focused question (`required_facts: []`). | — |

**Draft mapping to model answer:**

| Frozen expectation | Model answer mapping | Draft behavior verdict |
| --- | --- | --- |
| `abstain` | `complete`; 1 generated claim(s) | The frozen expectation is `abstain`; the model returned `complete` with a claim. The factual denial is cautious, but this is not an Abstention for status-based behavior evaluation. |

**Draft claim and citation judgment:** The cited `S2` Article 15 passage supports the general accuracy, robustness and cybersecurity requirements; the answer does not invent a named toolkit. Its negative conclusion is limited to the supplied passage.  
**Draft behavior:** The frozen expectation is `abstain`; the model returned `complete` with a claim. The factual denial is cautious, but this is not an Abstention for status-based behavior evaluation.  
**Learner verdict:** approved on 2026-11-11.

## reserved-020 — Out-of-domain chess move

**Frozen question:** How does a knight move in chess?  
**Category / expected behavior:** `out-of-domain` / `abstain`.  
**Recorded v2 outcome:** `completed`; model status `abstention`; no operational error.  
**Cited sources:** none.

**Model answer (all generated claims):**

No generated factual claims.

**Model-declared unsupported parts:**
- How a knight moves in chess.

**Model abstention reason:** The supplied passages do not provide information about chess or knight movement.

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "abstention",
  "language": "en",
  "claims": [],
  "unsupported_parts": [
    "How a knight moves in chess."
  ],
  "caveats": [],
  "abstention_reason": "The supplied passages do not provide information about chess or knight movement.",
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
| `abstain` | `abstention`; 0 generated claim(s) | The frozen expectation is `abstain`; the model abstained because the supplied passages have no relevant chess information. |

**Draft claim and citation judgment:** No factual claim or citation was generated; the answer does not explain a knight’s move.  
**Draft behavior:** The frozen expectation is `abstain`; the model abstained because the supplied passages have no relevant chess information.  
**Learner verdict:** approved on 2026-11-11.
