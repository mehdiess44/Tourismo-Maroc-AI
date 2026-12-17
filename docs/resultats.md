# Tests, résultats et limites

## Validation V3

Sur le jeu de **validation** de 70 photographies, V3 identifie correctement **35 des 50** photos de monuments connus et rejette **20 des 20** photos hors catalogue. La couverture correcte atteint au moins **50 % pour chacun des huit monuments**. Une reproduction HTTP a obtenu **70 décisions sur 70 sans divergence** par rapport à la référence figée. Cette parité montre que l'exécution reproduit cette référence ; elle ne constitue pas un test indépendant. Celui-ci reste à réaliser.

Les [photos de démonstration](demo-photos.md) appartiennent à cette validation. Elles servent à rejouer le parcours, pas à mesurer une généralisation.

## Recettes techniques

Sur le **PC A**, la recette a relevé 294 tests Python, deux tests PostGIS dédiés et 29 tests React réussis. Le test PostGIS de la suite Python générale a été ignoré faute d'URL de base configurée dans cette suite. La [recette locale](recette-locale.md) donne les commandes de reproduction.

Sur le **PC B**, le [rapport de Phase 4 au commit 04315c5](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/04315c5/frontend/docs/phase4-recipe.md) indique 29/29 tests Vitest, un build TypeScript/Vite réussi et un parcours navigateur avec V3 réel : Bab Mansour, fiche, promenade de deux heures, édition et recalcul. La promenade mesurée dans cette exécution comptait 119 minutes, cinq étapes et 3 109,84 m. Le vérificateur HTTP Docker a retrouvé 70 décisions sans divergence. Les 96 contrôles d'affichage automatisés ne valent pas essai avec un lecteur d'écran vocal. La caméra virtuelle et l'absence de carte étaient des simulations.

Sur le **présent clone neuf du PC B**, le démarrage Docker, la restauration des 349 JPEG, le chargement PostGIS (code 0) et l'accès à l'application ont été observés avant la préparation de cette documentation. Ces observations ne remplacent pas les recettes chiffrées des rapports précédents.

## Limites

- Le test scientifique indépendant de V3 reste ouvert.
- Les horaires et l'accès de certains sites doivent être confirmés avant une visite.
- Les durées des promenades sont des estimations.
- La caméra d'un véritable smartphone via HTTPS n'a pas encore été vérifiée.
- Un essai avec un lecteur d'écran vocal reste à faire.
