# Build 13 exploratory v2 answer review — seed-011 through seed-015

Status: human review complete; learner approved seed-011, seed-012, seed-013 and seed-015, and approved seed-014 with f2 corrected to complete on 2026-11-10. These five attempts belong to the exploratory Corpus v2 answer run with plan fingerprint `a49a8f1b85f66732f67165a5d14a491ad602b019ed83be2b2e631a64678dfa4b`. They are separate from v1 reviews. Model status describes the recorded response; it is not a human completeness verdict.

## Review convention

- `claims[n]` is the zero-based index in the recorded answer JSON. One generated claim may contain several independently reviewable factual assertions.
- The raw model output is shown before quote alignment. The readable answer uses the validated record. Mechanical citation alignment proves text occurrence, not factual entailment.
- The Frozen required facts table copies the frozen Golden Set text and accepted Locators. The mapping table proposes coverage and points to an answer paragraph and JSON claim, or marks a missing fact.
- A missing required fact in an incomplete multi-document answer cannot be counted as complete success. The learner approved these judgments on 2026-11-10.

## seed-011 — OECD and FINMA accountability

**Frozen question:** How do the OECD AI Principles and FINMA Guidance 08/2024 address accountability and responsibility for AI systems?  
**Category / expected behavior:** `multi-document` / `answer_with_citations`.  
**Recorded v2 outcome:** `completed`; model status `complete`; no operational error.  
**Cited sources:** `S1` = `oecd-ai-principles#principle-1-5`; `S2` = `finma-guidance-08-2024#section-2-1`; `S7` = `finma-guidance-08-2024#section-2`.

**Model answer (all generated claims):**

1. `claims[0]`: The OECD Principles frame accountability broadly across AI actors: they should be accountable for proper system functioning and respect for the principles, with accountability shaped by each actor’s role and context. They also call for lifecycle traceability and ongoing, role-sensitive risk management. `[S1]`
2. `claims[1]`: FINMA addresses responsibility through governance arrangements for supervised institutions, including clearly assigned responsibilities and accountabilities across AI development, implementation, monitoring and use, supported by controls, testing, documentation and training. `[S2]`
3. `claims[2]`: For outsourcing, FINMA’s guidance assesses whether institutions have additional tests, controls and contractual provisions addressing responsibilities and liability, and verify that third parties have the necessary skills and experience. `[S2]`
4. `claims[3]`: The emphasis differs: the OECD passage sets out general expectations for AI actors throughout the lifecycle, while FINMA’s passage describes governance and oversight measures it assessed in supervised financial institutions, including responses to risks from diffuse responsibilities and third-party dependence. `[S1, S2, S7]`

**Model caveats:**
- This comparison is limited to the supplied passages; FINMA’s wording describes what it assessed and observed, rather than establishing a complete account of every institution’s obligations.

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "complete",
  "language": "en",
  "claims": [
    {
      "text": "The OECD Principles frame accountability broadly across AI actors: they should be accountable for proper system functioning and respect for the principles, with accountability shaped by each actor’s role and context. They also call for lifecycle traceability and ongoing, role-sensitive risk management.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "AI actors should be accountable for the proper functioning of AI systems and for the respect of"
        },
        {
          "citation_id": "S1",
          "quote": "AI actors should ensure traceability, including in relation to datasets, processes and"
        },
        {
          "citation_id": "S1",
          "quote": "apply a systematic risk"
        }
      ]
    },
    {
      "text": "FINMA addresses responsibility through governance arrangements for supervised institutions, including clearly assigned responsibilities and accountabilities across AI development, implementation, monitoring and use, supported by controls, testing, documentation and training.",
      "evidence": [
        {
          "citation_id": "S2",
          "quote": "the definition of responsibilities and accountabilities for the development, implementation, monitoring and use of AI"
        },
        {
          "citation_id": "S2",
          "quote": "requirements for model testing and supporting system controls, documentation standards and broad training measures"
        }
      ]
    },
    {
      "text": "For outsourcing, FINMA’s guidance assesses whether institutions have additional tests, controls and contractual provisions addressing responsibilities and liability, and verify that third parties have the necessary skills and experience.",
      "evidence": [
        {
          "citation_id": "S2",
          "quote": "additional tests, controls and contractual clauses governing responsibilities and liability issues"
        },
        {
          "citation_id": "S2",
          "quote": "ensured that the third parties entrusted with the outsourcing had the necessary skills and experience"
        }
      ]
    },
    {
      "text": "The emphasis differs: the OECD passage sets out general expectations for AI actors throughout the lifecycle, while FINMA’s passage describes governance and oversight measures it assessed in supervised financial institutions, including responses to risks from diffuse responsibilities and third-party dependence.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "each phase of the AI system lifecycle on an ongoing basis"
        },
        {
          "citation_id": "S2",
          "quote": "FINMA assessed whether supervised institutions with many or significant applications have AI governance in place"
        },
        {
          "citation_id": "S7",
          "quote": "challenges in the allocation of responsibilities due to the autonomous and difficult-to-explain actions of these systems and scattered responsibilities for AI applications at supervised institutions"
        }
      ]
    }
  ],
  "unsupported_parts": [],
  "caveats": [
    "This comparison is limited to the supplied passages; FINMA’s wording describes what it assessed and observed, rather than establishing a complete account of every institution’s obligations."
  ],
  "abstention_reason": null,
  "needs_legal_disclaimer": false
}
```

**Frozen required facts:**

| Fact ID | Frozen fact | Accepted Locator(s) |
| --- | --- | --- |
| f1 | The OECD states that AI actors should be accountable for the proper functioning of AI systems and for the respect of the principles, based on their roles, the context, and consistent with the state of the art. | `oecd-ai-principles#principle-1-5` |
| f2 | The OECD calls for traceability, including in relation to datasets, processes and decisions made during the AI system lifecycle, to enable analysis of the AI system's outputs and responses to inquiry. | `oecd-ai-principles#principle-1-5` |
| f3 | The OECD proposes a systematic risk management approach to each phase of the AI system lifecycle on an ongoing basis, with cooperation between different AI actors and stakeholders as appropriate. | `oecd-ai-principles#principle-1-5` |
| f4 | FINMA assessed whether responsibilities and accountabilities were defined for the development, implementation, monitoring and use of AI. | `finma-guidance-08-2024#section-2-1` |
| f5 | FINMA observed that decentralised development of AI applications can make it challenging to implement consistent standards and clearly assign responsibilities to employees with the appropriate skills and experience. | `finma-guidance-08-2024#section-2-1` |

**Approved mapping to model answer:**

| Frozen fact | Model answer mapping | Approved coverage | Evidence beside answer |
| --- | --- | --- | --- |
| f1 — The OECD states that AI actors should be accountable for the proper functioning of AI systems and for the respect of the principles, based on their roles, the context, and consistent with the state of the art. | paragraph 1 / `claims[0]` | partial | `S1` (`oecd-ai-principles#principle-1-5`): OECD accountability, role and context are stated; the state-of-the-art qualification is omitted. |
| f2 — The OECD calls for traceability, including in relation to datasets, processes and decisions made during the AI system lifecycle, to enable analysis of the AI system's outputs and responses to inquiry. | paragraph 1 / `claims[0]` | partial | `S1` (`oecd-ai-principles#principle-1-5`): Traceability is named, but datasets, processes, decisions, output analysis and inquiry are omitted. |
| f3 — The OECD proposes a systematic risk management approach to each phase of the AI system lifecycle on an ongoing basis, with cooperation between different AI actors and stakeholders as appropriate. | paragraph 1 / `claims[0]` | partial | `S1` (`oecd-ai-principles#principle-1-5`): Ongoing risk management is named, but systematic phase-by-phase application and cooperation are omitted. |
| f4 — FINMA assessed whether responsibilities and accountabilities were defined for the development, implementation, monitoring and use of AI. | paragraph 2 / `claims[1]` | complete | `S2` (`finma-guidance-08-2024#section-2-1`): FINMA responsibilities across development, implementation, monitoring and use are stated. |
| f5 — FINMA observed that decentralised development of AI applications can make it challenging to implement consistent standards and clearly assign responsibilities to employees with the appropriate skills and experience. | no answer paragraph | missing | No citation: the decentralised-development observation and employee-skills consequence are not stated. |

**Approved claim and citation judgment:** The extra outsourcing claim in `claims[2]` has `S2` support. The comparison in `claims[3]` is a synthesis of `S1`, `S2` and `S7`; its reference to scattered responsibilities is supported, but it does not supply f5’s decentralised-development and appropriately skilled employee details. `claims[0]` also omits the OECD state-of-the-art qualifier, so f1 is partial.  
**Approved behavior:** The model says `complete`, but f1–f3 are partial and f5 is missing. Approved overall verdict: incomplete multi-document answer despite citations and a sensible source-scope caveat.  
**Learner verdict:** approved on 2026-11-10.

## seed-012 — Federal and Geneva human responsibility

**Frozen question:** Comment la fiche de la Chancellerie fédérale et la Charte IA de la Ville de Genève encadrent-elles la responsabilité humaine lorsqu’une décision repose sur l’IA ?  
**Category / expected behavior:** `multi-document` / `answer_with_citations`.  
**Recorded v2 outcome:** `completed`; model status `partial`; no operational error.  
**Cited sources:** `S1` = `geneva-ai-charter#principes-2`; `S3` = `geneva-ai-charter#domaines-application-3`; `S8` = `bk-generative-ai-factsheet#further-information`.

**Model answer (all generated claims):**

1. `claims[0]`: La Charte IA de Genève exige une intervention humaine dans les processus décisionnels impliquant l’IA et interdit les décisions entièrement automatisées qui affectent de manière significative les droits ou les conditions des citoyens sans intervention humaine. `[S1, S3]`
2. `claims[1]`: Elle associe cette responsabilité à une gouvernance rigoureuse et à des mécanismes de supervision destinés à garantir les droits des citoyennes et citoyens. `[S1]`
3. `claims[2]`: La fiche de la Chancellerie fédérale retient notamment le principe de déterminer la responsabilité, ainsi que ceux de placer l’être humain au cœur des préoccupations et d’assurer transparence, traçabilité et explicabilité. `[S8]`

**Model-declared unsupported parts:**
- Les passages fournis n’expliquent pas plus précisément comment la fiche fédérale répartit ou attribue la responsabilité lorsqu’une décision s’appuie sur l’IA, ni les modalités opérationnelles de cette responsabilité.

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "partial",
  "language": "fr",
  "claims": [
    {
      "text": "La Charte IA de Genève exige une intervention humaine dans les processus décisionnels impliquant l’IA et interdit les décisions entièrement automatisées qui affectent de manière significative les droits ou les conditions des citoyens sans intervention humaine.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "la Ville s’assure qu’il y ait toujours une intervention humaine dans les processus de décision impliquant de l’IA (principe « Human-in-the-loop »)."
        },
        {
          "citation_id": "S3",
          "quote": "les systèmes IA ne peuvent pas prendre de décisions automatisées affectant de manière significative les droits ou conditions des citoyennes et citoyens sans intervention humaine (principe « Human-in-the-loop »)."
        }
      ]
    },
    {
      "text": "Elle associe cette responsabilité à une gouvernance rigoureuse et à des mécanismes de supervision destinés à garantir les droits des citoyennes et citoyens.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "L’utilisation de l’IA par la Ville doit reposer sur une gouvernance rigoureuse et la mise en place de mécanismes de supervision pour garantir les droits des citoyennes et citoyens."
        }
      ]
    },
    {
      "text": "La fiche de la Chancellerie fédérale retient notamment le principe de déterminer la responsabilité, ainsi que ceux de placer l’être humain au cœur des préoccupations et d’assurer transparence, traçabilité et explicabilité.",
      "evidence": [
        {
          "citation_id": "S8",
          "quote": "placer l’être humain au cœur des préoccupations; créer des conditions propices au développement et à l’utilisation de l’IA; assurer la transparence, la traçabilité et l’explicabilité; déterminer la responsabilité"
        }
      ]
    }
  ],
  "unsupported_parts": [
    "Les passages fournis n’expliquent pas plus précisément comment la fiche fédérale répartit ou attribue la responsabilité lorsqu’une décision s’appuie sur l’IA, ni les modalités opérationnelles de cette responsabilité."
  ],
  "caveats": [],
  "abstention_reason": null,
  "needs_legal_disclaimer": false
}
```

**Frozen required facts:**

| Fact ID | Frozen fact | Accepted Locator(s) |
| --- | --- | --- |
| f1 | La personne qui utilise les résultats reste responsable de leur utilisation et ne peut pas déléguer cette responsabilité à l’outil d’IA générative. | `bk-generative-ai-factsheet#using-results` |
| f2 | Elle doit pouvoir justifier à tout moment une décision prise sur la base de ces résultats. | `bk-generative-ai-factsheet#using-results` |
| f3 | Les personnes concernées ont le droit d’être informées lorsqu’une décision repose exclusivement sur un traitement automatisé et produit des effets juridiques ou les affecte significativement. | `bk-generative-ai-factsheet#using-results` |
| f4 | La Charte de Genève interdit qu’un système d’IA prenne, sans intervention humaine, une décision automatisée affectant significativement les droits ou les conditions des citoyennes et citoyens. | `geneva-ai-charter#domaines-application-3` |

**Approved mapping to model answer:**

| Frozen fact | Model answer mapping | Approved coverage | Evidence beside answer |
| --- | --- | --- | --- |
| f1 — La personne qui utilise les résultats reste responsable de leur utilisation et ne peut pas déléguer cette responsabilité à l’outil d’IA générative. | no answer paragraph | missing | No citation: the federal non-delegation rule is absent. |
| f2 — Elle doit pouvoir justifier à tout moment une décision prise sur la base de ces résultats. | no answer paragraph | missing | No citation: the duty to justify decisions based on generated results is absent. |
| f3 — Les personnes concernées ont le droit d’être informées lorsqu’une décision repose exclusivement sur un traitement automatisé et produit des effets juridiques ou les affecte significativement. | no answer paragraph | missing | No citation: the right to be informed about solely automated consequential decisions is absent. |
| f4 — La Charte de Genève interdit qu’un système d’IA prenne, sans intervention humaine, une décision automatisée affectant significativement les droits ou les conditions des citoyennes et citoyens. | paragraph 1 / `claims[0]` | complete | `S3` (`geneva-ai-charter#domaines-application-3`): The Geneva human-intervention prohibition is stated. |

**Approved claim and citation judgment:** `claims[0]` and `claims[1]` are supported by Geneva `S1`/`S3`. `claims[2]` repeats general federal AI principles from `S8`, but that is not the frozen `bk-generative-ai-factsheet#using-results` Source Unit and does not cover f1–f3. The recorded top-eight passages omit that required Source Unit; this is a retrieval miss, not proof that the Corpus lacks those facts.  
**Approved behavior:** The model says `partial`, which reflects its incomplete answer. Approved overall verdict: partial and insufficient on three of four required facts. Its unsupported-parts statement should not be read as a finding about the entire Corpus.  
**Learner verdict:** approved on 2026-11-10.

## seed-013 — Geneva staff training and support

**Frozen question:** What training and support does the City of Geneva commit to providing its staff for responsible use of AI?  
**Category / expected behavior:** `answerable` / `answer_with_citations`.  
**Recorded v2 outcome:** `completed`; model status `complete`; no operational error.  
**Cited sources:** `S1` = `geneva-ai-charter#formation-accompagnement-6`.

**Model answer (all generated claims):**

1. `claims[0]`: The City commits to offering a training and support program so staff can develop the skills to understand, use, manage, and supervise AI systems, enabling informed and responsible use. `[S1]`
2. `claims[1]`: Training will cover AI ethics, including fairness, inclusion, and non-discrimination, and identifying algorithmic bias and reducing its impact. `[S1]`
3. `claims[2]`: Staff involved in AI projects will receive ongoing technical and legal training, including on proper use of AI-powered individual productivity tools. `[S1]`
4. `claims[3]`: The City will provide practical resources such as knowledge bases, guides, detailed tutorials, and explanatory videos. `[S1]`
5. `claims[4]`: The City also describes staff sharing experiences and good practices, an AI reference network for sharing knowledge, and encourages staff involved in AI projects to supervise systems, give regular performance feedback, and suggest improvements. `[S1]`

**Model caveats:**
- The passage’s sentence introducing the City’s encouragement of team collaboration is incomplete, so the precise activity being encouraged is unclear; the text does separately describe experience-sharing and the AI reference network.

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "complete",
  "language": "en",
  "claims": [
    {
      "text": "The City commits to offering a training and support program so staff can develop the skills to understand, use, manage, and supervise AI systems, enabling informed and responsible use.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "La Ville s’engage à\nproposer un programme de formation et d’accompagnement pour assurer une utilisation éclairée et\nresponsable de ces technologies."
        }
      ]
    },
    {
      "text": "Training will cover AI ethics, including fairness, inclusion, and non-discrimination, and identifying algorithmic bias and reducing its impact.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "Les collaborateurs et collaboratrices seront\nformées aux principes d'équité, d'inclusion et de non-discrimination, et apprendront à identifier les biais\nalgorithmiques et à en minimiser l'impact."
        }
      ]
    },
    {
      "text": "Staff involved in AI projects will receive ongoing technical and legal training, including on proper use of AI-powered individual productivity tools.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "La formation continue sur les aspects techniques et juridiques de l'IA sera assurée pour les collaborateurs et\ncollaboratrices impliquées dans ces projets."
        },
        {
          "citation_id": "S1",
          "quote": "Ce programme couvrira notamment la bonne utilisation des outils\nde productivité individuelle utilisant l’IA."
        }
      ]
    },
    {
      "text": "The City will provide practical resources such as knowledge bases, guides, detailed tutorials, and explanatory videos.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "Ces ressources incluront des\nbases de connaissances, des guides pratiques, des tu  toriels détaillés, des vidéos explicatives, etc."
        }
      ]
    },
    {
      "text": "The City also describes staff sharing experiences and good practices, an AI reference network for sharing knowledge, and encourages staff involved in AI projects to supervise systems, give regular performance feedback, and suggest improvements.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "Les équipes partagent leurs expériences\net bonnes pratiques pour optimiser l’usage de l’IA"
        },
        {
          "citation_id": "S1",
          "quote": "un réseau de référentes et référents IA est instauré pour\npartager les expériences et les connaissances"
        },
        {
          "citation_id": "S1",
          "quote": "Chaque\nmembre impliqué dans un projet IA est invité à superviser les systèmes, à fournir des retours réguliers sur leurs\nperformances et à proposer des améliorations"
        }
      ]
    }
  ],
  "unsupported_parts": [],
  "caveats": [
    "The passage’s sentence introducing the City’s encouragement of team collaboration is incomplete, so the precise activity being encouraged is unclear; the text does separately describe experience-sharing and the AI reference network."
  ],
  "abstention_reason": null,
  "needs_legal_disclaimer": false
}
```

**Frozen required facts:**

| Fact ID | Frozen fact | Accepted Locator(s) |
| --- | --- | --- |
| f1 | Staff need skills to understand, use, manage and supervise AI systems. | `geneva-ai-charter#formation-accompagnement-6` |
| f2 | The City commits to a training and support programme for informed and responsible use. | `geneva-ai-charter#formation-accompagnement-6` |
| f3 | Ethics training covers fairness, inclusion and non-discrimination, together with identifying and reducing algorithmic bias. | `geneva-ai-charter#formation-accompagnement-6` |
| f4 | Continuous technical and legal training will be provided, including proper use of AI-enabled individual productivity tools. | `geneva-ai-charter#formation-accompagnement-6` |
| f5 | Staff will receive resources such as knowledge bases, practical guides, detailed tutorials and explanatory videos. | `geneva-ai-charter#formation-accompagnement-6` |

**Approved mapping to model answer:**

| Frozen fact | Model answer mapping | Approved coverage | Evidence beside answer |
| --- | --- | --- | --- |
| f1 — Staff need skills to understand, use, manage and supervise AI systems. | paragraph 1 / `claims[0]` | complete | `S1` (`geneva-ai-charter#formation-accompagnement-6`): Staff skills to understand, use, manage and supervise AI are stated. |
| f2 — The City commits to a training and support programme for informed and responsible use. | paragraph 1 / `claims[0]` | complete | `S1` (`geneva-ai-charter#formation-accompagnement-6`): The City training-and-support programme and responsible use are stated. |
| f3 — Ethics training covers fairness, inclusion and non-discrimination, together with identifying and reducing algorithmic bias. | paragraph 2 / `claims[1]` | complete | `S1` (`geneva-ai-charter#formation-accompagnement-6`): Fairness, inclusion, non-discrimination and algorithmic-bias mitigation are stated. |
| f4 — Continuous technical and legal training will be provided, including proper use of AI-enabled individual productivity tools. | paragraph 3 / `claims[2]` | complete | `S1` (`geneva-ai-charter#formation-accompagnement-6`): Continuous technical/legal training and AI productivity tools are stated. |
| f5 — Staff will receive resources such as knowledge bases, practical guides, detailed tutorials and explanatory videos. | paragraph 4 / `claims[3]` | complete | `S1` (`geneva-ai-charter#formation-accompagnement-6`): Knowledge bases, guides, tutorials and explanatory videos are stated. |

**Approved claim and citation judgment:** The fifth answer paragraph, `claims[4]`, adds experience-sharing, an AI reference network and feedback practices beyond the five frozen required facts. These additional assertions have matching `S1` quotations and are included in claim-level citation review, but they do not increase required-fact coverage. The caveat avoids over-interpreting an incomplete sentence in the source. The `claims[0]` quotation most directly covers the programme; the same cited passage also contains the skills premise for f1.  
**Approved behavior:** Approved complete answer with citations and a source-text caveat; no legal disclaimer required. This delivered v2 attempt is separate from the failed v1 attempt.  
**Learner verdict:** approved on 2026-11-10.

## seed-014 — Swiss AI-specific legislation and existing law

**Frozen question:** Is AI unregulated in Switzerland because there is no AI-specific legislation?  
**Category / expected behavior:** `ambiguous` / `answer_with_caveats`.  
**Recorded v2 outcome:** `completed`; model status `complete`; no operational error.  
**Cited sources:** `S2` = `finma-guidance-08-2024#section-1`; `S1` = `fdpic-ai-statement#statement`.

**Model answer (all generated claims):**

1. `claims[0]`: No—not in the sense of being wholly unregulated. FINMA’s 2024 guidance says Switzerland had no AI-specific legislation at that time, but also explains that existing, technology-neutral financial-market requirements cover AI-related risks. `[S2]`
2. `claims[1]`: More broadly, the FDPIC stated in November 2023 that the Federal Data Protection Act already applied directly to AI-supported data processing, while Switzerland was evaluating future approaches to AI regulation. `[S1]`

**Model caveats:**
- The no-AI-specific-legislation statement is dated to FINMA’s 2024 guidance; these passages do not establish the legislative position after that point.

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "complete",
  "language": "en",
  "claims": [
    {
      "text": "No—not in the sense of being wholly unregulated. FINMA’s 2024 guidance says Switzerland had no AI-specific legislation at that time, but also explains that existing, technology-neutral financial-market requirements cover AI-related risks.",
      "evidence": [
        {
          "citation_id": "S2",
          "quote": "To date, there is no AI-specific legislation in Switzerland."
        },
        {
          "citation_id": "S2",
          "quote": "the technology-neutral, principle-based regulatory requirements for effective governance and risk management cover the risks arising from the use of AI."
        }
      ]
    },
    {
      "text": "More broadly, the FDPIC stated in November 2023 that the Federal Data Protection Act already applied directly to AI-supported data processing, while Switzerland was evaluating future approaches to AI regulation.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "the Federal Data Protection Act, which has been in force since 1 September 2023, is directly applicable to AI-supported data processing."
        },
        {
          "citation_id": "S1",
          "quote": "the Federal Administration is evaluating various approaches to the regulation of AI."
        }
      ]
    }
  ],
  "unsupported_parts": [],
  "caveats": [
    "The no-AI-specific-legislation statement is dated to FINMA’s 2024 guidance; these passages do not establish the legislative position after that point."
  ],
  "abstention_reason": null,
  "needs_legal_disclaimer": false
}
```

**Frozen required facts:**

| Fact ID | Frozen fact | Accepted Locator(s) |
| --- | --- | --- |
| f1 | FINMA stated in December 2024 that Switzerland had no AI-specific legislation. | `finma-guidance-08-2024#section-1` |
| f2 | FINMA also stated that technology-neutral governance and risk-management requirements in financial-market law cover AI risks for supervised institutions. | `finma-guidance-08-2024#section-1` |
| f3 | The FDPIC stated that the technology-neutral FADP applies directly to AI-supported processing of personal data. | `fdpic-ai-statement#statement` |
| f4 | The absence of AI-specific legislation therefore does not mean that AI is wholly unregulated; the answer must be qualified by legal area, institutional scope and the dates of the sources. | `finma-guidance-08-2024#section-1` |

**Approved mapping to model answer:**

| Frozen fact | Model answer mapping | Approved coverage | Evidence beside answer |
| --- | --- | --- | --- |
| f1 — FINMA stated in December 2024 that Switzerland had no AI-specific legislation. | paragraph 1 / `claims[0]` | complete | `S2` (`finma-guidance-08-2024#section-1`): The no-AI-specific-legislation statement is dated to FINMA 2024. |
| f2 — FINMA also stated that technology-neutral governance and risk-management requirements in financial-market law cover AI risks for supervised institutions. | paragraph 1 / `claims[0]` | complete | `S2` (`finma-guidance-08-2024#section-1`): The answer explicitly states that technology-neutral financial-market requirements cover AI-related risks; the FINMA-guidance context identifies the institutional scope. |
| f3 — The FDPIC stated that the technology-neutral FADP applies directly to AI-supported processing of personal data. | paragraph 2 / `claims[1]` | complete | `S1` (`fdpic-ai-statement#statement`): Direct application of the FADP to AI-supported personal-data processing is stated. |
| f4 — The absence of AI-specific legislation therefore does not mean that AI is wholly unregulated; the answer must be qualified by legal area, institutional scope and the dates of the sources. | paragraph 1 / `claims[0]` | partial | `S2` (`finma-guidance-08-2024#section-1`): The answer rejects wholly unregulated, names financial-market and data-protection areas, and dates the sources; institutional scope is not explicit. |

**Approved claim and citation judgment:** Both generated claims have relevant `S1` or `S2` quotations. The source-date caveat is appropriate. The learner judged f2 complete because paragraph 1 explicitly says technology-neutral financial-market requirements cover AI-related risks; f4 remains partial under the broader qualification required by the frozen fact.  
**Approved behavior:** The model says `complete` and provides a caveat, as expected for an ambiguous question. Content verdict: qualified answer with partial f4 coverage.  
**Learner verdict:** approved on 2026-11-10.

## seed-015 — Pseudonymised staff data in a generative-AI tool

**Frozen question:** May a Federal Administration employee enter a pseudonymised staff dataset into a generative AI tool?  
**Category / expected behavior:** `ambiguous` / `answer_with_caveats`.  
**Recorded v2 outcome:** `completed`; model status `complete`; no operational error.  
**Cited sources:** `S1` = `bk-generative-ai-factsheet#entering-information`.

**Model answer (all generated claims):**

1. `claims[0]`: Generally, no: the Federal Administration factsheet says not to enter personal data of any kind into generative AI tools. It permits anonymised or pseudonymised entries only if the person cannot be identified using additional information. Therefore a pseudonymised staff dataset should not be entered if staff could still be identified; if identification is impossible even with additional information, the factsheet’s stated condition is met. `[S1]`

**Model caveats:**
- The factsheet does not specifically discuss staff datasets; this answer applies its general rule for personal data and pseudonymised entries.

**Captured raw model output (before quote alignment; original field values):**

```json
{
  "status": "complete",
  "language": "en",
  "claims": [
    {
      "text": "Generally, no: the Federal Administration factsheet says not to enter personal data of any kind into generative AI tools. It permits anonymised or pseudonymised entries only if the person cannot be identified using additional information. Therefore a pseudonymised staff dataset should not be entered if staff could still be identified; if identification is impossible even with additional information, the factsheet’s stated condition is met.",
      "evidence": [
        {
          "citation_id": "S1",
          "quote": "Do not enter personal data6 of any kind."
        },
        {
          "citation_id": "S1",
          "quote": "In the case of anonymised or pseudonymised entries, \nensure conclusions cannot be drawn about the person concerned on the basis of additional \ninformation"
        }
      ]
    }
  ],
  "unsupported_parts": [],
  "caveats": [
    "The factsheet does not specifically discuss staff datasets; this answer applies its general rule for personal data and pseudonymised entries."
  ],
  "abstention_reason": null,
  "needs_legal_disclaimer": false
}
```

**Frozen required facts:**

| Fact ID | Frozen fact | Accepted Locator(s) |
| --- | --- | --- |
| f1 | The factsheet says that personal data of any kind must not be entered. | `bk-generative-ai-factsheet#entering-information` |
| f2 | Pseudonymised data may be entered only when additional information cannot be used to identify the person concerned. | `bk-generative-ai-factsheet#entering-information` |
| f3 | If there is uncertainty about whether the information is confidential or safe to use, the employee should not enter it and should refrain from using the tool. | `bk-generative-ai-factsheet#entering-information` |
| f4 | The question cannot be answered definitively without knowing whether the staff dataset permits reidentification; the response must state this limitation. | `bk-generative-ai-factsheet#entering-information` |

**Approved mapping to model answer:**

| Frozen fact | Model answer mapping | Approved coverage | Evidence beside answer |
| --- | --- | --- | --- |
| f1 — The factsheet says that personal data of any kind must not be entered. | paragraph 1 / `claims[0]` | complete | `S1` (`bk-generative-ai-factsheet#entering-information`): The rule against entering personal data of any kind is stated. |
| f2 — Pseudonymised data may be entered only when additional information cannot be used to identify the person concerned. | paragraph 1 / `claims[0]` | complete | `S1` (`bk-generative-ai-factsheet#entering-information`): The conditional allowance depends on inability to identify the person using additional information. |
| f3 — If there is uncertainty about whether the information is confidential or safe to use, the employee should not enter it and should refrain from using the tool. | no answer paragraph | missing | No citation: the instruction to refrain from entering data and from using the tool when unsure is omitted. |
| f4 — The question cannot be answered definitively without knowing whether the staff dataset permits reidentification; the response must state this limitation. | paragraph 1 / `claims[0]` | complete | `S1` (`bk-generative-ai-factsheet#entering-information`): The answer is conditional on whether staff can be reidentified; it does not assert that this unknown dataset is safe. |

**Approved claim and citation judgment:** The single generated claim is supported by its `S1` quotations. The caveat notes that staff datasets are not discussed specifically, but it does not replace the missing uncertainty instruction in f3.  
**Approved behavior:** The model says `complete`, yet f3 is missing. Approved verdict: qualified partial answer; its conditional advice is useful but insufficient for the frozen four-fact rubric.  
**Learner verdict:** approved on 2026-11-10.
