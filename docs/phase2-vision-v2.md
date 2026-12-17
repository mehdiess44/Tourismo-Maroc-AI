# Phase 2 CLIP V2 — Ridge et fusion sous contraintes

## Résumé des résultats

Les expériences utilisent les embeddings CLIP V1 compatibles (512 dimensions), les 123 exemples stricts train et les 70 validations (50 connues, 20 inconnues). Aucun poids ONNX n’a été modifié. Aucun nouvel entraînement de l’encodeur n’a été réalisé. Les 63 photos de test historiques ne sont ni relues ni scorées par cette mission.

| Candidat | Top-1 brut validation | Couverture après abstention | Couverture min. classe | Précision réponses | FA inconnues | Erreurs connues acceptées | Macro-F1 | Latence HTTP médiane / p95 (ms) | Taille config |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| V1 Top-2 | 80.0% | 34.0% | 16.7% | 100.0% | 0/20 | 0 | 0.496 | 107.4 / 122.9 | 1.34 MB |
| V2 Ridge strict | 86.0% | 38.0% | 0.0% | 100.0% | 0/20 | 0 | 0.529 | — | — |
| V2 Ridge + augmentations | 82.0% | 56.0% | 16.7% | 100.0% | 0/20 | 0 | 0.713 | — | — |
| V2 Ridge + prétraitement contain | 82.0% | 42.0% | 16.7% | 100.0% | 0/20 | 0 | 0.584 | — | — |
| **V2 fusion Ridge/CLIP (w=0.75)** | 82.0% | **62.0%** | **33.3%** | 100.0% | 0/20 | 0 | 0.768 | 111.1 / 127.6 | 1.43 MB |

### Courbe précision-couverture (validation)

![Frontière précision-couverture V1/V2](phase2-v2-precision-couverture.svg)

Le candidat final est la fusion à poids fixe **75% Ridge / 25% similarité CLIP**, scores standardisés par requête, puis trois gardes simples : seuil de score fusionné, marge et similarité maximale aux références V1 de la classe. Les scores ne sont pas des probabilités. Le Top-1 brut fusionné est 82% (41/50); les réponses acceptées couvrent 31/50 connues, sans erreur connue ni acceptation inconnue sur cette validation.

**Les objectifs ne sont pas atteints** : couverture demandée ≥70 % par classe; le minimum mesuré est 33.3% (heri-es-souani). La précision mesurée des réponses est 100.0%, 0/20 inconnues acceptées. Ces proportions sont des résultats de validation et ne prouvent aucune généralisation. La petite taille des classes et les groupes limités rendent les estimations fragiles.

## Sélection Ridge et validation croisée groupée

Ridge multiclasse NumPy sur embeddings L2-normalisés, cibles one-hot, pondération équilibrée par classe, centrage non pénalisé pour le biais et régularisation L2. Résolution via `numpy.linalg.solve` (aucune inversion explicite). Graine fixe 20261217, groupes complets assignés à 5 plis; augmentations dérivées gardent le groupe de l’original.

| alpha | Strict CV macro-F1 | Strict CV exactitude | Augmenté CV macro-F1 | Augmenté CV exactitude |
|---:|---:|---:|---:|---:|
| 0.01 | 0.765 | 0.797 | 0.789 | 0.826 |
| 0.1 | 0.771 | 0.805 | 0.780 | 0.816 |
| 1.0 | 0.748 | 0.780 | 0.762 | 0.797 |
| 10.0 | 0.665 | 0.699 | 0.679 | 0.711 |
| 100.0 | 0.614 | 0.659 | 0.594 | 0.650 |

Alpha retenu: 0.1 pour Ridge strict et 0.01 pour Ridge augmenté (macro-F1 moyen CV maximal). La fusion n’a pas d’hyperparamètre appris; poids 0.75 sélectionné dans la petite grille fixe 0,25/0,50/0,75 sur validation. Seuils fusion: score 2.007654, marge 0.117121, cosinus CLIP 0.797975. Balayage des seuils par chaque valeur observée score/marge/similarité : 357,911 combinaisons par poids; front de Pareto retenu: 39 configurations.

Plis rééquilibrés et disjoints par auteur/groupe : 12 groupes / 25 images, 10 groupes / 24 images, 10 groupes / 26 images, 12 groupes / 24 images, 12 groupes / 24 images. Les images dérivées gardent le pli de leur source.
## Métriques par monument — V2 fusion après abstention

| Monument | n | Groupes val. | Réponses | Erreurs | Abstentions | Précision | Rappel | F1 | Couverture |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| agdal | 6 | 6 | 4 | 0 | 2 | 100.0% | 66.7% | 0.800 | 66.7% |
| bab-el-khemis | 4 | 4 | 4 | 0 | 0 | 100.0% | 100.0% | 1.000 | 100.0% |
| bab-mansour | 6 | 6 | 3 | 0 | 3 | 100.0% | 50.0% | 0.667 | 50.0% |
| bou-inania | 6 | 4 | 6 | 0 | 0 | 100.0% | 100.0% | 1.000 | 100.0% |
| dar-jamai | 11 | 1 | 5 | 0 | 6 | 100.0% | 45.5% | 0.625 | 45.5% |
| heri-es-souani | 6 | 5 | 2 | 0 | 4 | 100.0% | 33.3% | 0.500 | 33.3% |
| moulay-ismail | 6 | 5 | 4 | 0 | 2 | 100.0% | 66.7% | 0.800 | 66.7% |
| qara | 5 | 2 | 3 | 0 | 2 | 100.0% | 60.0% | 0.750 | 60.0% |

### Exemples de démonstration (validation seulement)

Chaque identifiant ci-dessous est une photo de validation reconnue correctement par le candidat, sans substitution manuelle. Les exemples sont des illustrations du jeu de validation, pas des données de test indépendant.

| Monument | Identifiant de photo |
|---|---|
| agdal | commons-110086942 |
| bab-el-khemis | commons-112454091 |
| bab-mansour | commons-2995084 |
| bou-inania | commons-167299833 |
| dar-jamai | commons-92883431 |
| heri-es-souani | commons-167299602 |
| moulay-ismail | commons-27811562 |
| qara | commons-82675919 |

## Matrices V2 fusion

### Top-1 brut, sans abstention

| réel  prédit | agdal | bab-el-khemis | bab-mansour | bou-inania | dar-jamai | heri-es-souani | moulay-ismail | qara | inconnu |
|---|---|---|---|---|---|---|---|---|---|
| agdal | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| bab-el-khemis | 0 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| bab-mansour | 0 | 0 | 5 | 0 | 0 | 0 | 1 | 0 | 0 |
| bou-inania | 0 | 0 | 0 | 6 | 0 | 0 | 0 | 0 | 0 |
| dar-jamai | 0 | 0 | 0 | 1 | 9 | 0 | 1 | 0 | 0 |
| heri-es-souani | 0 | 0 | 0 | 0 | 0 | 3 | 0 | 3 | 0 |
| moulay-ismail | 0 | 0 | 1 | 1 | 0 | 0 | 4 | 0 | 0 |
| qara | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 4 | 0 |
| inconnu | 0 | 1 | 6 | 3 | 3 | 5 | 2 | 0 | 0 |

### Après abstention

| réel  prédit | agdal | bab-el-khemis | bab-mansour | bou-inania | dar-jamai | heri-es-souani | moulay-ismail | qara | inconnu |
|---|---|---|---|---|---|---|---|---|---|
| agdal | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| bab-el-khemis | 0 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| bab-mansour | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 3 |
| bou-inania | 0 | 0 | 0 | 6 | 0 | 0 | 0 | 0 | 0 |
| dar-jamai | 0 | 0 | 0 | 0 | 5 | 0 | 0 | 0 | 6 |
| heri-es-souani | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 4 |
| moulay-ismail | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 0 | 2 |
| qara | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 | 2 |
| inconnu | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 20 |

## Données et besoins V2

| Monument | Références train | Groupes train | Références validation | Groupes validation | Déficit vers 18 strictes |
|---|---:|---:|---:|---:|---:|
| agdal | 18 | 6 | 6 | 6 | 0 |
| bab-el-khemis | 12 | 9 | 4 | 4 | 6 |
| bab-mansour | 18 | 18 | 6 | 6 | 0 |
| bou-inania | 18 | 6 | 6 | 4 | 0 |
| dar-jamai | 10 | 2 | 11 | 1 | 8 |
| heri-es-souani | 18 | 18 | 6 | 5 | 0 |
| moulay-ismail | 18 | 11 | 6 | 5 | 0 |
| qara | 11 | 6 | 5 | 2 | 7 |

Déficits de références : Dar Jamaï +8, Qara +7, Bab El Khemis +6. Dar Jamaï n’a que 2 groupes d’entraînement et 1 groupe de validation. Les groupes faibles et la confusion brute entre Dar Jamaï, Bou Inania et Moulay Ismaïl justifient de collecter des vues multi-angles et intérieurs/extérieurs adaptés, dans de nouveaux groupes d’auteurs; ces types de vues sont une proposition, pas des annotations mesurées.

### Réserve

L’audit confirme 93 entrées et catégories conformes au manifeste (Bab Mansour 13, Bou Inania 4, Moulay Ismaïl 5, Héri es-Souani 27, Agdal 6, inconnues 38). L’archive ZIP passe CRC et les 93 SHA-256 correspondent aux entrées du manifeste. Après contrôle des groupes, sources normalisées et empreintes exactes contre les partitions strictes, seules 2 images Bab Mansour et 3 inconnues semblent disjointes; les autres candidates recoupent les partitions strictes. Aucune autorisation du responsable du dataset n’est présente : **aucune image de réserve n’a été utilisée**, aucun manifeste V2 n’a été créé. Les 5 candidates apparentes nécessitent encore revue d’auteur, doublons perceptuels et approbation avant toute utilisation.

## Latence, intégration et reproduction

Mesure HTTP après échauffement, 70 requêtes locales, une requête d’échauffement exclue, même PC et même endpoint : V1 médiane/p95 107.44/122.90 ms; V2 fusion 111.11/127.58 ms. V2 reste proche en médiane, avec p95 plus élevée; CPU ONNX Runtime, 2 threads intra-op et 1 inter-op.

Artefact V2 sérialisé JSON (pas de pickle) : `configs/vision-meknes-ridge-v2.json`; empreintes dans `configs/vision-meknes-ridge-v2.lock.json`. Activation : `$env:TOURISMO_VISION_CANDIDATE=configs/vision-meknes-ridge-v2.json; .\.venv\Scripts\python.exe -m uvicorn tourismo.api:app`. Retour V1 : `Remove-Item Env:TOURISMO_VISION_CANDIDATE` et redémarrer.

Reproduction locale : `.\.venv\Scripts\python.exe -m scripts.ridge_clip_v2`; `.\.venv\Scripts\python.exe -m scripts.ridge_clip_v2_augment`; `.\.venv\Scripts\python.exe -m scripts.ridge_clip_v2_contain`; `.\.venv\Scripts\python.exe -m scripts.ridge_clip_v2_fusion`; `.\.venv\Scripts\python.exe -m scripts.build_ridge_v2_config`; puis `.\.venv\Scripts\python.exe -m scripts.verify_candidate_parity --method fusion --candidate configs/vision-meknes-ridge-v2.json`. Après le commit du code final, recalculer le lock avec `.\.venv\Scripts\python.exe -m scripts.freeze_ridge_v2`. Les artefacts intermédiaires, résultats par image et caches sont sous `workspace-data/phase2/v2/` et exclus de Git.

## Test, limites et garde-fous

Parité du chemin HTTP V2 : 70 validations, 0 divergence. Tests ciblés, dataset et API : 32 réussis; `pip check` propre. Environnement : Python 3.13.17, NumPy 2.5.5, Pillow 12.3.0, ONNX Runtime 1.32.0. La suite complète reste non collectable car `onnx` manque et PyPI est inaccessible; aucune dépendance n’est ajoutée et le blocage n’est pas contourné. Le test V1 historique a été exposé dans une passe antérieure au gel : il n’a pas été relu ni scoré ici. Aucun résultat indépendant n’est revendiqué. Un nouveau jeu de test par groupes/auteurs inédits, gelé avant toute évaluation, est requis.

Poids ONNX livrés inchangés. Pas de nouveau modèle téléchargé, pas de fine-tuning d’encodeur, pas de dépendance ajoutée, pas de modification du manifeste/dataset ni du frontend. Le runtime historique reste le défaut; seule la variable candidate change la configuration.
