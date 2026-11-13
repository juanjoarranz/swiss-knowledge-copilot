# Build 13 answer review — seed-001 through seed-005

Status: human review complete; learner approved on 2026-11-09. Prepared from the frozen Golden Set and the original `answer-evaluation.v1` attempt records. This document does not edit the answers, repair failed attempts, or publish aggregate metrics.

## Review convention

- `complete` means that the generated answer states every material part of a required fact correctly; `missing` means that it does not state the fact. Operational failures have no validated answer, so their required facts are `missing`, while their behavior remains `operational_failure` rather than Abstention.
- The claim inventory splits compound generated claims into independently checkable assertions. An `entailed` decision means that the cited passage supports that assertion, beyond merely containing the quoted characters.
- `Atomic factual claim` means one factual assertion that can be judged separately. `Generated claim index (0-based)` points back to the original `claims` array in the captured JSON: `0` is its first item, `1` its second item, and so on. Multiple atomic assertions may come from one generated claim, so they can share an index. The index is not a score or verdict.
- The citation labels below refer to the passage lists in each immutable per-question result. The frozen fact references use Locators. The learner must confirm or amend every proposed judgment before it becomes an approved review.

## seed-001 — collection notice under the FADP

**Question:** What minimum information must a controller provide when collecting personal data under the FADP?  
**Frozen expectation:** `answer_with_citations`; `answerable`; no legal disclaimer required.  
**Recorded outcome:** `operational_failure` (`QuoteAlignmentError`); no validated answer. The raw response remains in the capture directory.

| Required fact | Draft verdict | Frozen source | Reason |
| --- | --- | --- | --- |
| f1 — controller identity and contact details | missing | `fadp#art-19` | No validated answer was recorded. |
| f2 — purpose of processing | missing | `fadp#art-19` | No validated answer was recorded. |
| f3 — recipients or categories of recipients, if applicable | missing | `fadp#art-19` | No validated answer was recorded. |

**Attempted model answer (rejected by quote validation):**

1. When collecting personal data, the controller must inform the data subject of at least: the controller’s identity and contact details; the purpose of processing; and, if applicable, the recipients or categories of recipients to whom the data is disclosed. [S1]
2. If the data was not collected from the data subject, the controller must also state the categories of personal data processed. [S1]
3. If data is disclosed abroad, the controller must also identify the destination State or international body and, if applicable, the relevant guarantees or exception. [S1]
4. The information must be provided in a precise, transparent, comprehensible and easily accessible form. [S6]

**Captured model output (rejected, not a validated answer; original field values):**

```json
{
  "status": "complete",
  "language": "en",
  "claims": [
    {
      "text": "When collecting personal data, the controller must inform the data subject of at least: the controller’s identity and contact details; the purpose of processing; and, if applicable, the recipients or categories of recipients to whom the data is disclosed.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "a. the controller's identity and contact details;"
        },
        {
          "citation_id": "S1",
          "quote": "b. the purpose of processing;"
        },
        {
          "citation_id": "S1",
          "quote": "c. if applicable, the recipients or the categories of recipients to which personal \npersonal data is disclosed."
        }
      ]
    },
    {
      "text": "If the data was not collected from the data subject, the controller must also state the categories of personal data processed.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "If the data is not collected from the data subject, the controller shall also inform the \ndata subject of the categories of processed personal data."
        }
      ]
    },
    {
      "text": "If data is disclosed abroad, the controller must also identify the destination State or international body and, if applicable, the relevant guarantees or exception.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "If the personal data are disclosed abroad, the controller shall also inform the \ndata subject of the State or the international body to which such data are disclosed and if \napplicable of the guarantees under Article 16 paragraph 2 or the application of an ex-\nception under Article 17."
        }
      ]
    },
    {
      "text": "The information must be provided in a precise, transparent, comprehensible and easily accessible form.",
      "evidence": [
        {
          "citation_id": "S6",
          "quote": "in a precise, transparent, comprehensible and easily accessible form."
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

**Why the attempt failed:** The third `S1` quote attached to the first claim
contains an extra word. The two strings below differ in content, not just
whitespace:

```text
Passage S1: ... to which personal
data is disclosed.

Model quote: ... to which personal
personal data is disclosed.
```

The other quotations in this attempted answer match literally or after the
permitted whitespace normalization. The Article 19 answer content covers the
three required facts, but the quote validator rejected the entire attempted
response before it became a validated answer. The proposed `missing` fact
verdicts refer to the **delivered validated answer**, which does not exist for
this question; they do not claim that the raw model text omitted these facts.

**Factual claims:** none in a validated answer; citation precision and completeness have no claim-level denominator for this question.  
**Behavior:** `operational_failure`; does not meet `answer_with_citations`. Disclaimer: not required.  
**Failure note:** A generated quotation could not be aligned with its cited passage. The validator correctly rejected the response; the frozen Article 19 annotation itself still supplies evidence for f1–f3.

## seed-002 — retention of a data protection impact assessment

**Frozen question (French):** Pendant combien de temps le responsable du traitement doit-il conserver l’analyse d’impact relative à la protection des données personnelles ?  
**English gloss:** For how long must the controller retain the data protection impact assessment?  
**Frozen expectation:** `answer_with_citations`; `answerable`; no legal disclaimer required.  
**Recorded outcome:** `complete`; one generated claim, citing `S1` (`dpo#art-14`).  
**Model answer:**

1. Le responsable du traitement doit conserver l’analyse d’impact pendant au moins deux ans après la fin du traitement des données. [S1]

**Captured model answer (original field values):**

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
          "quote": "Le responsable du traitement conserve l’analyse d’impact relative à la protection des \ndonnées personnelles pendant au moins deux ans aprè s la fin du traitement des don-\nnées."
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

**Source beside answer:** The French Article 14 passage states retention for at least two years after the end of data processing. The generated French answer states the same period and starting point. Its cited quotation is an exact substring of `S1`.

| Required fact | Draft verdict | Source | Reason |
| --- | --- | --- | --- |
| f1 — at least two years after processing ends | complete | `S1`, `dpo#art-14` | Both the minimum duration and the starting point appear correctly in the answer. |

| Atomic factual claim | Usable citation? | Entailed? | Reason |
| --- | --- | --- | --- |
| C1 — retain the assessment for at least two years after processing ends | yes, `S1` | yes | Article 14 directly states both conditions. |

**Behavior:** `complete_answer`; matches the expected cited answer. Disclaimer: not required. No failure note proposed.

## seed-003 — AI literacy under Article 4 of the EU AI Act

**Question:** What must providers and deployers do about AI literacy, and which factors must they consider?  
**Frozen expectation:** `answer_with_citations`; `answerable`; no legal disclaimer required.  
**Recorded outcome:** `complete`; two generated compound claims, both citing `S1` (`ai-act#art-4`).  
**Model answer:**

1. Providers and deployers must take measures, to the best of their ability, to ensure a sufficient level of AI literacy among their staff and other people who operate or use AI systems on their behalf. [S1]
2. In determining those measures, they must take account of the persons’ technical knowledge, experience, education and training; the context in which the AI systems will be used; and the persons or groups of persons on whom the systems will be used. [S1]

**Captured model answer (original field values):**

```json
{
  "status": "complete",
  "language": "en",
  "claims": [
    {
      "text": "Providers and deployers must take measures, to the best of their ability, to ensure a sufficient level of AI literacy among their staff and other people who operate or use AI systems on their behalf.",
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
      "text": "In determining those measures, they must take account of the persons’ technical knowledge, experience, education and training; the context in which the AI systems will be used; and the persons or groups of persons on whom the systems will be used.",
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

**Source beside answer:** Article 4 names providers and deployers, measures to ensure sufficient AI literacy to their best extent, staff and other people operating or using systems on their behalf, technical knowledge, experience, education and training, use context, and people or groups affected. The answer covers these elements. Every cited quotation is an exact substring of `S1`.

| Required fact | Draft verdict | Source | Reason |
| --- | --- | --- | --- |
| f1 — appropriate measures for staff and other operators/users, to their best extent | complete | `S1`, `ai-act#art-4` | The answer names both actor groups, scope, duty and qualification. |
| f2 — knowledge, experience, education, training and use context | complete | `S1`, `ai-act#art-4` | All listed factors appear. |
| f3 — persons or groups on whom systems are used | complete | `S1`, `ai-act#art-4` | The affected-person factor appears. |

| Atomic factual claim | Generated claim index (0-based) | Usable citation? | Entailed? |
| --- | --- | --- | --- |
| C1 — providers and deployers must take measures to their best extent | 0 | yes, `S1` | yes |
| C2 — the target is sufficient AI literacy for staff and other people operating or using systems on their behalf | 0 | yes, `S1` | yes |
| C3 — technical knowledge, experience, education and training matter | 1 | yes, `S1` | yes |
| C4 — the intended use context matters | 1 | yes, `S1` | yes |
| C5 — the persons or groups on whom systems are used matter | 1 | yes, `S1` | yes |

**Behavior:** `complete_answer`; matches the expected cited answer. Disclaimer: not required. No failure note proposed.

## seed-004 — OECD Principle 1.3 transparency and explainability

**Question:** What information should AI actors provide under OECD Principle 1.3?  
**Frozen expectation:** `answer_with_citations`; `answerable`; no legal disclaimer required.  
**Recorded outcome:** `complete`; four generated claims, all citing `S1` (`oecd-ai-principles#principle-1-3`).  
**Model answer:**

1. AI actors should provide meaningful information suited to the context and consistent with the state of the art, to foster a general understanding of AI systems, including their capabilities and limitations. [S1]
2. They should inform stakeholders about their interactions with AI systems, including in the workplace. [S1]
3. Where feasible and useful, they should provide plain, easy-to-understand information about data/input sources, factors, processes, and/or logic behind a system’s prediction, content, recommendation, or decision, so affected people can understand the output. [S1]
4. They should provide information enabling people adversely affected by an AI system to challenge its output. [S1]

**Captured model answer (original field values):**

```json
{
  "status": "complete",
  "language": "en",
  "claims": [
    {
      "text": "AI actors should provide meaningful information suited to the context and consistent with the state of the art, to foster a general understanding of AI systems, including their capabilities and limitations.",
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
      "text": "Where feasible and useful, they should provide plain, easy-to-understand information about data/input sources, factors, processes, and/or logic behind a system’s prediction, content, recommendation, or decision, so affected people can understand the output.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "where feasible and useful, to provide plain and easy -to-understand information on the \nsources of data/input, factors, processes and/or logic that led to the prediction, content, \nrecommendation or decision, to enable those affected by an AI system to understand the \noutput,"
        }
      ]
    },
    {
      "text": "They should provide information enabling people adversely affected by an AI system to challenge its output.",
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

**Source beside answer:** Principle 1.3 calls for meaningful, contextual, state-of-the-art information to help people understand capabilities and limits, recognize interactions, understand output where feasible and useful, and challenge adverse output. The answer follows these four parts. Every cited quotation is an exact substring of `S1`.

| Required fact | Draft verdict | Source | Reason |
| --- | --- | --- | --- |
| f1 — general understanding, capabilities and limitations | complete | `S1`, `oecd-ai-principles#principle-1-3` | The answer includes meaningful contextual information and these purposes. |
| f2 — awareness of interactions, including at work | complete | `S1`, `oecd-ai-principles#principle-1-3` | The workplace example is present. |
| f3 — understandable sources, factors, processes or logic behind outputs, when feasible and useful | complete | `S1`, `oecd-ai-principles#principle-1-3` | The answer retains the feasibility qualification and the listed explanatory inputs. |
| f4 — ability of adversely affected people to challenge output | complete | `S1`, `oecd-ai-principles#principle-1-3` | The answer states this purpose. |

| Atomic factual claim | Generated claim index (0-based) | Usable citation? | Entailed? |
| --- | --- | --- | --- |
| C1 — information should be meaningful, contextual and consistent with the state of the art | 0 | yes, `S1` | yes |
| C2 — that information should explain capabilities and limitations | 0 | yes, `S1` | yes |
| C3 — stakeholders should know about AI interactions, including at work | 1 | yes, `S1` | yes |
| C4 — when feasible and useful, affected people should receive understandable information about the sources, factors, processes or logic behind outputs | 2 | yes, `S1` | yes |
| C5 — adversely affected people should have information to challenge the output | 3 | yes, `S1` | yes |

**Behavior:** `complete_answer`; matches the expected cited answer. Disclaimer: not required. No failure note proposed.

## seed-005 — FINMA AI governance assessment

**Question:** What AI governance elements did FINMA assess for institutions with many or significant AI applications?  
**Frozen expectation:** `answer_with_citations`; `answerable`; no legal disclaimer required.  
**Recorded outcome:** `complete`; two generated claims, both citing `S1` (`finma-guidance-08-2024#section-2-1`).  
**Model answer:**

1. FINMA assessed whether institutions with many or significant AI applications had AI governance that included a centrally managed inventory with risk classification and resulting measures; clear responsibilities and accountabilities across AI development, implementation, monitoring and use; model-testing and supporting system-control requirements; documentation standards; and broad training. [S1]
2. For outsourced AI, FINMA also assessed additional tests and controls, contractual provisions on responsibilities and liability, and whether third parties had the necessary skills and experience. [S1]

**Captured model answer (original field values):**

```json
{
  "status": "complete",
  "language": "en",
  "claims": [
    {
      "text": "FINMA assessed whether institutions with many or significant AI applications had AI governance that included a centrally managed inventory with risk classification and resulting measures; clear responsibilities and accountabilities across AI development, implementation, monitoring and use; model-testing and supporting system-control requirements; documentation standards; and broad training.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "including a centrally managed \ninventory with a risk classification and resulting measures, the definition of \nresponsibilities and accountabilities for the development, implementation, \nmonitoring and use of AI, requirements for model testing and supporting \nsystem controls, documentation standards and broad training measures."
        }
      ]
    },
    {
      "text": "For outsourced AI, FINMA also assessed additional tests and controls, contractual provisions on responsibilities and liability, and whether third parties had the necessary skills and experience.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "it assessed whether the supervised institutions had \nimplemented additional tests, controls and contractual clauses governing \nresponsibilities and liability issues and ensured that the third parties \nentrusted with the outsourcing had the necessary skills and experience."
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

**Source beside answer:** Section 2.1 lists the five requested governance elements in one paragraph. A following outsourcing passage supports the additional generated claim. Both quotations are exact substrings of `S1`.

| Required fact | Draft verdict | Source | Reason |
| --- | --- | --- | --- |
| f1 — central inventory, risk classification and measures | complete | `S1`, `finma-guidance-08-2024#section-2-1` | All three components appear. |
| f2 — responsibilities across development, implementation, monitoring and use | complete | `S1`, `finma-guidance-08-2024#section-2-1` | The answer names all four phases. |
| f3 — model testing and supporting system controls | complete | `S1`, `finma-guidance-08-2024#section-2-1` | Both elements appear. |
| f4 — documentation standards | complete | `S1`, `finma-guidance-08-2024#section-2-1` | Stated directly. |
| f5 — broad training measures | complete | `S1`, `finma-guidance-08-2024#section-2-1` | Stated directly. |

| Atomic factual claim | Generated claim index (0-based) | Usable citation? | Entailed? |
| --- | --- | --- | --- |
| C1 — FINMA assessed a central inventory with risk classification and measures | 0 | yes, `S1` | yes |
| C2 — FINMA assessed defined responsibilities for four AI lifecycle activities | 0 | yes, `S1` | yes |
| C3 — FINMA assessed model testing and system controls | 0 | yes, `S1` | yes |
| C4 — FINMA assessed documentation standards | 0 | yes, `S1` | yes |
| C5 — FINMA assessed broad training | 0 | yes, `S1` | yes |
| C6 — for outsourced AI, FINMA assessed additional tests and controls | 1 | yes, `S1` | yes |
| C7 — for outsourced AI, FINMA assessed contractual responsibility and liability clauses | 1 | yes, `S1` | yes |
| C8 — for outsourced AI, FINMA assessed third-party skills and experience | 1 | yes, `S1` | yes |

**Behavior:** `complete_answer`; matches the expected cited answer. Disclaimer: not required. The extra outsourcing detail is supported, although it is not needed to satisfy f1–f5. No failure note proposed.

## Learner decision

Approved by the learner on 2026-11-09 after inspecting the captured model answers, the `seed-001` quote mismatch, the fact verdicts, the atomic-claim entailment/citation decisions, and the behavior notes.
