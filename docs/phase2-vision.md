# Phase 2 — évaluation CLIP Meknès

## Protocole et intégrité

Galerie séparée du modèle livré, construite avec 123 images d'entraînement. Comparaisons max, moyenne des deux meilleures références distinctes par classe (top2) et prototype normalisé; calibration limitée aux 70 images de validation (50 connues, 20 inconnues). Seuil du gagnant top2: 0,78697; marge: 0,045. Aucun score n'est converti en probabilité.

**Limitation majeure :** une première passe sur les 63 images de test a été exécutée avant le commit de gel complet. Ses résultats existants sont conservés ci-dessous à des fins exploratoires; ils ne constituent pas une évaluation indépendante et ne doivent pas soutenir une généralisation. Aucun nouveau test ne sera lancé. Pour une évaluation indépendante, figer ce code et ces paramètres, puis obtenir un nouveau jeu tenu à l'écart, avec auteurs/groupes inédits, avant toute mesure.

## Validation

| Méthode | Seuil | Marge | Précision des réponses | Couverture connue | Faux positifs inconnus | Macro-F1 huit classes |
|---|---:|---:|---:|---:|---:|---:|
| Maximum par classe | 0,79797 | 0,045 | 100 % | 32 % | 0/20 | 0,478 |
| Moyenne top2 par classe | 0,78697 | 0,045 | 100 % | 34 % | 0/20 | 0,496 |
| Prototype moyen normalisé | 0,90767 | 0,015 | 100 % | 26 % | 0/20 | 0,381 |

Top2 est retenu selon les critères de sélection, mais la couverture visée de 70 % échoue nettement. Les inconnues sont rejetées 20/20 en validation. Ces métriques proviennent de validation uniquement; le candidat demeure expérimental.

## Test exploratoire déjà observé

Les 43 vues connues ont donné 12 réponses; 1/20 inconnues a été accepté. La matrice (lignes vérité, colonnes prédiction; dernière classe = inconnu/abstention):

| vérité \ prédiction | Agdal | Bab El Khemis | Bab Mansour | Bou Inania | Dar Jamaï | Héri es-Souani | Moulay Ismaïl | Qara | Abstention |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Agdal |4|0|0|0|0|0|0|0|2|
| Bab El Khemis |0|3|0|0|0|0|0|0|1|
| Bab Mansour |0|0|0|0|0|0|0|0|6|
| Bou Inania |0|0|0|0|0|0|0|0|6|
| Dar Jamaï |0|0|0|0|0|0|0|0|5|
| Héri es-Souani |0|0|0|0|0|4|0|0|2|
| Moulay Ismaïl |0|0|0|0|0|0|0|0|6|
| Qara |0|0|0|0|0|0|0|1|3|
| Inconnu |0|0|0|0|1|0|0|0|19|

Macro-F1 sur les huit monuments: 0,357. 3/8 monuments ont au moins une bonne identification. Latence mesurée par photo après chargement du modèle: médiane 102,48 ms, p95 124,56 ms, CPU ONNX Runtime, 2 threads intra-op et 1 inter-op; périmètre: inférence et classement, hors décodage/upload.

Les classes petites et les groupes d'auteurs limités rendent les intervalles larges; 0/20 faux positifs aurait encore une borne supérieure unilatérale à 95 % d'environ 13,9 %. Ici le résultat observé est 1/20. Aucune certitude terrain n'est justifiée.

## Exécution et exploitation

Venv: Python 3.13.17, NumPy 2.5.5, ONNX Runtime 1.32.0, pytest 9.2.0. `torchvision` manque et PyPI est inaccessible; la collecte de la suite complète échoue dans `test_lot4_pipeline.py`. Les tests dataset et API passent. `agy` était indisponible; les deux analyses de délégation ont donc été faites localement, sans partage de photos ni vecteurs.

Galerie candidate: `workspace-data/phase2/candidate-8c/vision.json`. FastAPI en mode candidat: `$env:TOURISMO_VISION_CANDIDATE='workspace-data/phase2/candidate-8c/vision.json'; .\.venv\Scripts\python.exe -m uvicorn tourismo.api:app`. Retour au comportement historique: `Remove-Item Env:TOURISMO_VISION_CANDIDATE` puis redémarrer le serveur. Sans cette variable, la galerie et le comportement historiques restent utilisés.
