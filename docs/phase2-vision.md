# Diagnostic CLIP huit monuments — validation seulement

**Aucune image ni aucun score de test n’est lu par ce rapport.** Calcul sur les 123 références train et les 70 validations (50 connues, 20 inconnues). Les vecteurs réutilisés sont en cache hors Git; l’empreinte de ses entrées est dans diagnostics.json. Prétraitement 224×224, normalisation CLIP, cosine; latence embedding sur CPU, ONNX Runtime 2 threads intra-op / 1 inter-op.

## Comparaison et calibration exhaustive

| Méthode | Top-1 brut connu | Couverture globale | Couverture minimale classe | Précision des réponses | FA inconnues | Macro-F1 | Seuil | Marge | Latence médiane/p95 ms | Configurations Pareto |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| max | 82.0% | 36.0% | 16.7% | 100.0% | 0/20 | 0.531 | 0.797975 | 0.041132 | 92.0/107.2 | 103 |
| top2 | 80.0% | 34.0% | 16.7% | 100.0% | 0/20 | 0.496 | 0.786985 | 0.052318 | 92.0/107.2 | 171 |
| top3 | 74.0% | 32.0% | 16.7% | 100.0% | 0/20 | 0.479 | 0.782807 | 0.045767 | 92.0/107.2 | 127 |
| centroid | 76.0% | 26.0% | 0.0% | 100.0% | 0/20 | 0.381 | 0.907680 | 0.013966 | 92.0/107.2 | 145 |

Objectifs : **couverture ≥70 % pour chacune des huit classes**, précision réponses ≥95 % par classe, fausses acceptations inconnues ≤2 %. Aucun candidat ne passe. La couverture minimale par classe est limitée par Bab El Khemis (4 validations) et les classements/marges propres à chaque classe; l’optimisation globale ne peut donc pas être interprétée comme succès 8/8. Le candidat Top-2 reste le meilleur compromis expérimental selon le macro-F1 sous zéro FA, mais ne couvre que 34 % globalement et 16,7 % pour sa classe la moins couverte.

## Métriques par classe — candidat Top-2

| Monument | n validation | groupes validation | réponses | erreurs | abstentions | précision | rappel | F1 | couverture |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| agdal | 6 | 6 | 4 | 0 | 2 | 100.0% | 66.7% | 0.800 | 66.7% |
| bab-el-khemis | 4 | 4 | 4 | 0 | 0 | 100.0% | 100.0% | 1.000 | 100.0% |
| bab-mansour | 6 | 6 | 1 | 0 | 5 | 100.0% | 16.7% | 0.286 | 16.7% |
| bou-inania | 6 | 4 | 1 | 0 | 5 | 100.0% | 16.7% | 0.286 | 16.7% |
| dar-jamai | 11 | 1 | 2 | 0 | 9 | 100.0% | 18.2% | 0.308 | 18.2% |
| heri-es-souani | 6 | 5 | 1 | 0 | 5 | 100.0% | 16.7% | 0.286 | 16.7% |
| moulay-ismail | 6 | 5 | 3 | 0 | 3 | 100.0% | 50.0% | 0.667 | 50.0% |
| qara | 5 | 2 | 1 | 0 | 4 | 100.0% | 20.0% | 0.333 | 20.0% |

Latence mesurée sur validation : prétraitement et appel ONNX après vérification et décodage local de la photo; CPUExecutionProvider, 2 threads intra-op et 1 inter-op. Décodage réseau et upload exclus.

## Top-1 sans abstention — matrice du candidat Top-2

| réel  prédit | agdal | bab-el-khemis | bab-mansour | bou-inania | dar-jamai | heri-es-souani | moulay-ismail | qara | inconnu |
|---|---|---|---|---|---|---|---|---|---|
| agdal | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| bab-el-khemis | 0 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| bab-mansour | 0 | 0 | 5 | 0 | 0 | 0 | 1 | 0 | 0 |
| bou-inania | 0 | 0 | 0 | 5 | 0 | 0 | 1 | 0 | 0 |
| dar-jamai | 0 | 0 | 0 | 2 | 7 | 0 | 2 | 0 | 0 |
| heri-es-souani | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 4 | 0 |
| moulay-ismail | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 0 | 0 |
| qara | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| inconnu | 0 | 2 | 3 | 1 | 3 | 4 | 7 | 0 | 0 |

## Après abstention — matrice du candidat Top-2

| réel  prédit | agdal | bab-el-khemis | bab-mansour | bou-inania | dar-jamai | heri-es-souani | moulay-ismail | qara | inconnu |
|---|---|---|---|---|---|---|---|---|---|
| agdal | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| bab-el-khemis | 0 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| bab-mansour | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 5 |
| bou-inania | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 5 |
| dar-jamai | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 9 |
| heri-es-souani | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 5 |
| moulay-ismail | 0 | 0 | 0 | 0 | 0 | 0 | 3 | 0 | 3 |
| qara | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 4 |
| inconnu | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 20 |

Les exports complets pour chaque méthode, seuil et marge sont dans `workspace-data/phase2/diagnostics/diagnostics.json`; le détail par image (label réel, top-1/top-2 et scores, marge, décision et motif, classements corrects rejetés) est dans `per-image.csv`. La grille a évalué toutes les paires distinctes score/marge observées (5 041 par méthode); le front non dominé est conservé dans le JSON.

## Besoins pour une galerie V2

| Monument | Références train | Groupes train | Validation | Groupes validation | Références additionnelles pour 18 |
|---|---:|---:|---:|---:|---:|
| agdal | 18 | 6 | 6 | 6 | 0 |
| bab-el-khemis | 12 | 9 | 4 | 4 | 6 |
| bab-mansour | 18 | 18 | 6 | 6 | 0 |
| bou-inania | 18 | 6 | 6 | 4 | 0 |
| dar-jamai | 10 | 2 | 11 | 1 | 8 |
| heri-es-souani | 18 | 18 | 6 | 5 | 0 |
| moulay-ismail | 18 | 11 | 6 | 5 | 0 |
| qara | 11 | 6 | 5 | 2 | 7 |

Priorité quantitative : Dar Jamaï (+8 références, seulement 2 groupes train et 1 groupe validation), Qara (+7, 6 groupes train et 2 validation), Bab El Khemis (+6, 9 groupes train). Pour réduire la fuite entre vues, collecter des groupes/auteurs réellement nouveaux et garder chaque série dans une seule partition. Varier vues frontales/obliques, proches/éloignées, intérieurs/extérieurs lorsque pertinents, éclairage et obstructions. Ces catégories sont des recommandations de collecte, pas une annotation déjà mesurée. Dataset figé inchangé; toute collecte V2 séparée devra avoir provenance, licence, empreinte et contrôle de doublons puis accord du responsable dataset.

## Limites et reproductibilité

Le test historique de 63 images a été observé avant gel complet. Il est exploratoire, compromis et exclu de tout choix ou calibration de ce diagnostic. Ne pas le relancer; obtenir un nouveau test tenu à l’écart pour toute évaluation indépendante. Cela ne transforme pas les groupes de validation en échantillon représentatif du terrain.

Parité du endpoint HTTP FastAPI `POST /recognitions` sur les 70 validations : 0 divergence pour Top-2; commande `.\.venv\Scripts\python.exe -m scripts.verify_candidate_parity`. Suite ciblée: 29 tests API, dataset et classement candidat; `pip check` est propre. La suite complète échoue à la collecte de Lot 4 car le paquet Python `onnx` manque; PyPI est inaccessible dans cet environnement. Exécution ciblée : `.\.venv\Scripts\python.exe -m pytest -q tests/test_vision_candidate.py tests/test_app.py tests/test_vision_dataset.py`.

L’empreinte des poids, manifeste, prétraitement, galerie candidate, runtime et scripts ainsi que le commit de gel sont dans `configs/vision-meknes-candidate.lock.json`. La calibration sélectionnée est Top-2; les scores exportés et le cache d’embeddings restent locaux sous `workspace-data/phase2/diagnostics/`.

Commandes : `.\.venv\Scripts\python.exe -m scripts.diagnose_clip_validation` puis `.\.venv\Scripts\python.exe -m scripts.render_phase2_report`. L’analyse ne sélectionne que les lignes train et validation et confirme les effectifs attendus avant calcul. `TOURISMO_VISION_CANDIDATE` active le runtime candidat; supprimer cette variable et redémarrer FastAPI pour retour au mode historique.
