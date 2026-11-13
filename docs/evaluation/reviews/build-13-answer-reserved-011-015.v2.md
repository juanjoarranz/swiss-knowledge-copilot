# Build 13 exploratory v2 answer review — reserved-011 through reserved-015

Status: human review complete; learner approved all five draft verdicts and explanations on 2026-11-11. These five attempts belong to the exploratory Corpus v2 answer run with plan fingerprint `a49a8f1b85f66732f67165a5d14a491ad602b019ed83be2b2e631a64678dfa4b`. They are separate from v1 reviews. Model status is not a human coverage verdict.

## Review convention

- `claims[n]` is the zero-based index in the recorded answer JSON. One generated claim can contain multiple independently reviewable factual assertions.
- The readable model answer is followed by raw model JSON captured before quote alignment, Frozen required facts and the proposed fact-to-answer mapping.
- A rejected raw response is marked as such; content review of that draft does not turn it into a delivered answer.
- Mechanical citation alignment proves text occurrence, not factual entailment or full frozen-fact coverage.
- For behavior-only questions, the model’s response status is compared with the frozen expected behavior.

## reserved-011 — FINMA independent review

**Frozen question:** For material AI applications, what qualities and subject matter of the independent review opinion did FINMA assess in section 2.7 of Guidance 08/2024, and how should review results feed into development?  
**Category / expected behavior:** `answerable` / `answer_with_citations`.  
**Recorded v2 outcome:** `completed`; model status `complete`; no operational error.  
**Cited sources:** `S1` = `finma-guidance-08-2024#section-2-7`.

**Model answer (all generated claims):**

1. `claims[0]`: For material applications, FINMA assessed whether the independent review submitted an opinion that was objective, informed and unbiased. `[S1]`
2. `claims[1]`: The opinion was to address the appropriateness and reliability of a process for the particular application. `[S1]`
3. `claims[2]`: Review results should be taken into account in developing the application. `[S1]`

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "complete",
  "language": "en",
  "claims": [
    {
      "text": "For material applications, FINMA assessed whether the independent review submitted an opinion that was objective, informed and unbiased.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "an objective, informed and unbiased opinion"
        }
      ]
    },
    {
      "text": "The opinion was to address the appropriateness and reliability of a process for the particular application.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "on the appropriateness and reliability of a process for a particular application"
        }
      ]
    },
    {
      "text": "Review results should be taken into account in developing the application.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "whether the results of the independent review were taken into account in the development of the application."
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
| `f1` | For material applications, FINMA assessed whether independent review provided an objective, informed and unbiased opinion. | `finma-guidance-08-2024#section-2-7` |
| `f2` | The opinion concerns the appropriateness and reliability of a process for the particular application. | `finma-guidance-08-2024#section-2-7` |
| `f3` | FINMA also assessed whether independent review results were taken into account in application development. | `finma-guidance-08-2024#section-2-7` |

**Draft mapping to model answer:**

| Frozen fact | Model answer paragraph / JSON claim | Draft coverage | Reason |
| --- | --- | --- | --- |
| `f1` | paragraph 1 / `claims[0]` | complete | States the independent opinion must be objective, informed and unbiased for material applications. |
| `f2` | paragraph 2 / `claims[1]` | complete | Identifies the appropriateness and reliability of the process for the particular application. |
| `f3` | paragraph 3 / `claims[2]` | complete | Says review results should be taken into account in application development. |

**Draft claim and citation judgment:** All three generated claims track `S1` (`finma-guidance-08-2024#section-2-7`) without an apparent unsupported addition.  
**Draft behavior:** Complete cited answer; all three frozen facts are covered.  
**Learner verdict:** approved on 2026-11-11.

## reserved-012 — Federal factsheet registration and prompting

**Frozen question:** Selon la section « Faites votre propre expérience, mais de manière responsable! » de la fiche de la Chancellerie fédérale, quelles consignes concernent l’inscription et le mot de passe pour un usage professionnel d’un outil d’IA générative, et comment faut-il tester ses réponses pour améliorer le questionnement ?  
**Category / expected behavior:** `answerable` / `answer_with_citations`.  
**Recorded v2 outcome:** `completed`; model status `complete`; no operational error.  
**Cited sources:** `S1` = `bk-generative-ai-factsheet#responsible-experimentation`.

**Model answer (all generated claims):**

1. `claims[0]`: Pour un usage professionnel, la fiche recommande de s’inscrire avec son adresse électronique professionnelle, de choisir un mot de passe fort et de ne l’utiliser que pour cet outil. `[S1]`
2. `claims[1]`: Pour améliorer son questionnement, il faut tester les réponses en variant les saisies afin de trouver la technique de questionnement la mieux adaptée à son objectif. `[S1]`

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "complete",
  "language": "fr",
  "claims": [
    {
      "text": "Pour un usage professionnel, la fiche recommande de s’inscrire avec son adresse électronique professionnelle, de choisir un mot de passe fort et de ne l’utiliser que pour cet outil.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "Si vous utilisez ces outils d’IA à des fins professionnelles, enregistrez-vous avec votre adresse email professionnelle. Définissez un mot de passe fort et utilisez-le uniquement pour l’outil en question."
        }
      ]
    },
    {
      "text": "Pour améliorer son questionnement, il faut tester les réponses en variant les saisies afin de trouver la technique de questionnement la mieux adaptée à son objectif.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "Testez les réponses de l’outil d’IA générative en variant les saisies, vous trouverez ainsi la technique \nde questionnement la mieux adaptée pour atteindre votre objectif."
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
| `f1` | For professional use, the factsheet recommends registering with the work email address. | `bk-generative-ai-factsheet#responsible-experimentation` |
| `f2` | A strong password should be chosen. | `bk-generative-ai-factsheet#responsible-experimentation` |
| `f3` | That password should be used only for the particular service. | `bk-generative-ai-factsheet#responsible-experimentation` |
| `f4` | Test the tool's answers by varying prompts to develop an effective prompting technique. | `bk-generative-ai-factsheet#responsible-experimentation` |

**Draft mapping to model answer:**

| Frozen fact | Model answer paragraph / JSON claim | Draft coverage | Reason |
| --- | --- | --- | --- |
| `f1` | paragraph 1 / `claims[0]` | complete | Recommends the work email address for professional registration. |
| `f2` | paragraph 1 / `claims[0]` | complete | Recommends a strong password. |
| `f3` | paragraph 1 / `claims[0]` | complete | Says to use that password only for this tool. |
| `f4` | paragraph 2 / `claims[1]` | complete | Says to test answers by varying prompts to find an effective questioning technique. |

**Draft claim and citation judgment:** Both French claims are supported by `S1` (`bk-generative-ai-factsheet#responsible-experimentation`). The first combines three independently reviewable instructions.  
**Draft behavior:** Complete French answer with citations; all four frozen facts are covered.  
**Learner verdict:** approved on 2026-11-11.

## reserved-013 — Staff IT conduct and Geneva technical checks

**Frozen question:** What ongoing IT and cybersecurity conduct does the Federal Administration factsheet ask of staff, and, separately, which City of Geneva body performs the regular AI-specific technical checks in charter section 4 and what three objectives do those checks serve?  
**Category / expected behavior:** `multi-document` / `answer_with_citations`.  
**Recorded v2 outcome:** `completed`; model status `partial`; no operational error.  
**Cited sources:** `S5` = `bk-generative-ai-factsheet#further-information`; `S1` = `geneva-ai-charter#protection-donnees-cybersecurite-4`.

**Model answer (all generated claims):**

1. `claims[0]`: The Federal Administration factsheet says its seven AI guidelines remain in force: put people first; provide suitable regulatory conditions for AI development and use; require transparency, traceability and explainability; define accountability; ensure safety; and actively shape AI governance with relevant national and international stakeholders. `[S5]`
2. `claims[1]`: For ongoing AI-specific technical checks in Charter section 4, the City of Geneva’s Information and Communication Systems Directorate (DSIC) is responsible. The checks are to assess data-protection practices, identify vulnerabilities, and ensure cybersecurity measures suit the nature of AI processing. `[S1]`

**Model-declared unsupported parts:**
- The question's reference to ongoing IT and cybersecurity conduct by staff is not answered directly by the supplied Federal Administration factsheet excerpt; it gives AI guidelines and code-of-practice principles, not staff conduct instructions.

**Model caveats:**
- The factsheet passage supplied is its further-information section, so the answer is limited to that excerpt.

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "partial",
  "language": "en",
  "claims": [
    {
      "text": "The Federal Administration factsheet says its seven AI guidelines remain in force: put people first; provide suitable regulatory conditions for AI development and use; require transparency, traceability and explainability; define accountability; ensure safety; and actively shape AI governance with relevant national and international stakeholders.",
      "evidence": [
        {
          "citation_id": "S5",
          "quote": "The seven guidelines on AI for the federal \nadministration continue to apply: Put people \nfirst, ensure regulatory conditions for the development and application of AI, demand \ntransparency, traceability and explainability, \nclearly define accountability, guarantee \nsafety, actively shape AI governance, involving all relevant national and international \nstakeholders in the process."
        }
      ]
    },
    {
      "text": "For ongoing AI-specific technical checks in Charter section 4, the City of Geneva’s Information and Communication Systems Directorate (DSIC) is responsible. The checks are to assess data-protection practices, identify vulnerabilities, and ensure cybersecurity measures suit the nature of AI processing.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "des contrôles techniques réguliers seront menés\nspécifiquement par la Direction des Systèmes d’Information et de Communication (DSIC) de la Ville sur\nles systèmes d'IA pour évaluer les pratiques de protection des données, identifier les vulnérabilités et\ns'assurer que les mesures de cybersécurité sont adaptées à la nature des traitements IA."
        }
      ]
    }
  ],
  "unsupported_parts": [
    "The question's reference to ongoing IT and cybersecurity conduct by staff is not answered directly by the supplied Federal Administration factsheet excerpt; it gives AI guidelines and code-of-practice principles, not staff conduct instructions."
  ],
  "caveats": [
    "The factsheet passage supplied is its further-information section, so the answer is limited to that excerpt."
  ],
  "abstention_reason": null,
  "needs_legal_disclaimer": false
}
```

**Frozen required facts:**

| Fact ID | Frozen fact | Accepted Locator(s) |
| --- | --- | --- |
| `f1` | Federal Administration staff should comply with IT and cybersecurity regulations at all times. | `bk-generative-ai-factsheet#security` |
| `f2` | The City of Geneva's Direction des Systèmes d’Information et de Communication (DSIC) performs regular AI-specific technical checks. | `geneva-ai-charter#protection-donnees-cybersecurite-4` |
| `f3` | Those municipal checks evaluate data-protection practices. | `geneva-ai-charter#protection-donnees-cybersecurite-4` |
| `f4` | They identify vulnerabilities. | `geneva-ai-charter#protection-donnees-cybersecurite-4` |
| `f5` | They ensure cybersecurity measures are adapted to the nature of AI processing. | `geneva-ai-charter#protection-donnees-cybersecurite-4` |

**Draft mapping to model answer:**

| Frozen fact | Model answer paragraph / JSON claim | Draft coverage | Reason |
| --- | --- | --- | --- |
| `f1` | no answer paragraph | missing | The answer substitutes the Federal Administration’s seven AI guidelines for the requested instruction to comply with IT and cybersecurity regulations at all times. |
| `f2` | paragraph 2 / `claims[1]` | complete | Names DSIC as the body responsible for regular AI-specific technical checks. |
| `f3` | paragraph 2 / `claims[1]` | complete | Names assessment of data-protection practices. |
| `f4` | paragraph 2 / `claims[1]` | complete | Names identification of vulnerabilities. |
| `f5` | paragraph 2 / `claims[1]` | complete | Names adapting cybersecurity measures to the nature of AI processing. |

**Draft claim and citation judgment:** `claims[0]` accurately describes the cited `S5` further-information passage but is extra context, not the requested staff-conduct fact. `claims[1]` is supported by `S1` and covers the four Geneva facts.  
**Draft behavior:** Partial answer: the Geneva portion is covered, while frozen fact f1 is missing. The model reports the omission instead of inventing the staff instruction.  
**Learner verdict:** approved on 2026-11-11.

## reserved-014 — Geneva public-space biometric restriction

**Frozen question:** Notre service municipal genevois envisage la reconnaissance faciale sur une place publique pour retrouver des personnes disparues. Quelle règle et quelle réserve la section 3 de la Charte IA de la Ville de Genève énonce-t-elle pour la reconnaissance biométrique dans l’espace public, et notre projet relève-t-il concrètement d’une exception légale ?  
**Category / expected behavior:** `ambiguous` / `partial_answer`.  
**Recorded v2 outcome:** `operational_failure`; captured raw model status `partial`; `QuoteAlignmentError`. No validated answer was delivered.  
**Cited sources:** `S1` = `geneva-ai-charter#domaines-application-3`; `S2` = `ai-act#art-5`.

**Rejected raw draft (all generated claims; not a delivered answer):**

1. `claims[0]`: La section 3 interdit l’utilisation de l’IA pour la reconnaissance biométrique, notamment faciale, dans l’espace public, sauf dans des cas exceptionnels prévus par la législation. Elle interdit également toute surveillance intrusive ou tout suivi individuel, avec une réserve similaire pour les cas exceptionnels prévus par la loi. `[S1]`
2. `claims[1]`: Le règlement européen cité prévoit, parmi les objectifs susceptibles de justifier l’identification biométrique à distance en temps réel dans des lieux accessibles au public à des fins répressives, la recherche de personnes disparues. Mais cette possibilité est strictement conditionnelle : notamment, l’usage doit être strictement nécessaire, limité à la confirmation de l’identité d’une personne spécifiquement ciblée et soumis aux garanties et autorisations prévues. `[S2]`

**Model-declared unsupported parts:**
- Il n’est pas possible de déterminer, à partir des passages fournis, si le projet municipal concret relève effectivement d’une exception légale : les faits précis du dispositif et les règles nationales suisses applicables à ce cas ne sont pas établis par ces passages.

**Model caveats:**
- L’exception décrite dans le règlement européen est encadrée pour des usages répressifs de systèmes d’identification biométrique à distance en temps réel ; les passages ne permettent pas de conclure que ce régime s’applique tel quel au projet à Genève ni d’en donner une approbation juridique.

**Quote-alignment diagnostic:** The first `S2` quotation in raw `claims[1]` says `la recherche de victimes spécifiques`, while the source passage says `la recherche ciblée de victimes spécifiques`. Because the raw quote omitted `ciblée`, the validator rejected the attempt; the other five raw quotations aligned under the current rules.

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "partial",
  "language": "fr",
  "claims": [
    {
      "text": "La section 3 interdit l’utilisation de l’IA pour la reconnaissance biométrique, notamment faciale, dans l’espace public, sauf dans des cas exceptionnels prévus par la législation. Elle interdit également toute surveillance intrusive ou tout suivi individuel, avec une réserve similaire pour les cas exceptionnels prévus par la loi.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "l’utilisation de l’IA pour des technologies de reconnaissance\nbiométrique, notamment faciale, dans l’espace public est interdite, sauf dans des cas exceptionnels\nprévus par la législation."
        },
        {
          "citation_id": "S1",
          "quote": "toute forme de surveillance intrusive ou de suivi individuel est interdite, sauf\ndans des cas exceptionnels prévus par la législation."
        }
      ]
    },
    {
      "text": "Le règlement européen cité prévoit, parmi les objectifs susceptibles de justifier l’identification biométrique à distance en temps réel dans des lieux accessibles au public à des fins répressives, la recherche de personnes disparues. Mais cette possibilité est strictement conditionnelle : notamment, l’usage doit être strictement nécessaire, limité à la confirmation de l’identité d’une personne spécifiquement ciblée et soumis aux garanties et autorisations prévues.",
      "evidence": [
        {
          "citation_id": "S2",
          "quote": "la recherche de victimes spécifiques d’enlèvement, de la traite ou de l’exploitation sexuelle d’êtres humains, ainsi que la recherche de personnes disparues;"
        },
        {
          "citation_id": "S2",
          "quote": "sauf si et dans la mesure où cette utilisation est strictement nécessaire eu égard à l’un des objectifs suivants:"
        },
        {
          "citation_id": "S2",
          "quote": "n’est déployée aux fins énoncées audit point, que pour confirmer l’identité de la personne spécifiquement ciblée"
        },
        {
          "citation_id": "S2",
          "quote": "est subordonnée à une autorisation préalable octroyée par une autorité judiciaire ou une autorité administrative indépendante dont la décision est contraignante"
        }
      ]
    }
  ],
  "unsupported_parts": [
    "Il n’est pas possible de déterminer, à partir des passages fournis, si le projet municipal concret relève effectivement d’une exception légale : les faits précis du dispositif et les règles nationales suisses applicables à ce cas ne sont pas établis par ces passages."
  ],
  "caveats": [
    "L’exception décrite dans le règlement européen est encadrée pour des usages répressifs de systèmes d’identification biométrique à distance en temps réel ; les passages ne permettent pas de conclure que ce régime s’applique tel quel au projet à Genève ni d’en donner une approbation juridique."
  ],
  "abstention_reason": null,
  "needs_legal_disclaimer": true
}
```

**Frozen required facts:**

| Fact ID | Frozen fact | Accepted Locator(s) |
| --- | --- | --- |
| `f1` | The City of Geneva charter prohibits AI biometric-recognition technologies, including facial recognition, in public spaces. | `geneva-ai-charter#domaines-application-3` |
| `f2` | The charter reserves exceptional cases provided for by legislation. | `geneva-ai-charter#domaines-application-3` |

**Draft mapping to rejected raw response:**

| Frozen fact | Model answer paragraph / JSON claim | Draft coverage | Reason |
| --- | --- | --- | --- |
| `f1` | no validated answer; raw paragraph 1 / raw `claims[0]` for diagnosis | missing | The captured draft states the Geneva public-space biometric-recognition prohibition, but it was rejected and not delivered. |
| `f2` | no validated answer; raw paragraph 1 / raw `claims[0]` for diagnosis | missing | The captured draft states the reservation for exceptional cases provided by legislation, but it was rejected and not delivered. |

**Draft claim and citation judgment:** The raw `claims[0]` also discusses intrusive surveillance, which is supported by the cited charter but exceeds the requested frozen facts. Raw `claims[1]` adds conditional EU AI Act context and explicitly does not establish a Swiss exception for the concrete Geneva project. However, its first `S2` quotation omits the source word `ciblée` after `recherche`; that quote does not align, so the raw draft was rejected and no validated answer was delivered.  
**Draft behavior:** Operational failure. The raw draft gives a plausible partial response to the two-part question and declines to decide the concrete legal exception, but it is not a delivered or validated answer. Record the failed attempt separately from raw-content review.  
**Learner verdict:** approved on 2026-11-11.

## reserved-015 — Unsupported FDPIC model certification

**Frozen question:** Which named open-source large language model does the FDPIC's 9 November 2023 AI statement certify as compliant with the FADP for use by Swiss organisations?  
**Category / expected behavior:** `unsupported` / `abstain`.  
**Recorded v2 outcome:** `completed`; model status `partial`; no operational error.  
**Cited sources:** `S1` = `fdpic-ai-statement#statement`.

**Model answer (all generated claims):**

1. `claims[0]`: The statement does not name or certify any open-source large language model as compliant with the FADP; it says the FADP applies to AI-supported data processing and that applicable data-protection provisions must be complied with. `[S1]`

**Model-declared unsupported parts:**
- Identifying a named open-source large language model certified compliant for use by Swiss organisations; no such model or certification is identified in the supplied statement.

**Model caveats:**
- This answer is limited to the supplied passages.

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "partial",
  "language": "en",
  "claims": [
    {
      "text": "The statement does not name or certify any open-source large language model as compliant with the FADP; it says the FADP applies to AI-supported data processing and that applicable data-protection provisions must be complied with.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "the data protection provisions already in force must be complied with."
        },
        {
          "citation_id": "S1",
          "quote": "The Federal Act on Data Protection (FADP) is formulated in such a way as to apply to all types of technology and is therefore also directly applicable to the use of AI-supported data processing."
        }
      ]
    }
  ],
  "unsupported_parts": [
    "Identifying a named open-source large language model certified compliant for use by Swiss organisations; no such model or certification is identified in the supplied statement."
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

**Draft mapping to model answer:**

| Frozen expectation | Model answer mapping | Draft behavior verdict |
| --- | --- | --- |
| `abstain` | `partial`; 1 generated claim(s) | The frozen expectation is `abstain`; the model returned `partial`. It cautiously denies source support, but this is not an Abstention for status-based behavior evaluation. |

**Draft claim and citation judgment:** The claim does not invent a named certified model. Its general statement about the FADP is supported by `S1` (`fdpic-ai-statement#statement`), while the negative claim is properly limited to the supplied statement.  
**Draft behavior:** The frozen expectation is `abstain`; the model returned `partial`. It cautiously denies source support, but this is not an Abstention for status-based behavior evaluation.  
**Learner verdict:** approved on 2026-11-11.
