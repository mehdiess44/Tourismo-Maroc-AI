# Reconnaissance photographique V3

## De la photographie au vecteur CLIP

Le modèle CLIP préentraîné produit une représentation numérique de l'image, appelée *embedding*. Le candidat V3 attend un vecteur de **512 composantes**, vérifié par la forme des coefficients Ridge et de la galerie dans [`vision_candidate.py`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/tourismo/vision_candidate.py). Des images proches dans cet espace peuvent avoir des vecteurs orientés de façon similaire. Cela ne garantit pas, à lui seul, qu'elles représentent le même monument.

[`vision.decode()`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/tourismo/vision.py) accepte JPEG, PNG et WebP de 5 Mio et 16 mégapixels au maximum, applique l'orientation EXIF puis convertit en RGB. Pour V3, `preprocess()` adapte l'image à **224 × 224** par recadrage central bicubique (`ImageOps.fit`), divise les canaux par 255, soustrait les moyennes `[0.48145466, 0.4578275, 0.40821073]`, divise par les écarts types `[0.26862954, 0.26130258, 0.27577711]` et produit un tenseur `NCHW`. Le mode V3 est `single` : une seule vue est inférée. Le code sait aussi traiter `multi_view` et `contain`, mais ces modes ne sont pas activés dans la [configuration V3](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/configs/vision-meknes-final.json).

Le fichier ONNX est le **format des poids et du graphe**, tandis qu'ONNX Runtime est le **moteur qui l'exécute**. [`load_model()`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/tourismo/vision.py) crée une session `CPUExecutionProvider` avec deux fils d'exécution internes et un fil entre opérations. Le dépôt n'entraîne pas CLIP lors de la requête : il utilise l'encodeur gelé. La sortie `image_embeds` est normalisée à la norme 1. Pour deux vecteurs normalisés `u` et `v`, leur similarité cosinus se calcule par `u · v`. Le runtime calcule effectivement ces produits par multiplication de la galerie avec le vecteur de la photo.

## Galerie et classifieur Ridge

La configuration V3 contient **162 vecteurs de référence** étiquetés, issus de la partition d'entraînement du [manifeste Phase 2c](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/data/vision-final/phase2c-training-manifest.json). Pour chaque classe, le score CLIP est la plus grande similarité avec ses références. Les huit classes correspondent aux huit monuments du catalogue.

Le classifieur Ridge apprend une combinaison linéaire des **embeddings CLIP gelés**. Son calcul en production est `r = (x − μ)W + b`, où `x` est le vecteur 512D normalisé, `μ` le centre des données, `W` les coefficients 512 × 8 et `b` la moyenne des cibles. [`scripts/ridge_clip_v2.py`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/scripts/ridge_clip_v2.py) montre l'ajustement par moindres carrés pondérés et une pénalité de régularisation `α` ; le candidat final contient `α = 0,01`. La régularisation limite des coefficients excessifs sur un petit corpus. Seul ce classifieur linéaire est ajusté ; les poids de CLIP ne subissent pas d'entraînement de bout en bout.

## Fusion et abstention effectivement exécutées

[`vision_fusion.py`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/tourismo/vision_fusion.py) standardise séparément les huit scores Ridge et les huit maxima CLIP **pour la photo courante** : `z(s) = (s − moyenne(s)) / (écart_type(s) + 10⁻⁹)`. La fusion V3 calcule `f = 0,75 z(r) + 0,25 z(c)`. Cette formule décrit le code, pas une probabilité. Un score fusionné peut dépasser 1.

[`rank()`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/tourismo/vision.py) trie les huit scores fusionnés, départage les égalités par identifiant et ne propose le premier monument que si **trois conditions** sont remplies : score fusionné ≥ `1,8275342309827407`, écart avec le second ≥ `0,08759090482040502`, et meilleure similarité CLIP de la classe retenue ≥ `0,7968521192679459`. Le code tolère `10⁻⁷` pour les frontières numériques et s'abstient sur une égalité effective des premiers scores. Les seuils sont ceux du [verrou V3](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/configs/vision-meknes-final.lock.json), choisis sur la validation ; ils ne sont pas recalibrés en production.

```mermaid
flowchart TD
  F[Photo JPEG, PNG ou WebP] --> D[Décodage, EXIF, RGB, 224 x 224]
  D --> O[CLIP ONNX sur CPU]
  O --> E[Embedding normalisé 512D]
  E --> R[Ridge : huit scores]
  E --> G[Galerie : similarités cosinus]
  R --> Z[Standardisation et fusion 0,75 / 0,25]
  G --> Z
  Z --> T{Score, marge et similarité au-dessus des seuils ?}
  T -- oui --> C[Un candidat et sa fiche]
  T -- non --> U[uncertain : aucun candidat]
```

Une photo ambiguë ou hors catalogue peut donc donner `uncertain`, avec `candidates: []`. Le rejet d'une photo particulière n'est pas garanti : le résultat observé est celui du [jeu de validation](resultats.md). Une erreur de chargement ou d'inférence donne `unavailable`, sans candidat, et le client propose le catalogue. Un chemin candidat invalide empêche le démarrage de l'application. [`load_candidate()`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/tourismo/vision_candidate.py) vérifie les empreintes de la configuration, du manifeste, du modèle ONNX et des modules du runtime avant de l'utiliser.
