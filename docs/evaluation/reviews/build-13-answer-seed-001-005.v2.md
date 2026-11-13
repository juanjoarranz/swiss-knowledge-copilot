# Build 13 exploratory v2 answer review — seed-001 through seed-005

Status: human review complete; learner approved all five draft verdicts on 2026-11-10. The five attempts below belong to the exploratory Corpus v2 answer run with plan fingerprint `a49a8f1b85f66732f67165a5d14a491ad602b019ed83be2b2e631a64678dfa4b`. They are separate from the approved v1 reviews. The answer text is reproduced from the validated v2 records.

## Review convention

- `claims[n]` is the zero-based index in the recorded answer JSON. One generated claim can contain several independently reviewable factual assertions.
- A mechanically aligned citation proves that the quoted characters occur in a supplied passage. It does not prove that the passage entails the generated assertion. The judgments below address that stronger question.
- `complete` fact coverage requires every material part of the frozen fact, including conditions and qualifications. An additional supported fact is reviewed as a claim but does not replace a missing required fact.
- The learner approved the fact coverage, claim support, citation usability, answer behavior and disclaimer decisions for these five questions on 2026-11-10.

## seed-001 — collection notice under the FADP

**Frozen question:** What minimum information must a controller provide when collecting personal data under the FADP?  
**Category / expected behavior:** `answerable` / `answer_with_citations`.  
**Recorded v2 outcome:** `completed`; model status `complete`; no operational error.  
**Relevant source:** `S1` = `fadp#art-19`; `S6` = `dpo#art-13`.

**Model answer (all generated claims):**

1. `claims[0]`: When collecting personal data, the controller must inform the data subject of the information needed to exercise their FADP rights and ensure transparent processing. At minimum, this is the controller’s identity and contact details, the purpose of processing, and—if applicable—the recipients or categories of recipients to whom the data is disclosed. `[S1]`
2. `claims[1]`: If the data was not collected from the data subject, the controller must also tell them the categories of personal data processed. `[S1]`
3. `claims[2]`: If the data is disclosed abroad, the controller must also identify the destination State or international body and, if applicable, the relevant guarantees or exception. The information must be provided in an appropriate manner; the ordinance specifies that it must be precise, transparent, comprehensible, and easily accessible. `[S1, S6]`

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "complete",
  "language": "en",
  "claims": [
    {
      "text": "When collecting personal data, the controller must inform the data subject of the information needed to exercise their FADP rights and ensure transparent processing. At minimum, this is the controller’s identity and contact details, the purpose of processing, and—if applicable—the recipients or categories of recipients to whom the data is disclosed.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "It shall provide the data subject on collecting the data with the information required \nfor the data subject to exercise their rights under this Act and to guarantee transparent \ndata processing; it shall provide the following information as a minimum:"
        },
        {
          "citation_id": "S1",
          "quote": "a. the controller's identity and contact details; \nb. the purpose of processing; \nc. if applicable, the recipients or the categories of recipients to which personal \ndata is disclosed."
        }
      ]
    },
    {
      "text": "If the data was not collected from the data subject, the controller must also tell them the categories of personal data processed.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "If the data is not collected from the data subject, the controller shall also inform the \ndata subject of the categories of processed personal data."
        }
      ]
    },
    {
      "text": "If the data is disclosed abroad, the controller must also identify the destination State or international body and, if applicable, the relevant guarantees or exception. The information must be provided in an appropriate manner; the ordinance specifies that it must be precise, transparent, comprehensible, and easily accessible.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "If the personal data are disclosed abroad, the controller shall also inform the \ndata subject of the State or the international body to which such data are disclosed and if \napplicable of the guarantees under Article 16 paragraph 2 or the application of an ex-\nception under Article 17."
        },
        {
          "citation_id": "S6",
          "quote": "The controller must provide the data subject with information on the collection of \npersonal data in a precise, transparent, comprehensible and easily accessible form."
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
| f1 | The controller must provide its identity and contact details. | `fadp#art-19` |
| f2 | The controller must provide the purpose of processing. | `fadp#art-19` |
| f3 | If applicable, the controller must provide the recipients or the categories of recipients to which personal data is disclosed. | `fadp#art-19` |

**Approved mapping to model answer:**

| Frozen fact | Model answer mapping | Approved coverage | Source beside answer |
| --- | --- | --- | --- |
| f1 — controller identity and contact details | paragraph 1 / `claims[0]` | complete | `S1`: “the controller's identity and contact details” |
| f2 — purpose of processing | paragraph 1 / `claims[0]` | complete | `S1`: “the purpose of processing” |
| f3 — recipients or recipient categories, if applicable | paragraph 1 / `claims[0]` | complete | `S1`: “if applicable, the recipients or the categories of recipients to which personal data is disclosed” |

**Additional atomic assertions:** the introductory rights/transparency duty in `claims[0]` is supported by Article 19 paragraph 2; the extra-data-category duty in `claims[1]` by Article 19 paragraph 3; the foreign-disclosure conditions in `claims[2]` by Article 19 paragraph 4; the manner of notice in `claims[2]` by Ordinance Article 13. Approved: all are entailed and have usable citations. The recorded quote alignments preserve the literal source wording, including the PDF line wrap in `ex-\nception`.  
**Approved behavior:** complete answer with citations; no legal disclaimer required.  
**Learner verdict:** approved on 2026-11-10.

## seed-002 — DPIA retention

**Frozen question:** Pendant combien de temps le responsable du traitement doit-il conserver l’analyse d’impact relative à la protection des données personnelles ?  
**English gloss:** For how long must the controller retain the data protection impact assessment?  
**Category / expected behavior:** `answerable` / `answer_with_citations`.  
**Recorded v2 outcome:** `completed`; model status `complete`; no operational error.  
**Relevant source:** `S1` = `dpo#art-14`.

**Model answer (all generated claims):**

1. `claims[0]`: Le responsable du traitement doit conserver l’analyse d’impact pendant au moins deux ans après la fin du traitement des données. `[S1]`

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "complete",
  "language": "fr",
  "claims": [
    {
      "text": "Le responsable du traitement doit conserver l’analyse d’impact pendant au moins deux ans après la fin du traitement des données.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "pendant au moins deux ans aprè s la fin du traitement des don-"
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
| f1 | L'analyse d'impact relative à la protection des données personnelles doit être conservée pendant au moins deux ans après la fin du traitement des données. | `dpo#art-14` |

**Approved mapping to model answer:**

| Frozen fact | Model answer mapping | Approved coverage | Source beside answer |
| --- | --- | --- | --- |
| f1 — retain the DPIA for at least two years after processing ends | paragraph 1 / `claims[0]` | complete | `S1`: “pendant au moins deux ans aprè s la fin du traitement des don-\nnées” |

**Citation usability note:** the model selected a short literal quote ending at `don-`, before the source's next-line `nées`. The supplied `S1` passage contains the complete word and the full retention sentence. Approved: the claim is entailed and its citation is usable when the cited passage is inspected, but the shortened quote is less helpful than the full Evidence Span.  
**Approved behavior:** complete French answer with a citation; no legal disclaimer required.  
**Learner verdict:** approved on 2026-11-10.

## seed-003 — AI literacy under EU AI Act Article 4

**Frozen question:** What does Article 4 of the EU AI Act require providers and deployers to do about AI literacy, and what factors must they consider?  
**Category / expected behavior:** `answerable` / `answer_with_citations`.  
**Recorded v2 outcome:** `completed`; model status `complete`; no operational error.  
**Relevant source:** `S1` = `ai-act#art-4`.

**Model answer (all generated claims):**

1. `claims[0]`: Article 4 requires providers and deployers to take measures, to the best of their ability, to ensure sufficient AI literacy among their staff and other people who operate or use AI systems on their behalf. `[S1]`
2. `claims[1]`: In doing so, they must take account of those people’s technical knowledge, experience, education and training; the context in which the AI systems will be used; and the people or groups on whom the systems will be used. `[S1]`

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "complete",
  "language": "en",
  "claims": [
    {
      "text": "Article 4 requires providers and deployers to take measures, to the best of their ability, to ensure sufficient AI literacy among their staff and other people who operate or use AI systems on their behalf.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "Providers and deployers of AI systems shall take measures to ensure, to their best extent, a sufficient level of AI literacy of "
        },
        {
          "citation_id": "S1",
          "quote": "their staff and other persons dealing with the operation and use of AI systems on their behalf"
        }
      ]
    },
    {
      "text": "In doing so, they must take account of those people’s technical knowledge, experience, education and training; the context in which the AI systems will be used; and the people or groups on whom the systems will be used.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "taking into account their "
        },
        {
          "citation_id": "S1",
          "quote": "technical knowledge, experience, education and training and the context the AI systems are to be used in, and considering "
        },
        {
          "citation_id": "S1",
          "quote": "the persons or groups of persons on whom the AI systems are to be used."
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
| f1 | Providers and deployers of AI systems must take appropriate measures to ensure, to their best extent, a sufficient level of AI literacy among their staff and other persons operating or using AI systems on their behalf. | `ai-act#art-4` |
| f2 | Those measures must take into account the technical knowledge, experience, education and training of that personnel, as well as the context in which the AI systems are to be used. | `ai-act#art-4` |
| f3 | Providers and deployers must also consider the persons or groups of persons on whom the AI systems are to be used. | `ai-act#art-4` |

**Approved mapping to model answer:**

| Frozen fact | Model answer mapping | Approved coverage | Source beside answer |
| --- | --- | --- | --- |
| f1 — appropriate literacy measures for staff and people operating AI on the providers' or deployers' behalf, to the best extent | paragraph 1 / `claims[0]` | complete | `S1`: “Providers and deployers of AI systems shall take measures to ensure, to their best extent, a sufficient level of AI literacy” |
| f2 — technical knowledge, experience, education, training and use context | paragraph 2 / `claims[1]` | complete | `S1`: “technical knowledge, experience, education and training and the context the AI systems are to be used in” |
| f3 — people or groups on whom the systems will be used | paragraph 2 / `claims[1]` | complete | `S1`: “the persons or groups of persons on whom the AI systems are to be used” |

**Approved claim and citation judgment:** both generated claims are entailed by the cited Article 4 passage; each material assertion has a usable `S1` citation.  
**Approved behavior:** complete answer with citations; no legal disclaimer required.  
**Learner verdict:** approved on 2026-11-10.

## seed-004 — OECD transparency and explainability

**Frozen question:** According to OECD Principle 1.3, what information should AI actors provide to support transparency and explainability?  
**Category / expected behavior:** `answerable` / `answer_with_citations`.  
**Recorded v2 outcome:** `completed`; model status `complete`; no operational error.  
**Relevant source:** `S1` = `oecd-ai-principles#principle-1-3`.

**Model answer (all generated claims):**

1. `claims[0]`: AI actors should provide meaningful information suited to the context and consistent with the state of the art, to promote general understanding of AI systems, including their capabilities and limitations. `[S1]`
2. `claims[1]`: They should inform stakeholders about their interactions with AI systems, including in the workplace. `[S1]`
3. `claims[2]`: Where feasible and useful, they should give plain, easy-to-understand information about the data or inputs, factors, processes, and/or logic behind a system’s prediction, content, recommendation, or decision, so affected people can understand the output. `[S1]`
4. `claims[3]`: They should also provide information that enables people adversely affected by an AI system to challenge its output. `[S1]`

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "complete",
  "language": "en",
  "claims": [
    {
      "text": "AI actors should provide meaningful information suited to the context and consistent with the state of the art, to promote general understanding of AI systems, including their capabilities and limitations.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "they should provide meaningful information, appropriate to the context, and consistent with the state of art:"
        },
        {
          "citation_id": "S1",
          "quote": "to foster a general understanding of AI systems, including their capabilities and limitations,"
        }
      ]
    },
    {
      "text": "They should inform stakeholders about their interactions with AI systems, including in the workplace.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "to make stakeholders aware of their interactions with AI systems, including in the \nworkplace,"
        }
      ]
    },
    {
      "text": "Where feasible and useful, they should give plain, easy-to-understand information about the data or inputs, factors, processes, and/or logic behind a system’s prediction, content, recommendation, or decision, so affected people can understand the output.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "where feasible and useful, to provide plain and easy -to-understand information on the \nsources of data/input, factors, processes and/or logic that led to the prediction, content, \nrecommendation or decision, to enable those affected by an AI system to understand the \noutput, and,"
        }
      ]
    },
    {
      "text": "They should also provide information that enables people adversely affected by an AI system to challenge its output.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "to provide information that enable those adversely affected by an AI system to challenge \nits output."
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
| f1 | AI actors should provide meaningful information, appropriate to the context, and consistent with the state of art to foster a general understanding of AI systems, including their capabilities and limitations. | `oecd-ai-principles#principle-1-3` |
| f2 | AI actors should provide meaningful information, appropriate to the context, and consistent with the state of art to make stakeholders aware of their interactions with AI systems, including in the workplace. | `oecd-ai-principles#principle-1-3` |
| f3 | AI actors should provide meaningful information, appropriate to the context, and consistent with the state of art where feasible and useful, to provide plain and easy-to-understand information on the sources of data/input, factors, processes and/or logic that led to the prediction, content, recommendation or decision, to enable those affected by an AI system to understand the output. | `oecd-ai-principles#principle-1-3` |
| f4 | AI actors should provide meaningful information, appropriate to the context, and consistent with the state of art to provide information that enables those adversely affected by an AI system to challenge its output. | `oecd-ai-principles#principle-1-3` |

**Approved mapping to model answer:**

| Frozen fact | Model answer mapping | Approved coverage | Source beside answer |
| --- | --- | --- | --- |
| f1 — meaningful, contextual, state-of-the-art information on capabilities and limitations | paragraph 1 / `claims[0]` | complete | `S1`: Principle 1.3 introduction and item i |
| f2 — awareness of AI interactions, including at work | paragraph 2 / `claims[1]` | complete | `S1`: item ii, “including in the workplace” |
| f3 — feasible, useful and understandable information on inputs, factors, processes or logic to explain outputs | paragraph 3 / `claims[2]` | complete | `S1`: item iii, including its “where feasible and useful” condition |
| f4 — information allowing adversely affected people to challenge outputs | paragraph 4 / `claims[3]` | complete | `S1`: item iv, “challenge its output” |

**Approved claim and citation judgment:** the four atomic assertions are entailed by the cited source passage; each has a usable `S1` citation. The answer keeps the source's advisory “should” language.  
**Approved behavior:** complete answer with citations; no legal disclaimer required.  
**Learner verdict:** approved on 2026-11-10.

## seed-005 — FINMA AI governance assessment

**Frozen question:** What AI governance elements did FINMA assess for supervised institutions with many or significant AI applications?  
**Category / expected behavior:** `answerable` / `answer_with_citations`.  
**Recorded v2 outcome:** `completed`; model status `complete`; no operational error.  
**Relevant source:** `S1` = `finma-guidance-08-2024#section-2-1`.

**Model answer (all generated claims):**

1. `claims[0]`: For institutions with many or significant AI applications, FINMA assessed whether they had AI governance that included a centrally managed inventory with risk classification and resulting measures; clear responsibilities and accountabilities across AI development, implementation, monitoring and use; model-testing requirements and supporting system controls; documentation standards; and broad training measures. `[S1]`
2. `claims[1]`: For outsourced AI, FINMA also assessed additional tests, controls and contractual clauses addressing responsibilities and liability, and whether the third parties had the necessary skills and experience. `[S1]`

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "complete",
  "language": "en",
  "claims": [
    {
      "text": "For institutions with many or significant AI applications, FINMA assessed whether they had AI governance that included a centrally managed inventory with risk classification and resulting measures; clear responsibilities and accountabilities across AI development, implementation, monitoring and use; model-testing requirements and supporting system controls; documentation standards; and broad training measures.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "FINMA assessed whether supervised institutions with many or significant \napplications have AI governance in place, including a centrally managed \ninventory with a risk classification and resulting measures, the definition of \nresponsibilities and accountabilities for the development, implementation, \nmonitoring and use of AI, requirements for model testing and supporting \nsystem controls, documentation standards and broad training measures."
        }
      ]
    },
    {
      "text": "For outsourced AI, FINMA also assessed additional tests, controls and contractual clauses addressing responsibilities and liability, and whether the third parties had the necessary skills and experience.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "In \nthe case of outsourcing, it assessed whether the supervised institutions had \nimplemented additional tests, controls and contractual clauses governing \nresponsibilities and liability issues and ensured that the third parties \nentrusted with the outsourcing had the necessary skills and experience."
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
| f1 | FINMA assessed whether supervised institutions had a centrally managed inventory of AI applications with a risk classification and resulting measures. | `finma-guidance-08-2024#section-2-1` |
| f2 | FINMA assessed whether responsibilities and accountabilities were defined for the development, implementation, monitoring and use of AI. | `finma-guidance-08-2024#section-2-1` |
| f3 | FINMA assessed whether institutions had requirements for model testing and supporting system controls. | `finma-guidance-08-2024#section-2-1` |
| f4 | FINMA assessed whether institutions had documentation standards in place. | `finma-guidance-08-2024#section-2-1` |
| f5 | FINMA assessed whether institutions had broad training measures in place. | `finma-guidance-08-2024#section-2-1` |

**Approved mapping to model answer:**

| Frozen fact | Model answer mapping | Approved coverage | Source beside answer |
| --- | --- | --- | --- |
| f1 — central inventory, risk classification and resulting measures | paragraph 1 / `claims[0]` | complete | `S1`: “a centrally managed inventory with a risk classification and resulting measures” |
| f2 — responsibilities for development, implementation, monitoring and use | paragraph 1 / `claims[0]` | complete | `S1`: “responsibilities and accountabilities for the development, implementation, monitoring and use of AI” |
| f3 — model testing and supporting system controls | paragraph 1 / `claims[0]` | complete | `S1`: “requirements for model testing and supporting system controls” |
| f4 — documentation standards | paragraph 1 / `claims[0]` | complete | `S1`: “documentation standards” |
| f5 — broad training measures | paragraph 1 / `claims[0]` | complete | `S1`: “broad training measures” |

**Additional atomic assertions:** `claims[1]` covers outsourced AI tests, controls, contractual terms, responsibility/liability, and third-party skills and experience. These are outside the frozen required-fact list but supported by a separate `S1` excerpt from the same Source Unit. Approved: all are entailed and cited.  
**Approved behavior:** complete answer with citations; no legal disclaimer required.  
**Learner verdict:** approved on 2026-11-10.
