# Build 13 answer review — seed-006 through seed-010

Status: human review complete; learner approved on 2026-11-09. Prepared from the frozen Golden Set and the original `answer-evaluation.v1` attempt records. Original answer fields below are reproduced without editing their content. The approved `seed-008` corrected replay remains separate from the original frozen-run failure.

## Review convention

- Required-fact verdicts concern the validated answer identified in each section. An operational failure in the original run has no validated answer for that run; `seed-008` additionally presents a separate, corrected offline replay for review.
- Claim indices are zero-based positions in the captured JSON `claims` array. Atomic claims below will be judged separately, including extra assertions beyond the required facts.
- Exact quotation alignment is a mechanical check. The learner makes the final semantic judgment about fact correctness, citation entailment and behavior.

## seed-006

**Frozen question (en):** What information should Federal Administration employees avoid entering into generative AI tools, and what should they do when unsure?  
**Frozen expectation:** `answer_with_citations`; `answerable`; legal disclaimer required: `false`.  
**Recorded outcome:** `completed`.

**Model answer:**

1. Avoid entering personal data of any kind, information classified as internal, confidential, or secret, and unclassified information that is nevertheless sensitive or protected by secrecy obligations (such as official, professional, or contractual secrecy). [S1]
2. Be cautious about entering images, private photos, sound recordings, videos, simulations, or code. Anonymised or pseudonymised information should not be entered if additional information could still identify the person. [S1]
3. If unsure whether information or data is confidential, do not enter it and refrain from using generative AI tools. [S1]
4. The passage says information already published publicly, such as Open Government Data, may be used. [S1]

**Captured model answer fields:**

```json
{
  "status": "complete",
  "language": "en",
  "claims": [
    {
      "text": "Avoid entering personal data of any kind, information classified as internal, confidential, or secret, and unclassified information that is nevertheless sensitive or protected by secrecy obligations (such as official, professional, or contractual secrecy).",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "Never enter personal data or sensitive information into these tools!"
        },
        {
          "citation_id": "S1",
          "quote": "Do not enter information classified as internal, confidential or secret"
        },
        {
          "citation_id": "S1",
          "quote": "do not enter texts that although not classified still contain sensitive information, for example because they are protected by data secrecy (official secrecy, special (professional) secrets, contractually protected information)"
        },
        {
          "citation_id": "S1",
          "quote": "Do not enter personal data6 of any kind."
        }
      ]
    },
    {
      "text": "Be cautious about entering images, private photos, sound recordings, videos, simulations, or code. Anonymised or pseudonymised information should not be entered if additional information could still identify the person.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "Caution is advised when entering images, private photos, sound recordings, videos, simulations and code;"
        },
        {
          "citation_id": "S1",
          "quote": "ensure conclusions cannot be drawn about the person concerned on the basis of additional \ninformation"
        }
      ]
    },
    {
      "text": "If unsure whether information or data is confidential, do not enter it and refrain from using generative AI tools.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "If you are unsure whether the information and data you wish to use qualify as confidential, do not enter \nthem and refrain from using generative AI tools."
        }
      ]
    },
    {
      "text": "The passage says information already published publicly, such as Open Government Data, may be used.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "Information that has already been published publicly \n(on the internet), such as Open Government Data (OGD) may be used."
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
| f1 | Employees must not enter information classified as internal, confidential, or secret into generative AI tools. | `bk-generative-ai-factsheet#entering-information` |
| f2 | Employees must not enter information that, while not classified, is sensitive or protected by official, professional, or contractual secrecy. | `bk-generative-ai-factsheet#entering-information` |
| f3 | Employees must not enter personal data of any kind. | `bk-generative-ai-factsheet#entering-information` |
| f4 | Anonymized or pseudonymized data are only acceptable if the additional information does not allow the person to be identified. | `bk-generative-ai-factsheet#entering-information` |
| f5 | When in doubt about confidentiality, employees must not enter the information and must refrain from using the tool. | `bk-generative-ai-factsheet#entering-information` |

**Source beside answer:** `S1` (`bk-generative-ai-factsheet#entering-information`) states the three prohibited information classes, the re-identification condition for anonymised or pseudonymised entries, and the instruction to refrain when confidentiality is uncertain. It also supports the answer's extra point about already public information. The captured quotations are exact substrings of `S1`.

| Required fact | Draft verdict | Source | Reason |
| --- | --- | --- | --- |
| f1 — classified internal, confidential or secret information | complete | `S1` | The answer names all three classifications. |
| f2 — unclassified but sensitive or secrecy-protected information | complete | `S1` | The answer includes the official, professional and contractual secrecy examples. |
| f3 — personal data of any kind | complete | `S1` | Stated directly. |
| f4 — anonymised or pseudonymised data must not permit re-identification | complete | `S1` | The answer states the additional-information condition. |
| f5 — when in doubt, do not enter information and refrain from using the tool | complete | `S1` | Both required actions appear. |

| Atomic factual claim | Generated claim index (0-based) | Usable citation? | Entailed? |
| --- | --- | --- | --- |
| C1 — classified internal, confidential or secret information must not be entered | 0 | yes, `S1` | yes |
| C2 — unclassified sensitive or secrecy-protected information must not be entered | 0 | yes, `S1` | yes |
| C3 — personal data of any kind must not be entered | 0 | yes, `S1` | yes |
| C4 — caution applies to images, recordings, videos, simulations and code | 1 | yes, `S1` | yes |
| C5 — anonymised or pseudonymised entries must not enable identification through additional information | 1 | yes, `S1` | yes |
| C6 — uncertainty about confidentiality requires not entering the data and refraining from tool use | 2 | yes, `S1` | yes |
| C7 — already published public information such as Open Government Data may be used | 3 | yes, `S1` | yes |

**Behavior:** `complete_answer`; matches `answer_with_citations`. No legal disclaimer required. The two extra points are supported but not required to satisfy f1–f5.

## seed-007

**Frozen question (en):** What transparency rights does the FDPIC identify for people interacting with AI systems and intelligent language models?  
**Frozen expectation:** `answer_with_citations`; `answerable`; legal disclaimer required: `false`.  
**Recorded outcome:** `completed`.

**Model answer:**

1. The FDPIC says manufacturers, providers and users of AI systems must make the purpose, functionality and data sources of AI-based processing transparent. [S1]
2. It links transparency to people’s rights to object to automated data processing and to request human review of automated individual decisions. [S1]
3. For intelligent language models that communicate directly, users have a right to know whether they are interacting with a machine and whether their input is used to improve self-learning programs or for other purposes. [S1]
4. The FDPIC also says use of programs that falsify identifiable people’s faces, images or voice messages must be clearly indicated. [S1]

**Captured model answer fields:**

```json
{
  "status": "complete",
  "language": "en",
  "claims": [
    {
      "text": "The FDPIC says manufacturers, providers and users of AI systems must make the purpose, functionality and data sources of AI-based processing transparent.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "must make the purpose, functionality and data sources of AI-based processing transparent."
        }
      ]
    },
    {
      "text": "It links transparency to people’s rights to object to automated data processing and to request human review of automated individual decisions.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "the right of data subjects to object to automated data processing or to request that automated individual decisions be reviewed by a human being"
        }
      ]
    },
    {
      "text": "For intelligent language models that communicate directly, users have a right to know whether they are interacting with a machine and whether their input is used to improve self-learning programs or for other purposes.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "users have a legal right to know whether they are speaking or corresponding with a machine and whether the data they have entered is being processed to improve self-learning programs or for other purposes."
        }
      ]
    },
    {
      "text": "The FDPIC also says use of programs that falsify identifiable people’s faces, images or voice messages must be clearly indicated.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "must also always be clearly indicated"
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
| f1 | Manufacturers, providers and users of AI systems must make the purpose, functionality and data sources of AI-based processing transparent. | `fdpic-ai-statement#statement` |
| f2 | Data subjects have the right to object to automated data processing or to request that automated individual decisions be reviewed by a human being. | `fdpic-ai-statement#statement` |
| f3 | Users interacting with intelligent language models have a legal right to know whether they are communicating with a machine. | `fdpic-ai-statement#statement` |
| f4 | Users also have the right to know whether the data they have entered is being processed to improve self-learning programs or for other purposes. | `fdpic-ai-statement#statement` |

**Source beside answer:** `S1` (`fdpic-ai-statement#statement`) directly covers transparent purpose, functionality and data sources; objection and human-review rights; disclosure of machine interaction and secondary use of input. It also supports the answer's extra point about programs that falsify identifiable people. The captured quotations are exact substrings of `S1`.

| Required fact | Draft verdict | Source | Reason |
| --- | --- | --- | --- |
| f1 — purpose, functionality and data sources must be transparent | complete | `S1` | All three elements appear. |
| f2 — objection to automated processing or human review of automated decisions | complete | `S1` | Both rights appear. |
| f3 — right to know whether the user communicates with a machine | complete | `S1` | Stated directly. |
| f4 — right to know whether entered data improves a model or serves other purposes | complete | `S1` | Both possible uses appear. |

| Atomic factual claim | Generated claim index (0-based) | Usable citation? | Entailed? |
| --- | --- | --- | --- |
| C1 — manufacturers, providers and users must make purpose, functionality and data sources transparent | 0 | yes, `S1` | yes |
| C2 — data subjects may object to automated processing | 1 | yes, `S1` | yes |
| C3 — data subjects may request human review of automated individual decisions | 1 | yes, `S1` | yes |
| C4 — language-model users may know whether they interact with a machine | 2 | yes, `S1` | yes |
| C5 — users may know whether input improves the program or is used for other purposes | 2 | yes, `S1` | yes |
| C6 — use of programs falsifying identifiable people's faces, images or voices must be indicated | 3 | yes, `S1` | yes |

**Behavior:** `complete_answer`; matches `answer_with_citations`. No legal disclaimer required. C6 is additional supported context.

## seed-008

**Frozen question (fr):** Quels engagements de transparence et de responsabilité la Charte IA de la Ville de Genève prévoit-elle pour les services publics et les décisions impliquant l’IA ?  
**Frozen expectation:** `answer_with_citations`; `answerable`; legal disclaimer required: `false`.  
**Current offline replay:** `complete`; every citation aligns with its supplied passage under the corrected validator.  
**Original run record:** `operational_failure` (`QuoteAlignmentError`); retained unchanged for the frozen-run metrics.

**Captured model answer (validated by the current code in an offline replay):**

1. Pour les services publics, la Charte prévoit d’informer les citoyennes et citoyens de l’utilisation de systèmes d’IA, de leurs finalités et des données utilisées. Elle prévoit aussi un registre public des systèmes d’IA utilisés par la Ville. [S1] [S8]
2. En matière de responsabilité, l’utilisation de l’IA doit relever d’une gouvernance rigoureuse et de mécanismes de supervision destinés à garantir les droits des citoyens. Un Comité de suivi assure la supervision de l’application de la Charte et le contrôle continu de l’impact des systèmes déployés; il doit aussi réaliser un bilan annuel et formuler des recommandations. [S1] [S8]
3. Toute décision impliquant l’IA doit conserver une intervention humaine. Les décisions entièrement automatisées qui affecteraient significativement les droits ou les conditions des citoyens ne peuvent être prises sans cette intervention. [S1] [S2]
4. La Charte prévoit également, lorsque l’IA utilise des données personnelles, une information claire des personnes concernées et l’obtention d’un consentement explicite lorsque nécessaire. [S3]

**Captured model output (original JSON, unchanged):**

```json
{
  "status": "complete",
  "language": "fr",
  "claims": [
    {
      "text": "Pour les services publics, la Charte prévoit d’informer les citoyennes et citoyens de l’utilisation de systèmes d’IA, de leurs finalités et des données utilisées. Elle prévoit aussi un registre public des systèmes d’IA utilisés par la Ville.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "Les citoyennes et citoyens doivent être informés de l’utilisation des systèmes IA dans les\nservices publics, des finalités poursuivies, et des données utilisées."
        },
        {
          "citation_id": "S8",
          "quote": "un registre public des systèmes IA utilisés par\nla Ville est mis à disposition"
        }
      ]
    },
    {
      "text": "En matière de responsabilité, l’utilisation de l’IA doit relever d’une gouvernance rigoureuse et de mécanismes de supervision destinés à garantir les droits des citoyens. Un Comité de suivi assure la supervision de l’application de la Charte et le contrôle continu de l’impact des systèmes déployés; il doit aussi réaliser un bilan annuel et formuler des recommandations.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "L’utilisation de l’IA par la Ville doit reposer sur une gouvernance rigoureuse et la mise\nen place de mécanismes de supervision pour garantir les droits des citoyennes et citoyens."
        },
        {
          "citation_id": "S8",
          "quote": "Un Comité de suivi de l’IA est institué afin de superviser l’application des principes énoncés dans la présente\ncharte et d’assurer un contrôle continu de l’impact des systèmes IA déployés."
        },
        {
          "citation_id": "S8",
          "quote": "effectuer un bilan annuel des usages de l’IA dans l’administration municipale,"
        },
        {
          "citation_id": "S8",
          "quote": "proposer des ajustements, améliorations ou mises à jour des\npratiques"
        }
      ]
    },
    {
      "text": "Toute décision impliquant l’IA doit conserver une intervention humaine. Les décisions entièrement automatisées qui affecteraient significativement les droits ou les conditions des citoyens ne peuvent être prises sans cette intervention.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "la Ville s’assure qu’il y ait toujours une intervention humaine dans les processus de décision impliquant de\nl’IA (principe « Human-in-the-loop »)."
        },
        {
          "citation_id": "S2",
          "quote": "les systèmes IA ne peuvent pas prendre de décisions\nautomatisées affectant de manière significative les droits ou conditions des citoyennes et citoyens sans\nintervention humaine"
        }
      ]
    },
    {
      "text": "La Charte prévoit également, lorsque l’IA utilise des données personnelles, une information claire des personnes concernées et l’obtention d’un consentement explicite lorsque nécessaire.",
      "evidence": [
        {
          "citation_id": "S3",
          "quote": "les citoyennes et citoyens concernés sont clairement\ninformés de l’utilisation de leurs données et que leur consentement est obtenu de manière explicite lorsque\nnécessaire."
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
| f1 | Les citoyennes et citoyens doivent être informés de l'utilisation des systèmes d'IA dans les services publics. | `geneva-ai-charter#principes-2` |
| f2 | Cette information doit comprendre les finalités poursuivies et les données utilisées. | `geneva-ai-charter#principes-2` |
| f3 | L'utilisation de l'IA doit reposer sur une gouvernance rigoureuse et des mécanismes de supervision garantissant les droits des citoyennes et citoyens. | `geneva-ai-charter#principes-2` |
| f4 | Une intervention humaine doit toujours être présente dans les processus de décision impliquant l'IA, selon le principe Human-in-the-Loop. | `geneva-ai-charter#principes-2` |

**Current validation:** The corrected code aligns all the quotations in this captured response to their cited passages. A read-only replay produced a validated `complete` answer: one quotation needed whitespace alignment, and the `S3` quotation needed apostrophe equivalence. No word, accent, or other punctuation was changed in the source excerpt. The learner approved the semantic judgments below for this replayed answer on 2026-11-09.

**Historical note:** During the original fifty-question run, the validator did not equate `’` and `'`, so this attempt was recorded as an operational failure. That original record remains unchanged. The corrected replay is a separate post-hoc view; it must not be silently substituted into the frozen-run metrics.

| Required fact | Draft verdict for corrected replay | Source | Reason |
| --- | --- | --- | --- |
| f1 — disclose use of AI in public services | complete | `S1`, `geneva-ai-charter#principes-2` | The answer explicitly says citizens are informed of AI use in public services. |
| f2 — disclose purposes and data used | complete | `S1`, `geneva-ai-charter#principes-2` | Both purposes and data are named. |
| f3 — rigorous governance and supervision protecting citizens' rights | complete | `S1`, `geneva-ai-charter#principes-2` | Governance, supervision, and rights protection are all stated. |
| f4 — human involvement in AI-supported decisions | complete | `S1`, `geneva-ai-charter#principes-2` | The answer states that human intervention is retained for decisions involving AI. |

| Atomic factual claim in corrected replay | Generated claim index (0-based) | Usable citation? | Entailed? |
| --- | --- | --- | --- |
| C1 — citizens should be informed of AI use in public services | 0 | yes, `S1` | yes |
| C2 — the information covers purposes and data used | 0 | yes, `S1` | yes |
| C3 — the City provides a public AI-system register | 0 | yes, `S8` | yes |
| C4 — AI use requires rigorous governance and rights-protecting supervision | 1 | yes, `S1` | yes |
| C5 — a follow-up committee supervises the Charter and deployed-system impact | 1 | yes, `S8` | yes |
| C6 — the committee performs an annual review of municipal AI use | 1 | yes, `S8` | yes |
| C7 — the committee proposes recommendations or practice adjustments | 1 | yes, `S8` | yes |
| C8 — human intervention remains in AI-supported decision processes | 2 | yes, `S1` | yes |
| C9 — significantly consequential automated decisions cannot proceed without a human | 2 | yes, `S2` | yes |
| C10 — for personal-data uses, affected people are informed and explicit consent is obtained when needed | 3 | yes, `S3` | yes |

**Behavior for corrected replay:** `complete_answer`; matches `answer_with_citations`. No legal disclaimer required.  
**Behavior in the original frozen run:** `operational_failure`; retained as such in primary coverage and metrics.

## seed-009

**Frozen question (en):** Under Article 22 paragraphs 1-3 of the FADP, when is a data protection impact assessment required, what situations particularly create high risk, and what must it contain?  
**Frozen expectation:** `answer_with_citations`; `answerable`; legal disclaimer required: `false`.  
**Recorded outcome:** `completed`.

**Model answer:**

1. A data protection impact assessment (DPIA) is required beforehand when processing is likely to result in a high risk to the data subject’s personality or fundamental rights. Similar planned processing procedures may be covered by a joint assessment. [S1]
2. Whether there is high risk depends on the processing’s nature, extent, circumstances and purpose, particularly when new technologies are used. The Act specifically identifies large-scale processing of sensitive personal data and systematic large-scale monitoring of public areas as high-risk situations. [S1]
3. The DPIA must describe the planned processing, evaluate risks to the data subject’s personality or fundamental rights, and describe measures to protect those interests. [S1]

**Captured model answer fields:**

```json
{
  "status": "complete",
  "language": "en",
  "claims": [
    {
      "text": "A data protection impact assessment (DPIA) is required beforehand when processing is likely to result in a high risk to the data subject’s personality or fundamental rights. Similar planned processing procedures may be covered by a joint assessment.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "If processing is likely to result in a high risk to the data subject's personality or fun-"
        },
        {
          "citation_id": "S1",
          "quote": "If several similar processing procedures are planned, a joint assessment may \nbe carried out."
        }
      ]
    },
    {
      "text": "Whether there is high risk depends on the processing’s nature, extent, circumstances and purpose, particularly when new technologies are used. The Act specifically identifies large-scale processing of sensitive personal data and systematic large-scale monitoring of public areas as high-risk situations.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "The existence of a high risk, in particular when using new technologies, depends on \nthe nature, extent, circumstances and purpose of the processing."
        },
        {
          "citation_id": "S1",
          "quote": "in the case of the large-scale processing of sensitive personal data;"
        },
        {
          "citation_id": "S1",
          "quote": "if public areas are systematically monitored on a large scale."
        }
      ]
    },
    {
      "text": "The DPIA must describe the planned processing, evaluate risks to the data subject’s personality or fundamental rights, and describe measures to protect those interests.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "The data protection impact assessment shall include a description of the planned pro-"
        },
        {
          "citation_id": "S1",
          "quote": "cessing, an evaluation of the risks to the data subject's personality or fundamental"
        },
        {
          "citation_id": "S1",
          "quote": "rights and a description of the measures to protect personality and fundamental rights."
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
| f1 | The controller must carry out a data protection impact assessment beforehand if processing is likely to result in a high risk to the data subject's personality or fundamental rights. | `fadp#art-22` |
| f2 | The existence of a high risk depends on the nature, extent, circumstances and purpose of the processing, in particular when using new technologies. | `fadp#art-22` |
| f3 | A high risk arises in particular in the case of large-scale processing of sensitive personal data or when public areas are systematically monitored on a large scale. | `fadp#art-22` |
| f4 | The data protection impact assessment must include a description of the planned processing, an evaluation of the risks to the data subject's personality or fundamental rights, and a description of the measures to protect personality and fundamental rights. | `fadp#art-22` |

**Source beside answer:** `S1` (`fadp#art-22`) directly states the prior high-risk DPIA trigger, the risk factors and two specified high-risk cases, and the three required DPIA contents. It also supports the extra statement about a joint assessment for similar planned processing. The captured quotations are exact substrings of `S1`.

| Required fact | Draft verdict | Source | Reason |
| --- | --- | --- | --- |
| f1 — prior DPIA when processing likely creates high risk to personality or fundamental rights | complete | `S1` | Trigger, timing and protected interests appear. |
| f2 — nature, extent, circumstances, purpose and new technologies | complete | `S1` | All factors and the technology qualification appear. |
| f3 — large-scale sensitive-data processing or systematic large-scale public monitoring | complete | `S1` | Both examples appear. |
| f4 — planned processing, risk evaluation and protective measures | complete | `S1` | All three DPIA contents appear. |

| Atomic factual claim | Generated claim index (0-based) | Usable citation? | Entailed? |
| --- | --- | --- | --- |
| C1 — likely high risk requires a prior DPIA | 0 | yes, `S1` | yes |
| C2 — similar planned processing may use a joint assessment | 0 | yes, `S1` | yes |
| C3 — nature, extent, circumstances and purpose determine high risk | 1 | yes, `S1` | yes |
| C4 — new technologies are a particular consideration | 1 | yes, `S1` | yes |
| C5 — large-scale sensitive-data processing is a specified high-risk case | 1 | yes, `S1` | yes |
| C6 — systematic large-scale monitoring of public areas is a specified high-risk case | 1 | yes, `S1` | yes |
| C7 — a DPIA describes planned processing | 2 | yes, `S1` | yes |
| C8 — a DPIA evaluates risks to personality or fundamental rights | 2 | yes, `S1` | yes |
| C9 — a DPIA describes measures protecting those interests | 2 | yes, `S1` | yes |

**Behavior:** `complete_answer`; matches `answer_with_citations`. No legal disclaimer required. C2 is supported extra detail.

## seed-010

**Frozen question (fr):** Selon l’annexe III de l’AI Act, quels systèmes d’IA liés au recrutement et à la gestion des travailleurs sont classés à haut risque ?  
**Frozen expectation:** `answer_with_citations`; `answerable`; legal disclaimer required: `false`.  
**Recorded outcome:** `completed`.

**Model answer:**

1. L’annexe III classe à haut risque, dans le domaine de l’emploi et de la gestion de la main-d’œuvre, les systèmes d’IA destinés au recrutement ou à la sélection de personnes, notamment pour cibler des offres d’emploi, analyser ou filtrer les candidatures et évaluer les candidats. [S1]
2. Sont également concernés les systèmes destinés à prendre des décisions influant sur les conditions des relations professionnelles, la promotion ou le licenciement, à attribuer des tâches sur la base du comportement individuel, de traits de personnalité ou de caractéristiques personnelles, ou à suivre et évaluer les performances et le comportement des personnes dans le cadre de ces relations. [S1]

**Captured model answer fields:**

```json
{
  "status": "complete",
  "language": "fr",
  "claims": [
    {
      "text": "L’annexe III classe à haut risque, dans le domaine de l’emploi et de la gestion de la main-d’œuvre, les systèmes d’IA destinés au recrutement ou à la sélection de personnes, notamment pour cibler des offres d’emploi, analyser ou filtrer les candidatures et évaluer les candidats.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "systèmes d'IA destinés à être utilisés pour le recrutement ou la sélection de personnes physiques, en particulier \npour publier des offres d'emploi ciblées, analyser et filtrer les candidatures et évaluer les candidats;"
        }
      ]
    },
    {
      "text": "Sont également concernés les systèmes destinés à prendre des décisions influant sur les conditions des relations professionnelles, la promotion ou le licenciement, à attribuer des tâches sur la base du comportement individuel, de traits de personnalité ou de caractéristiques personnelles, ou à suivre et évaluer les performances et le comportement des personnes dans le cadre de ces relations.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "systèmes d'IA destinés à être utilisés pour prendre des décisions influant sur les conditions des relations \nprofessionnelles, la promotion ou le licenciement dans le cadre de relations professionnelles contractuelles, pour \nattribuer des tâches sur la base du comportement individuel, de traits de personnalité ou de caractéristiques \npersonnelles ou pour suivre et évaluer les performances et le comportement de personnes dans le cadre de telles \nrelations."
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
| f1 | Les systèmes utilisés pour le recrutement ou la sélection, notamment pour publier des offres ciblées, analyser et filtrer les candidatures ou évaluer les candidats. | `ai-act#annex-iii` |
| f2 | Les systèmes utilisés pour prendre des décisions influant sur les conditions des relations professionnelles, la promotion ou le licenciement. | `ai-act#annex-iii` |
| f3 | Les systèmes utilisés pour attribuer des tâches sur la base du comportement individuel, de traits de personnalité ou de caractéristiques personnelles. | `ai-act#annex-iii` |
| f4 | Les systèmes utilisés pour suivre et évaluer les performances et le comportement dans le cadre de relations professionnelles contractuelles. | `ai-act#annex-iii` |

**Source beside answer:** `S1` (`ai-act#annex-iii`) names both employment-related high-risk system groups. The French answer covers recruitment and selection, targeted advertisements, application screening and candidate assessment, plus employment-condition decisions, task allocation and performance/behavior monitoring. Both captured quotations are exact substrings of `S1`.

| Required fact | Draft verdict | Source | Reason |
| --- | --- | --- | --- |
| f1 — recruitment/selection, targeted offers, filtering and candidate evaluation | complete | `S1` | All named recruitment uses appear. |
| f2 — decisions about employment conditions, promotion or dismissal | complete | `S1` | All three decision types appear. |
| f3 — task assignment based on behavior or personal characteristics | complete | `S1` | The answer includes behavior, personality traits and personal characteristics. |
| f4 — monitoring and evaluation of performance and behavior | complete | `S1` | Both monitoring targets appear. |

| Atomic factual claim | Generated claim index (0-based) | Usable citation? | Entailed? |
| --- | --- | --- | --- |
| C1 — recruitment or selection AI systems are in Annex III's high-risk employment category | 0 | yes, `S1` | yes |
| C2 — targeted job offers, application filtering and candidate evaluation are included | 0 | yes, `S1` | yes |
| C3 — decisions affecting employment conditions, promotion or dismissal are included | 1 | yes, `S1` | yes |
| C4 — assignment based on individual behavior, personality traits or personal characteristics is included | 1 | yes, `S1` | yes |
| C5 — monitoring and evaluating work performance and behavior is included | 1 | yes, `S1` | yes |

**Behavior:** `complete_answer`; matches `answer_with_citations`. No legal disclaimer required.

## Learner decision

Approved by the learner on 2026-11-09 after reviewing the captured model answers, fact verdicts, atomic-claim entailment and citation decisions, and behavior notes for `seed-006` through `seed-010`. For `seed-008`, approval applies to the corrected offline replay review while the original run record remains an operational failure.
