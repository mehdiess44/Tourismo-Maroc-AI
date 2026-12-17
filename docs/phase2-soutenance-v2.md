# Soutenance — optimisation CLIP V2

## Résultat

Le meilleur candidat mesuré est une fusion à poids fixe **75 % Ridge multiclasse sur embeddings CLIP et 25 % similarité CLIP**. Ridge est appris avec NumPy sur les 123 images strictes, par validation croisée à cinq plis groupés. La régularisation retenue est `alpha=0.01`; quatre augmentations déterministes par image gardent le groupe de l’original. Les poids de l’encodeur ONNX livré n’ont pas changé.

Sur les 70 validations, le Top-1 brut atteint **82 %** (41/50 connus). Après abstention, la couverture est **62 %** (31/50), avec **100 % de précision parmi les réponses** et **0 fausse acceptation sur 20 inconnues**. La couverture minimale par monument est **33,3 %**; la cible de 70 % par classe n’est donc pas atteinte. Le mécanisme abstient plutôt que d’émettre des erreurs connues sur cet échantillon.

Le candidat a au moins une réponse correcte acceptée pour **8 monuments sur 8 dans la validation**. Le rapport technique donne un identifiant de photo de validation pour chacun, à utiliser pour la démonstration sans retouche.

La validation HTTP réelle `POST /recognitions` a **0 divergence sur 70 photos**. Latence après échauffement, avec le même endpoint : V1 Top-2 107,4 ms médiane / 122,9 ms p95; V2 111,1 / 127,6 ms. La configuration V2 JSON fait environ 1,43 Mo.

## Limites et démonstration

La réserve comporte 93 entrées vérifiées, mais son responsable n’a pas autorisé son usage; elle n’est pas incluse. Dar Jamaï, Qara et Bab El Khemis ont le plus grand déficit de références/groupes. Le test historique a été exposé dans une campagne antérieure et n’a pas été rouvert; aucune indépendance statistique n’est revendiquée. Une future évaluation doit utiliser des groupes/auteurs inédits, après gel, et davantage de témoins inconnus.

FastAPI garde V1 par défaut. Démonstration V2 : `$env:TOURISMO_VISION_CANDIDATE='configs/vision-meknes-ridge-v2.json'; .\.venv\Scripts\python.exe -m uvicorn tourismo.api:app`. Retour V1 : `Remove-Item Env:TOURISMO_VISION_CANDIDATE`, puis redémarrer le serveur.

Rapport complet : [`phase2-vision-v2.md`](phase2-vision-v2.md). Caches et exports par photo sont conservés sous `workspace-data/phase2/v2/`, hors Git.
