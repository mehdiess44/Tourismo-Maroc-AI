# Recherche et preuves historiques

Le [README](../README.md) décrit la démo V3. Les rapports ci-dessous documentent leurs révisions et leurs jeux d’essai respectifs. Les commandes anciennes peuvent supposer le commit, les modèles ou les données du lot concerné.

| Périmètre | Références |
| --- | --- |
| Vision V3, comparaison V1/V2 et test indépendant | [Phase 2C](phase2c.md), [reproduction des données](dataset-reproduction.md), [verrou V3](../configs/vision-meknes-final.lock.json) |
| Pilote à deux monuments, CLIP et ResNet50 | [Mesures du pilote](vision-evaluation.md), [lot 3](lot-3-faisabilite.md), [comparatif du lot 4](lot-4-comparaison.md) |
| Catalogue et expériences artisanat | [Preuves du lot 5](lot-5-b-preuves.md), [catalogue actuel](../data/catalog.json) |
| Promenades, réseau et limites d’accès | [Lot 6](lot-6-promenades.md), [données et scénarios](../data/lot-6) |
| Interfaces, mesures et restauration | [Lot 7](lot-7-recette-finale.md), [lot 8](lot-8-remise.md), [intégration backend](backend-delivery.md), [intégration React](../frontend/docs/frontend-delivery.md) |

`frontend/` contient le client React et `tourismo/` le backend. Les scripts sont dans `scripts/` et les tests Python dans `tests/`. `configs/` contient les candidats et leurs verrous, `artifacts/` l’encodeur, et `delivery/vision8/` les archives LFS et leur script de restauration. `data/` rassemble le catalogue, le réseau, les manifestes et les preuves des campagnes. Certains lots sous `workspace-data/` sont suivis pour reproduire des essais ou satisfaire des tests. Le test du lot 5 lit les preuves au SHA indiqué dans son manifeste avec `git show`.
