# Données, entraînement et validation

## Classes et partitions

Les identifiants de classes sont `agdal`, `bab-el-khemis`, `bab-mansour`, `bou-inania`, `dar-jamai`, `heri-es-souani`, `moulay-ismail` et `qara`. Ils correspondent aux huit fiches monument de [`data/catalog.json`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/data/catalog.json). Les quatre familles artisanales du catalogue ne sont pas des classes de la reconnaissance V3.

Le [manifeste strict](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/data/vision-final/manifest.json) contient **256 entrées** : 123 d'entraînement, 70 de validation et 63 de test. Les 70 entrées de validation comprennent 50 monuments connus et 20 photos hors catalogue ; le test scellé en comprend 43 connues et 20 inconnues. Le [manifeste de formation Phase 2c](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/data/vision-final/phase2c-training-manifest.json) préserve ces 70 et 63 entrées, et porte l'entraînement à **162** références par ajout de 39 photos de réserve. L'archive de livraison restaure **256 JPEG stricts et 93 JPEG de réserve**, soit 349 fichiers ; tous les JPEG de réserve ne deviennent donc pas des références V3.

Chaque ligne du manifeste associe au fichier un identifiant, une classe ou une valeur nulle pour l'inconnu, un groupe, une partition, une empreinte SHA-256, un auteur, une licence, une source et d'éventuelles transformations. Le [fichier d'attribution](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/data/vision-final/attribution.csv) sert aux crédits de chaque image. Voir [sources et licences](dataset-sources.md).

## Préparer les vecteurs et entraîner Ridge

[`scripts/phase2c.py`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/scripts/phase2c.py) vérifie l'empreinte de chaque JPEG avant de produire ses embeddings. Il met les vecteurs en cache avec une clé qui inclut modèle, prétraitement, transformations, versions de bibliothèques et code. L'expérience finale utilise des vues augmentées des photos d'entraînement pour ajuster Ridge, tandis que la galerie CLIP conserve **une référence issue de la vue originale par photo d'entraînement**. L'inférence V3 utilise une seule vue.

Le script compare des valeurs de régularisation par validation croisée en **cinq plis séparés par groupes**, puis entraîne le classifieur choisi sur l'ensemble d'entraînement. Il teste des poids de fusion et calibre les seuils sur la seule partition de validation. La [configuration figée V3](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/configs/vision-meknes-final.json) enregistre les coefficients, la galerie et les seuils. Le [verrou](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/configs/vision-meknes-final.lock.json) lie cette configuration au manifeste, aux poids ONNX et au code du runtime.

La séparation par `group` vise à éviter qu'une série de prises de vue apparentées traverse les partitions. [`scripts/compare_vision.py`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/scripts/compare_vision.py) contrôle notamment les groupes, les empreintes, les sources et la séparation avec le manifeste pilote. Ce contrôle réduit un risque de fuite par duplicat ou provenance commune ; il n'exclut pas toute similarité visuelle non identique.

## Ce que mesure chaque étape

| Étape | Données utilisées | Ce qu'elle établit |
| --- | --- | --- |
| Entraînement | 162 références V3 et leurs vues d'apprentissage | Ajustement des coefficients Ridge et construction de la galerie. |
| Validation | 50 connues et 20 inconnues | Choix du poids et des seuils, puis résultats sur **ce même ensemble**. |
| Rejeu HTTP | Les 70 entrées de validation et une référence de décisions figée | Parité du serveur avec cette référence ; pas une nouvelle preuve de généralisation. |
| Test indépendant | Partition `test` scellée, 43 connues et 20 inconnues | Évaluation future avec le candidat final figé ; le [verrou V3](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/configs/vision-meknes-final.lock.json) indique `test_partition_scored: false`. |

La validation rapporte **35 identifications correctes sur 50 connues** et **20 rejets sur 20 inconnues**. Dans cette matrice, 35 décisions connues sont acceptées et correctes, 15 connues sont abstinentes et aucune inconnue n'est acceptée. La *couverture correcte des connues* vaut `35/50 = 70 %` ; son minimum par classe est `3/6 = 50 %` pour Héri es-Souani. La *précision des décisions acceptées* sur ce jeu vaut `35/35` et le *rejet des inconnues* `20/20`. Ces dénominateurs décrivent seulement la validation qui a servi à choisir les seuils. Ils ne permettent pas de chiffrer la généralisation à des photographies nouvelles. Voir les [résultats et limites](resultats.md).

## Versions du moteur

La configuration historique `artifacts/vision.json` utilise CLIP seul. La [configuration V2](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/configs/vision-meknes-ridge-v2.json) et V3 utilisent Ridge et CLIP, mais leurs références et seuils sont distincts. Le choix actif vient de `TOURISMO_VISION_CANDIDATE`. La [démonstration](demo-photos.md) décrit le retour contrôlé en V2. Les scripts d'expérimentation conservent d'autres variantes ; leur présence dans `scripts/` ne les rend pas actives dans l'API publique.
