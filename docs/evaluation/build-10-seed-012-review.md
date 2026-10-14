# Build 10: seed-012 evidence review

Status: Learner review complete. The learner confirmed supporting quotations for facts 1-3, confirmed the fact-4 clause in the complete Geneva Source Unit after agent follow-up, and concluded that the two winning windows are insufficient. This view does not modify annotations or rerun retrieval.

Input run: `seed-retrieval.build-10.20261012T220652365419Z.json`
Input SHA-256: `50a55d2ef847d24b2a2e454fdeb60cade627cf4794e79a05f9e7f2730c8ccb39`

## Question and required facts

Strategy: A. Search filters: none. Source quotations remain in their original language.

Comment la fiche de la Chancellerie fédérale et la Charte IA de la Ville de Genève encadrent-elles la responsabilité humaine lorsqu’une décision repose sur l’IA ?

1. La personne qui utilise les résultats reste responsable de leur utilisation et ne peut pas déléguer cette responsabilité à l’outil d’IA générative.
2. Elle doit pouvoir justifier à tout moment une décision prise sur la base de ces résultats.
3. Les personnes concernées ont le droit d’être informées lorsqu’une décision repose exclusivement sur un traitement automatisé et produit des effets juridiques ou les affecte significativement.
4. La Charte de Genève interdit qu’un système d’IA prenne, sans intervention humaine, une décision automatisée affectant significativement les droits ou les conditions des citoyennes et citoyens.

## Expected Locator positions

| Expected Locator | BM25 | Vector | RRF | Reranked |
| --- | --- | --- | --- | --- |
| `bk-generative-ai-factsheet#using-results` | 9 | 15 | 11 | 16 |
| `geneva-ai-charter#domaines-application-3` | 5 | 4 | 5 | 3 |

## Reranked top five

| Rank | Locator | Language | Score |
| --- | --- | --- | --- |
| 1 | `geneva-ai-charter#principes-2` | fr | 6.680439 |
| 2 | `geneva-ai-charter#about` | fr | 3.532376 |
| 3 | `geneva-ai-charter#domaines-application-3` | fr | 3.279799 |
| 4 | `geneva-ai-charter#protection-donnees-cybersecurite-4` | fr | 2.611645 |
| 5 | `geneva-ai-charter#documents-reference-7` | fr | 2.281647 |

## Expected sources: winning window versus complete Source Unit

Compare the winning text with the full Source Unit. A Locator match does not guarantee that every required fact remains in the winning window.

### bk-generative-ai-factsheet#using-results

Reranked position: **16**. Windows scored: 1.

Source Unit: `bk-generative-ai-factsheet.fr#using-results`. Winning source-character range: `0:1435`.

**Winning scoring window**

```text
➔ Attention lors de l’utilisation et de la réutilisation des résultats!  
La qualité fournie par les outils d’IA générative est très variable. Dans tous les cas, gardez un esprit 
critique et vérifiez systématiquement l’exactitude et l’exhaustivité des résultats fournis par ces outils. 
N’hésitez pas à les comparer avec ceux provenant d’autres sources. Vous avez la responsabilité de 
l’utilisation des résultats obtenus: vous ne pouvez en aucun cas la déléguer à l’outil d’IA générative.  
Vous devez à tout moment pouvoir justifier une décision que vous avez prise sur la base des 
résultats obtenus à partir d’un outil d’IA générative. En particulier, les personnes concernées ont le 
droit d’être informées de toute décision prise exclusivement sur la base d’un traitement de données 
personnelles automatisé et qui a des effets juridiques pour elles ou les affecte de manière significative 
(décision individuelle automatisée)8. 
Le cas échéant, signalez clairement que vous faites usage d’outils d’IA. Respectez les consignes d’utilisation de l’IA générative choisie, celles-ci contenant généralement des indications sur la réutilisation 
des contenus (droits d’auteur).

8  art. 21 LPD (RS 235.1). Voir sur la notion de «décision individuelle automatisée» ainsi que sur les autres droits de la personne concernée par 
une décision individuelle automatisée la FAQ de l’OFJ sur la révision totale de la LPD (ch. 6.2.1 et 6.2.2).
```

**Complete Source Unit**

```text
➔ Attention lors de l’utilisation et de la réutilisation des résultats!  
La qualité fournie par les outils d’IA générative est très variable. Dans tous les cas, gardez un esprit 
critique et vérifiez systématiquement l’exactitude et l’exhaustivité des résultats fournis par ces outils. 
N’hésitez pas à les comparer avec ceux provenant d’autres sources. Vous avez la responsabilité de 
l’utilisation des résultats obtenus: vous ne pouvez en aucun cas la déléguer à l’outil d’IA générative.  
Vous devez à tout moment pouvoir justifier une décision que vous avez prise sur la base des 
résultats obtenus à partir d’un outil d’IA générative. En particulier, les personnes concernées ont le 
droit d’être informées de toute décision prise exclusivement sur la base d’un traitement de données 
personnelles automatisé et qui a des effets juridiques pour elles ou les affecte de manière significative 
(décision individuelle automatisée)8. 
Le cas échéant, signalez clairement que vous faites usage d’outils d’IA. Respectez les consignes d’utilisation de l’IA générative choisie, celles-ci contenant généralement des indications sur la réutilisation 
des contenus (droits d’auteur).

8  art. 21 LPD (RS 235.1). Voir sur la notion de «décision individuelle automatisée» ainsi que sur les autres droits de la personne concernée par 
une décision individuelle automatisée la FAQ de l’OFJ sur la révision totale de la LPD (ch. 6.2.1 et 6.2.2).
```

### geneva-ai-charter#domaines-application-3

Reranked position: **3**. Windows scored: 2.

Source Unit: `geneva-ai-charter.fr#domaines-application-3`. Winning source-character range: `0:2017`.

**Winning scoring window**

```text
3 Domaines d'application de l'intelligence artificielle

La Ville de Genève reconnaît le potentiel de l'IA pour améliorer les services publics, optimiser les processus
internes et encourager l'innovation. L’IA sera utilisée dans des domaines spécifiques où elle apporte une réelle
valeur ajoutée, tout en respectant les principes d'éthique et de sécurité définis dans cette charte.

Les domaines identifiés incluent, de manière non exhaustive :

–  Automatisation des tâches administratives : l’IA peut automatiser des tâches répétitives et de faible
valeur ajoutée pour libérer du temps aux collaborateurs et collaboratrices, améliorant ainsi l'efficacité des
processus internes.

–  Aide à la prise de décision : en analysant des données complexes, l’IA peut offrir des outils d’aide à la
décision dans des domaines comme la gestion des infrastructures ou la planification urbaine, tout en
restant sous supervision humaine.

–  Création de contenus numériques : l’IA permet de générer des contenus comme des résumés, des
rapports ou des informations multilingues pour améliorer la communication avec les citoyennes et
citoyens.

–  Analyse prédictive et la gestion des infrastructures : en analysant les données en temps réel, l'IA
aide à anticiper les besoins, optimiser les ressources et maintenir les infrastructures publiques.

–  Sécurité publique et la cybersécurité : l'IA contribue à sécuriser les systèmes informatiques municipaux
en détectant rapidement les menaces potentielles.

–  Interactions avec les citoyennes et citoyens : l'IA facilite l’accès aux services publics grâce à des
chatbots et assistants virtuels pour répondre aux demandes fréquentes ou guider les démarches.

La Ville impose des limitations strictes à l’utilisation de l’IA dans les domaines suivants :

–  Surveillance individuelle : toute forme de surveillance intrusive ou de suivi individuel est interdite, sauf
dans des cas exceptionnels prévus par la législation.

–  Utilisation des données biométriques : l’utilisation de l’
```

**Complete Source Unit**

```text
3 Domaines d'application de l'intelligence artificielle

La Ville de Genève reconnaît le potentiel de l'IA pour améliorer les services publics, optimiser les processus
internes et encourager l'innovation. L’IA sera utilisée dans des domaines spécifiques où elle apporte une réelle
valeur ajoutée, tout en respectant les principes d'éthique et de sécurité définis dans cette charte.

Les domaines identifiés incluent, de manière non exhaustive :

–  Automatisation des tâches administratives : l’IA peut automatiser des tâches répétitives et de faible
valeur ajoutée pour libérer du temps aux collaborateurs et collaboratrices, améliorant ainsi l'efficacité des
processus internes.

–  Aide à la prise de décision : en analysant des données complexes, l’IA peut offrir des outils d’aide à la
décision dans des domaines comme la gestion des infrastructures ou la planification urbaine, tout en
restant sous supervision humaine.

–  Création de contenus numériques : l’IA permet de générer des contenus comme des résumés, des
rapports ou des informations multilingues pour améliorer la communication avec les citoyennes et
citoyens.

–  Analyse prédictive et la gestion des infrastructures : en analysant les données en temps réel, l'IA
aide à anticiper les besoins, optimiser les ressources et maintenir les infrastructures publiques.

–  Sécurité publique et la cybersécurité : l'IA contribue à sécuriser les systèmes informatiques municipaux
en détectant rapidement les menaces potentielles.

–  Interactions avec les citoyennes et citoyens : l'IA facilite l’accès aux services publics grâce à des
chatbots et assistants virtuels pour répondre aux demandes fréquentes ou guider les démarches.

La Ville impose des limitations strictes à l’utilisation de l’IA dans les domaines suivants :

–  Surveillance individuelle : toute forme de surveillance intrusive ou de suivi individuel est interdite, sauf
dans des cas exceptionnels prévus par la législation.

–  Utilisation des données biométriques : l’utilisation de l’IA pour des technologies de reconnaissance
biométrique, notamment faciale, dans l’espace public est interdite, sauf dans des cas exceptionnels
prévus par la législation.

–  Décisions entièrement automatisées : les systèmes IA ne peuvent pas prendre de décisions
automatisées affectant de manière significative les droits ou conditions des citoyennes et citoyens sans
intervention humaine (principe « Human-in-the-loop »).

–  Scoring social : la mise en place de systèmes de notation ou de classement social est strictement
prohibée, car elle va à l'encontre du principe directeur sur l’éthique.
```

## Learner review

For each of the four required facts, identify a supporting quotation and its Locator. State whether it appears in the winning window or only elsewhere in the Source Unit.

| Required fact | Supporting quotation | Locator | In winning window? | In reranked top five? |
| --- | --- | --- | --- | --- |
| 1 | "Vous avez la responsabilité de l’utilisation des résultats obtenus: vous ne pouvez en aucun cas la déléguer à l’outil d’IA générative." | `bk-generative-ai-factsheet#using-results` | Yes; confirmed by learner | No; rank 16 |
| 2 | "Vous devez à tout moment pouvoir justifier une décision que vous avez prise sur la base des résultats obtenus à partir d’un outil d’IA générative." | `bk-generative-ai-factsheet#using-results` | Yes; confirmed by learner | No; rank 16 |
| 3 | "les personnes concernées ont le droit d’être informées de toute décision prise exclusivement sur la base d’un traitement de données personnelles automatisé et qui a des effets juridiques pour elles ou les affecte de manière significative" | `bk-generative-ai-factsheet#using-results` | Yes; confirmed by learner | No; rank 16 |
| 4 | "les systèmes IA ne peuvent pas prendre de décisions automatisées affectant de manière significative les droits ou conditions des citoyennes et citoyens sans intervention humaine" | `geneva-ai-charter#domaines-application-3` | No; learner confirmed this clause later in the complete Source Unit after agent follow-up | Locator at rank 3; supporting clause absent from its winning window |

### Findings

The learner correctly concluded that the two expected winning windows cannot substantiate all four required facts. Facts 1-3 occur in the Chancellery window, but its candidate is below the top-five cutoff. Fact 4 occurs under "Décisions entièrement automatisées" in the complete Geneva Source Unit, beyond the winning window's source-character range `0:2017`.

These are separate limitations: ranking excludes one expected source from the top five, and maximum-window selection does not retain the supporting clause for the other source in its best window. The stored candidate still contains its complete Retrieval Unit text; it would be incorrect to claim that the pipeline permanently discarded the clause. Build 11 must explicitly decide which source text is supplied within the context budget. No generation behavior or final retrieval configuration has been selected by this review.

Questions: Is the missing Locator absent from retrieval, or below the top-five cutoff? Does the Geneva winning window include the specific prohibition on automated decisions affecting citizens? Could these two expected winning windows alone support all required facts?

Do not infer Corpus-wide absence from a top-five miss. This review concerns recorded candidate positions and supporting text, not answer generation.
