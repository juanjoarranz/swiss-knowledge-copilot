# Build 10: seed-013 cross-language evidence review

Status: Learner review complete. All five facts were confirmed in the first matching winning windows for A and B, including the productivity-tools clause added to fact 4 during review. Search filters: none. This view uses recorded results and does not rerun retrieval.

Input run: `seed-retrieval.build-10.20261012T220652365419Z.json`
Input SHA-256: `50a55d2ef847d24b2a2e454fdeb60cade627cf4794e79a05f9e7f2730c8ccb39`

## Question and expected evidence

What training and support does the City of Geneva commit to providing its staff for responsible use of AI?

Question language: `en`. Expected Locator: `geneva-ai-charter#formation-accompagnement-6`.
Available Source Unit languages for this document: `['fr']`.

## Required facts

1. Staff need skills to understand, use, manage and supervise AI systems.
2. The City commits to a training and support programme for informed and responsible use.
3. Ethics training covers fairness, inclusion and non-discrimination, together with identifying and reducing algorithmic bias.
4. Continuous technical and legal training will be provided, including proper use of AI-enabled individual productivity tools.
5. Staff will receive resources such as knowledge bases, practical guides, detailed tutorials and explanatory videos.

## Strategy A: first matching reranked unit

Rank: **1**. Source language: `fr`. Scored windows: 1.

Retrieval Unit: `geneva-ai-charter.fr#formation-accompagnement-6|a:whole:v1:0000`.
Source-character range: `0:2072`.

**Winning scoring window**

```text
6 Formation et accompagnement des collaborateurs et collaboratrices

L’adoption de l’IA par la Ville de Genève nécessite que les collaborateurs et collaboratrices disposent des
compétences requises pour comprendre, utiliser, gérer et superviser les systèmes IA. La Ville s’engage à
proposer un programme de formation et d’accompagnement pour assurer une utilisation éclairée et
responsable de ces technologies.

La sensibilisation à l’éthique de l’IA est un axe essentiel. Les collaborateurs et collaboratrices seront
formées aux principes d'équité, d'inclusion et de non-discrimination, et apprendront à identifier les biais
algorithmiques et à en minimiser l'impact. Cette sensibilisation garantit que l’IA est utilisée en respectant les
valeurs de la Ville.

La formation continue sur les aspects techniques et juridiques de l'IA sera assurée pour les collaborateurs et
collaboratrices impliquées dans ces projets. Ce programme couvrira notamment la bonne utilisation des outils
de productivité individuelle utilisant l’IA.

La Ville mettra également à leur disposition un ensemble de ressources adaptées pour les aider à intégrer
l'IA de manière efficace et responsable dans leurs pratiques professionnelles. Ces ressources incluront des
bases de connaissances, des guides pratiques, des tu  toriels détaillés, des vidéos explicatives, etc.

La Ville encourage une        afin de renforcer les synergies autour de l’IA. Les équipes partagent leurs expériences
et bonnes pratiques pour optimiser l’usage de l’IA, et un réseau de référentes et référents IA est instauré pour
partager les expériences et les connaissances, et ainsi assurer une cohérence dans l'adoption de cette
technologie dans toute l’administration municipale.

Enfin, la responsabilisation et participation des collaborateurs et collaboratrices est encouragée. Chaque
membre impliqué dans un projet IA est invité à superviser les systèmes, à fournir des retours réguliers sur leurs
performances et à proposer des améliorations pour s'assurer que les objectifs éthiques et opérationnels sont
atteints.
```

## Strategy B: first matching reranked unit

Rank: **1**. Source language: `fr`. Scored windows: 1.

Retrieval Unit: `geneva-ai-charter.fr#formation-accompagnement-6|b:c1500:o200:v1:0000`.
Source-character range: `0:1500`.

**Winning scoring window**

```text
6 Formation et accompagnement des collaborateurs et collaboratrices

L’adoption de l’IA par la Ville de Genève nécessite que les collaborateurs et collaboratrices disposent des
compétences requises pour comprendre, utiliser, gérer et superviser les systèmes IA. La Ville s’engage à
proposer un programme de formation et d’accompagnement pour assurer une utilisation éclairée et
responsable de ces technologies.

La sensibilisation à l’éthique de l’IA est un axe essentiel. Les collaborateurs et collaboratrices seront
formées aux principes d'équité, d'inclusion et de non-discrimination, et apprendront à identifier les biais
algorithmiques et à en minimiser l'impact. Cette sensibilisation garantit que l’IA est utilisée en respectant les
valeurs de la Ville.

La formation continue sur les aspects techniques et juridiques de l'IA sera assurée pour les collaborateurs et
collaboratrices impliquées dans ces projets. Ce programme couvrira notamment la bonne utilisation des outils
de productivité individuelle utilisant l’IA.

La Ville mettra également à leur disposition un ensemble de ressources adaptées pour les aider à intégrer
l'IA de manière efficace et responsable dans leurs pratiques professionnelles. Ces ressources incluront des
bases de connaissances, des guides pratiques, des tu  toriels détaillés, des vidéos explicatives, etc.

La Ville encourage une        afin de renforcer les synergies autour de l’IA. Les équipes partagent leurs expériences
et bonnes pratiques pour optimiser l
```

## Learner review

Match each required English fact to a supporting French quotation. Compare whether that quotation is present in the first matching winning window for both strategies.

| Required fact | Supporting French quotation | In A winning window? | In B winning window? |
| --- | --- | --- | --- |
| 1 | "disposent des compétences requises pour comprendre, utiliser, gérer et superviser les systèmes IA" | Yes | Yes |
| 2 | "La Ville s’engage à proposer un programme de formation et d’accompagnement pour assurer une utilisation éclairée et responsable de ces technologies." | Yes | Yes |
| 3 | "formées aux principes d'équité, d'inclusion et de non-discrimination, et apprendront à identifier les biais algorithmiques et à en minimiser l'impact" | Yes | Yes |
| 4 | "La formation continue sur les aspects techniques et juridiques de l'IA sera assurée" and "Ce programme couvrira notamment la bonne utilisation des outils de productivité individuelle utilisant l’IA." | Yes | Yes |
| 5 | "Ces ressources incluront des bases de connaissances, des guides pratiques, des tu  toriels détaillés, des vidéos explicatives, etc." | Yes | Yes |

### Review conclusion

The learner confirmed that both winning windows contain quotations supporting all five English required facts. They also correctly identified that an English-only pre-retrieval filter would exclude this French-only source. This case demonstrates successful cross-language retrieval and reviewed supporting text for one question; it does not establish general multilingual quality or generated-answer correctness.

Then explain what would happen to the expected source if an English-only metadata filter were applied before retrieval. A question language does not automatically determine the source language.

Later generation should answer in the question language while preserving the cited source language and provenance. This experiment has not generated an answer. This one case cannot establish general cross-language quality.
