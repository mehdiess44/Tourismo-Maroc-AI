# Soutenance — CLIP Meknès (synthèse)

**Candidat CPU expérimental, non prêt à généraliser.** Huit monuments, galerie de 123 exemples d'entraînement. Comparaison de max, top2 et prototype, réglage sur 70 validations (50 monuments, 20 inconnues). Le top2 est retenu car il évite les acceptations inconnues en validation, mais sa couverture connue n'est que 34 % et manque la cible de 70 %.

Une passe test de 63 images a malheureusement été lancée avant le gel complet. Conservée comme exploration, elle donne 12 réponses sur 43 connues, 1 fausse acceptation sur 20 inconnues et au moins une identification correcte pour 3 des 8 sites. Cette mesure n'est pas indépendante; elle ne démontre pas la généralisation. Une future évaluation exige un nouveau test par groupes/auteurs inédits, après gel préalable du code et de la configuration.

Latence CPU observée: médiane 102 ms, p95 125 ms par photo (2 threads intra-op). Runtime FastAPI optionnel via `artifacts/vision-candidate.json`; retrait de ce fichier pour revenir au modèle habituel. Aucun poids de production remplacé.
