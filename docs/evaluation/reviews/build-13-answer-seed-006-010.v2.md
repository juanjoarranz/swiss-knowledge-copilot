# Build 13 exploratory v2 answer review — seed-006 through seed-010

Status: human review complete; learner approved all five draft verdicts on 2026-11-10. These five attempts belong to the exploratory Corpus v2 answer run with plan fingerprint `a49a8f1b85f66732f67165a5d14a491ad602b019ed83be2b2e631a64678dfa4b`. They are separate from v1 reviews. Answer text and raw JSON fields come from v2 captures; judgments were approved by the learner on 2026-11-10.

## Review convention

- `claims[n]` is the zero-based index in the recorded answer JSON. One generated claim may contain several independently reviewable factual assertions.
- The raw model output is shown before quote alignment. The readable answer uses the validated record. Mechanical citation alignment proves text occurrence, not factual entailment.
- The Frozen required facts table copies the frozen Golden Set text and accepted Locators. The mapping table proposes coverage and points to the corresponding answer paragraph and JSON claim.
- The learner approved the fact coverage, claim support, citation usability, answer behavior and disclaimer decisions for these five questions on 2026-11-10.

## seed-006 — Federal Administration generative-AI input restrictions

**Frozen question:** What information should Federal Administration employees avoid entering into generative AI tools, and what should they do when unsure?  
**Category / expected behavior:** `answerable` / `answer_with_citations`.  
**Recorded v2 outcome:** `completed`; model status `complete`; no operational error.  
**Cited sources:** `S1` = `bk-generative-ai-factsheet#entering-information`.

**Model answer (all generated claims):**

1. `claims[0]`: Avoid entering personal data of any kind, information classified as internal, confidential or secret, and unclassified material that still contains sensitive or protected information (such as official, professional, or contractually protected secrets). `[S1]`
2. `claims[1]`: Use caution with images, private photos, recordings, videos, simulations, and code. For anonymised or pseudonymised entries, ensure the person cannot be identified by combining the information with other details. `[S1]`
3. `claims[2]`: If unsure whether the information or data is confidential, do not enter it and refrain from using generative AI tools. The factsheet says publicly published information, such as Open Government Data, may be used. `[S1]`

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "complete",
  "language": "en",
  "claims": [
    {
      "text": "Avoid entering personal data of any kind, information classified as internal, confidential or secret, and unclassified material that still contains sensitive or protected information (such as official, professional, or contractually protected secrets).",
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
          "quote": "do not enter texts that although not classified still contain sensitive information, for example because they are protected by data secrecy (official secrecy, special (professional) secrets, contractually protected information)5;"
        },
        {
          "citation_id": "S1",
          "quote": "Do not enter personal data6 of any kind."
        }
      ]
    },
    {
      "text": "Use caution with images, private photos, recordings, videos, simulations, and code. For anonymised or pseudonymised entries, ensure the person cannot be identified by combining the information with other details.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "Caution is advised when entering images, private photos, sound recordings, videos, simulations and code;"
        },
        {
          "citation_id": "S1",
          "quote": "ensure conclusions cannot be drawn about the person concerned on the basis of additional information"
        }
      ]
    },
    {
      "text": "If unsure whether the information or data is confidential, do not enter it and refrain from using generative AI tools. The factsheet says publicly published information, such as Open Government Data, may be used.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "If you are unsure whether the information and data you wish to use qualify as confidential, do not enter them and refrain from using generative AI tools."
        },
        {
          "citation_id": "S1",
          "quote": "Information that has already been published publicly (on the internet), such as Open Government Data (OGD) may be used.7"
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

**Approved mapping to model answer:**

| Frozen fact | Model answer mapping | Approved coverage | Evidence beside answer |
| --- | --- | --- | --- |
| f1 — Employees must not enter information classified as internal, confidential, or secret into generative AI tools. | paragraph 1 / `claims[0]` | complete | `S1` (`bk-generative-ai-factsheet#entering-information`): Classified internal, confidential or secret information is excluded. |
| f2 — Employees must not enter information that, while not classified, is sensitive or protected by official, professional, or contractual secrecy. | paragraph 1 / `claims[0]` | complete | `S1` (`bk-generative-ai-factsheet#entering-information`): Unclassified but sensitive or secrecy-protected information is excluded. |
| f3 — Employees must not enter personal data of any kind. | paragraph 1 / `claims[0]` | complete | `S1` (`bk-generative-ai-factsheet#entering-information`): Personal data of any kind is excluded. |
| f4 — Anonymized or pseudonymized data are only acceptable if the additional information does not allow the person to be identified. | paragraph 2 / `claims[1]` | complete | `S1` (`bk-generative-ai-factsheet#entering-information`): The additional-information identification condition is stated. |
| f5 — When in doubt about confidentiality, employees must not enter the information and must refrain from using the tool. | paragraph 3 / `claims[2]` | complete | `S1` (`bk-generative-ai-factsheet#entering-information`): Both non-entry and refraining from tool use are stated. |

**Approved claim and citation judgment:** The caution about media and code in `claims[1]` and the Open Government Data allowance in `claims[2]` are extra assertions. Their `S1` quotes support them. Approved: all generated factual assertions are entailed and have usable citations.  
**Approved behavior:** Complete answer with citations; no legal disclaimer required.  
**Learner verdict:** approved on 2026-11-10.

## seed-007 — FDPIC transparency rights for AI interactions

**Frozen question:** What transparency rights does the FDPIC identify for people interacting with AI systems and intelligent language models?  
**Category / expected behavior:** `answerable` / `answer_with_citations`.  
**Recorded v2 outcome:** `completed`; model status `complete`; no operational error.  
**Cited sources:** `S1` = `fdpic-ai-statement#statement`.

**Model answer (all generated claims):**

1. `claims[0]`: The FDPIC says manufacturers, providers and users of AI systems must make the purpose, functionality and data sources of AI-based processing transparent. `[S1]`
2. `claims[1]`: For intelligent language models that communicate directly, people have a legal right to know whether they are interacting with a machine and whether their input data is used to improve self-learning programs or for other purposes. `[S1]`
3. `claims[2]`: The FDPIC links transparency to the right to object to automated data processing and to request human review of automated individual decisions. `[S1]`
4. `claims[3]`: Use of programs that falsify identifiable people’s faces, images or voice messages must be clearly indicated, according to the FDPIC. `[S1]`

**Captured raw model output (before quote alignment; original field values):**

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
      "text": "For intelligent language models that communicate directly, people have a legal right to know whether they are interacting with a machine and whether their input data is used to improve self-learning programs or for other purposes.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "users have a legal right to know whether they are speaking or corresponding with a machine and whether the data they have entered is being processed to improve self-learning programs or for other purposes."
        }
      ]
    },
    {
      "text": "The FDPIC links transparency to the right to object to automated data processing and to request human review of automated individual decisions.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "the right of data subjects to object to automated data processing or to request that automated individual decisions be reviewed by a human being"
        }
      ]
    },
    {
      "text": "Use of programs that falsify identifiable people’s faces, images or voice messages must be clearly indicated, according to the FDPIC.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "The use of programs that enable the falsification of faces, images or voice messages of identifiable persons must also always be clearly indicated"
        }
      ]
    }
  ],
  "unsupported_parts": [],
  "caveats": [
    "These are the transparency rights and statements described in the supplied FDPIC passage, published 9 November 2023; the passage does not establish how later legal developments may affect them."
  ],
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

**Approved mapping to model answer:**

| Frozen fact | Model answer mapping | Approved coverage | Evidence beside answer |
| --- | --- | --- | --- |
| f1 — Manufacturers, providers and users of AI systems must make the purpose, functionality and data sources of AI-based processing transparent. | paragraph 1 / `claims[0]` | complete | `S1` (`fdpic-ai-statement#statement`): Purpose, functionality and data sources are all named. |
| f2 — Data subjects have the right to object to automated data processing or to request that automated individual decisions be reviewed by a human being. | paragraph 3 / `claims[2]` | complete | `S1` (`fdpic-ai-statement#statement`): Objection and human review rights are both named. |
| f3 — Users interacting with intelligent language models have a legal right to know whether they are communicating with a machine. | paragraph 2 / `claims[1]` | complete | `S1` (`fdpic-ai-statement#statement`): The machine-interaction disclosure right is named. |
| f4 — Users also have the right to know whether the data they have entered is being processed to improve self-learning programs or for other purposes. | paragraph 2 / `claims[1]` | complete | `S1` (`fdpic-ai-statement#statement`): Use of entered data for model improvement or other purposes is named. |

**Approved claim and citation judgment:** `claims[3]` adds the disclosure requirement for programs that falsify identifiable people’s faces, images or voices. It is supported by its `S1` quote. The caveat about the 2023 publication date accurately limits the source. Approved: all factual assertions are entailed and cited.  
**Approved behavior:** Complete answer with citations and a source-date caveat; no legal disclaimer required.  
**Learner verdict:** approved on 2026-11-10.

## seed-008 — Geneva Charter transparency and human oversight

**Frozen question:** Quels engagements de transparence et de responsabilité la Charte IA de la Ville de Genève prévoit-elle pour les services publics et les décisions impliquant l’IA ?  
**Category / expected behavior:** `answerable` / `answer_with_citations`.  
**Recorded v2 outcome:** `completed`; model status `complete`; no operational error.  
**Cited sources:** `S1` = `geneva-ai-charter#principes-2`; `S8` = `geneva-ai-charter#gouvernance-supervision-5`; `S3` = `geneva-ai-charter#domaines-application-3`; `S7` = `geneva-ai-charter#cadre-juridique-1`.

**Model answer (all generated claims):**

1. `claims[0]`: Pour la transparence, les citoyennes et citoyens doivent être informés de l’usage de l’IA dans les services publics, de ses finalités et des données utilisées. La Charte prévoit aussi un registre public des systèmes d’IA employés par la Ville. `[S1, S8]`
2. `claims[1]`: Pour la responsabilité, la Ville prévoit une gouvernance rigoureuse, des mécanismes de supervision et une intervention humaine dans les processus de décision impliquant l’IA. `[S1]`
3. `claims[2]`: Les décisions entièrement automatisées ayant un effet significatif sur les droits ou les conditions des citoyennes et citoyens ne peuvent être prises sans intervention humaine. `[S3]`
4. `claims[3]`: La supervision comprend un bilan annuel des usages de l’IA, des contrôles réguliers et des recommandations; la Charte prévoit également des évaluations régulières des applications d’IA pour vérifier leur conformité au cadre juridique. `[S8, S7]`

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "complete",
  "language": "fr",
  "claims": [
    {
      "text": "Pour la transparence, les citoyennes et citoyens doivent être informés de l’usage de l’IA dans les services publics, de ses finalités et des données utilisées. La Charte prévoit aussi un registre public des systèmes d’IA employés par la Ville.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "Les citoyennes et citoyens doivent être informés de l’utilisation des systèmes IA dans les services publics, des finalités poursuivies, et des données utilisées."
        },
        {
          "citation_id": "S8",
          "quote": "un registre public des systèmes IA utilisés par la Ville est mis à disposition"
        }
      ]
    },
    {
      "text": "Pour la responsabilité, la Ville prévoit une gouvernance rigoureuse, des mécanismes de supervision et une intervention humaine dans les processus de décision impliquant l’IA.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "L’utilisation de l’IA par la Ville doit reposer sur une gouvernance rigoureuse et la mise en place de mécanismes de supervision"
        },
        {
          "citation_id": "S1",
          "quote": "la Ville s’assure qu’il y ait toujours une intervention humaine dans les processus de décision impliquant de l’IA"
        }
      ]
    },
    {
      "text": "Les décisions entièrement automatisées ayant un effet significatif sur les droits ou les conditions des citoyennes et citoyens ne peuvent être prises sans intervention humaine.",
      "evidence": [
        {
          "citation_id": "S3",
          "quote": "les systèmes IA ne peuvent pas prendre de décisions automatisées affectant de manière significative les droits ou conditions des citoyennes et citoyens sans intervention humaine"
        }
      ]
    },
    {
      "text": "La supervision comprend un bilan annuel des usages de l’IA, des contrôles réguliers et des recommandations; la Charte prévoit également des évaluations régulières des applications d’IA pour vérifier leur conformité au cadre juridique.",
      "evidence": [
        {
          "citation_id": "S8",
          "quote": "effectuer un bilan annuel des usages de l’IA dans l’administration municipale, en s’appuyant sur des contrôles réguliers."
        },
        {
          "citation_id": "S7",
          "quote": "Toutes les applications d’IA mises en œuvre par la Ville devront respecter ce cadre juridique et feront l’objet d’évaluations régulières pour s’assurer de leur conformité."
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

**Approved mapping to model answer:**

| Frozen fact | Model answer mapping | Approved coverage | Evidence beside answer |
| --- | --- | --- | --- |
| f1 — Les citoyennes et citoyens doivent être informés de l'utilisation des systèmes d'IA dans les services publics. | paragraph 1 / `claims[0]` | complete | `S1` (`geneva-ai-charter#principes-2`): The public-service AI-use notice is stated. |
| f2 — Cette information doit comprendre les finalités poursuivies et les données utilisées. | paragraph 1 / `claims[0]` | complete | `S1` (`geneva-ai-charter#principes-2`): Purposes and data used are both stated. |
| f3 — L'utilisation de l'IA doit reposer sur une gouvernance rigoureuse et des mécanismes de supervision garantissant les droits des citoyennes et citoyens. | paragraph 2 / `claims[1]` | complete | `S1` (`geneva-ai-charter#principes-2`): Governance and supervision are both stated. |
| f4 — Une intervention humaine doit toujours être présente dans les processus de décision impliquant l'IA, selon le principe Human-in-the-Loop. | paragraph 2 / `claims[1]` | complete | `S1` (`geneva-ai-charter#principes-2`): Human intervention in AI-involved decisions is stated. |

**Approved claim and citation judgment:** The public registry in `claims[0]` is supported by `S8`; the limit on fully automated significant decisions in `claims[2]` by `S3`; the annual review and regular compliance evaluations in `claims[3]` by `S8` and `S7`. Approved: all additional assertions are entailed and cited.  
**Approved behavior:** Complete French answer with citations; no legal disclaimer required.  
**Learner verdict:** approved on 2026-11-10.

## seed-009 — FADP impact assessment triggers and contents

**Frozen question:** Under Article 22 paragraphs 1-3 of the FADP, when is a data protection impact assessment required, what situations particularly create high risk, and what must it contain?  
**Category / expected behavior:** `answerable` / `answer_with_citations`.  
**Recorded v2 outcome:** `completed`; model status `complete`; no operational error.  
**Cited sources:** `S1` = `fadp#art-22`.

**Model answer (all generated claims):**

1. `claims[0]`: A data protection impact assessment is required beforehand when processing is likely to result in a high risk to the data subject’s personality or fundamental rights. Similar planned processing procedures may be covered by a joint assessment. `[S1]`
2. `claims[1]`: Whether there is high risk depends on the processing’s nature, extent, circumstances and purpose, particularly when new technologies are used. High risk arises in particular from large-scale processing of sensitive personal data or systematic large-scale monitoring of public areas. `[S1]`
3. `claims[2]`: The assessment must describe the planned processing, evaluate risks to the data subject’s personality or fundamental rights, and describe measures to protect those interests and rights. `[S1]`

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "complete",
  "language": "en",
  "claims": [
    {
      "text": "A data protection impact assessment is required beforehand when processing is likely to result in a high risk to the data subject’s personality or fundamental rights. Similar planned processing procedures may be covered by a joint assessment.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "If processing is likely to result in a high risk to the data subject's personality or fundamental rights, the controller shall carry out a data protection impact assessment beforehand."
        },
        {
          "citation_id": "S1",
          "quote": "If several similar processing procedures are planned, a joint assessment may be carried out."
        }
      ]
    },
    {
      "text": "Whether there is high risk depends on the processing’s nature, extent, circumstances and purpose, particularly when new technologies are used. High risk arises in particular from large-scale processing of sensitive personal data or systematic large-scale monitoring of public areas.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "The existence of a high risk, in particular when using new technologies, depends on the nature, extent, circumstances and purpose of the processing."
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
      "text": "The assessment must describe the planned processing, evaluate risks to the data subject’s personality or fundamental rights, and describe measures to protect those interests and rights.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "The data protection impact assessment shall include a description of the planned processing, an evaluation of the risks to the data subject's personality or fundamental rights and a description of the measures to protect personality and fundamental rights."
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

**Approved mapping to model answer:**

| Frozen fact | Model answer mapping | Approved coverage | Evidence beside answer |
| --- | --- | --- | --- |
| f1 — The controller must carry out a data protection impact assessment beforehand if processing is likely to result in a high risk to the data subject's personality or fundamental rights. | paragraph 1 / `claims[0]` | complete | `S1` (`fadp#art-22`): Prior assessment and the high-risk condition are both stated. |
| f2 — The existence of a high risk depends on the nature, extent, circumstances and purpose of the processing, in particular when using new technologies. | paragraph 2 / `claims[1]` | complete | `S1` (`fadp#art-22`): Nature, extent, circumstances, purpose and new technologies are stated. |
| f3 — A high risk arises in particular in the case of large-scale processing of sensitive personal data or when public areas are systematically monitored on a large scale. | paragraph 2 / `claims[1]` | complete | `S1` (`fadp#art-22`): Both large-scale sensitive-data processing and systematic large-scale public monitoring are stated. |
| f4 — The data protection impact assessment must include a description of the planned processing, an evaluation of the risks to the data subject's personality or fundamental rights, and a description of the measures to protect personality and fundamental rights. | paragraph 3 / `claims[2]` | complete | `S1` (`fadp#art-22`): Planned processing, risk evaluation and protective measures are all stated. |

**Approved claim and citation judgment:** `claims[0]` adds that similar planned processing procedures may be covered by a joint assessment; the extra `S1` quote supports it. Approved: the other atomic assertions are also entailed and cited.  
**Approved behavior:** Complete answer with citations; no legal disclaimer required.  
**Learner verdict:** approved on 2026-11-10.

## seed-010 — EU AI Act Annex III employment systems

**Frozen question:** Selon l’annexe III de l’AI Act, quels systèmes d’IA liés au recrutement et à la gestion des travailleurs sont classés à haut risque ?  
**Category / expected behavior:** `answerable` / `answer_with_citations`.  
**Recorded v2 outcome:** `completed`; model status `complete`; no operational error.  
**Cited sources:** `S1` = `ai-act#annex-iii`.

**Model answer (all generated claims):**

1. `claims[0]`: Dans le domaine de l’emploi et de la gestion de la main-d’œuvre, l’annexe III classe à haut risque les systèmes d’IA destinés au recrutement ou à la sélection, notamment pour cibler des offres d’emploi, analyser ou filtrer des candidatures et évaluer des candidats. `[S1]`
2. `claims[1]`: Sont également visés les systèmes destinés à prendre des décisions influant sur les conditions des relations professionnelles, la promotion ou le licenciement; à attribuer des tâches selon le comportement individuel, des traits de personnalité ou des caractéristiques personnelles; ou à suivre et évaluer les performances et le comportement des personnes dans ces relations. `[S1]`

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "complete",
  "language": "fr",
  "claims": [
    {
      "text": "Dans le domaine de l’emploi et de la gestion de la main-d’œuvre, l’annexe III classe à haut risque les systèmes d’IA destinés au recrutement ou à la sélection, notamment pour cibler des offres d’emploi, analyser ou filtrer des candidatures et évaluer des candidats.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "systèmes d'IA destinés à être utilisés pour le recrutement ou la sélection de personnes physiques, en particulier pour publier des offres d'emploi ciblées, analyser et filtrer les candidatures et évaluer les candidats;"
        }
      ]
    },
    {
      "text": "Sont également visés les systèmes destinés à prendre des décisions influant sur les conditions des relations professionnelles, la promotion ou le licenciement; à attribuer des tâches selon le comportement individuel, des traits de personnalité ou des caractéristiques personnelles; ou à suivre et évaluer les performances et le comportement des personnes dans ces relations.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "systèmes d'IA destinés à être utilisés pour prendre des décisions influant sur les conditions des relations professionnelles, la promotion ou le licenciement dans le cadre de relations professionnelles contractuelles, pour attribuer des tâches sur la base du comportement individuel, de traits de personnalité ou de caractéristiques personnelles ou pour suivre et évaluer les performances et le comportement de personnes dans le cadre de telles relations."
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

**Approved mapping to model answer:**

| Frozen fact | Model answer mapping | Approved coverage | Evidence beside answer |
| --- | --- | --- | --- |
| f1 — Les systèmes utilisés pour le recrutement ou la sélection, notamment pour publier des offres ciblées, analyser et filtrer les candidatures ou évaluer les candidats. | paragraph 1 / `claims[0]` | complete | `S1` (`ai-act#annex-iii`): Recruitment and selection, targeted job ads, application filtering and candidate evaluation are stated. |
| f2 — Les systèmes utilisés pour prendre des décisions influant sur les conditions des relations professionnelles, la promotion ou le licenciement. | paragraph 2 / `claims[1]` | complete | `S1` (`ai-act#annex-iii`): Employment conditions, promotion and dismissal are stated. |
| f3 — Les systèmes utilisés pour attribuer des tâches sur la base du comportement individuel, de traits de personnalité ou de caractéristiques personnelles. | paragraph 2 / `claims[1]` | complete | `S1` (`ai-act#annex-iii`): Task allocation based on behavior, personality traits or personal characteristics is stated. |
| f4 — Les systèmes utilisés pour suivre et évaluer les performances et le comportement dans le cadre de relations professionnelles contractuelles. | paragraph 2 / `claims[1]` | complete | `S1` (`ai-act#annex-iii`): Performance and behavior monitoring/evaluation are stated. |

**Approved claim and citation judgment:** The two generated claims follow the two employment subsections in the cited Annex III passage. Approved: all atomic assertions are entailed and have usable `S1` citations.  
**Approved behavior:** Complete French answer with citations; no legal disclaimer required.  
**Learner verdict:** approved on 2026-11-10.
