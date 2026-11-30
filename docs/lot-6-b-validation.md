# Lot 6 — Phase 2 B : validateur indépendant des promenades

**Contrôle local :** 30 novembre 2026, branche `lot-6`, révision de référence `653e489a49956044cae2430b2f395676c5ce335e`. Cahier des charges `C:\Users\hp\Downloads\Tourismo_AI_Lot_6_Promenades.pdf`, p. 4. Ce contrôle utilise les résultats **déjà publiés** dans `data/lot-6/resultats-a.json` ; il n'exécute ni `POST /itineraries`, ni le solveur, ni la campagne comparative des 48 cas.

## Données et portée

- La demande comporte `departure`, `arrival`, `day`, `start`, `hours`, `speed`, `interests` et éventuellement `required`. Une réponse acceptée contient `status: "ok"`, `steps`, `minutes`, `geometry`, `warnings` et `departure_position`. Chaque étape publiée contient `id`, `name`, `position`, `walk`, `wait`, `visit`, `start`, `end`.
- Le validateur lit `network.json` pour les points, les distances en mètres, les géométries orientées, les durées et les plages d'ouverture datées dans `places[*].hours`. Les cas contrôlés utilisent le champ `network` déjà présent dans leur résultat publié ; les témoins utilisent le réseau pilote. Le registre `data/lot-6/lieux.json` indique que les ouvertures de la campagne sont inconnues ; ses horaires affichés ne sont pas substitués à `hours`.
- Le module `scripts/lot6_b_validate.py` n'importe ni `tourismo.planning` ni OR-Tools. Il recalcule pour chaque liaison `ceil(meters × 60 / (speed × 1000))`, les instants d'arrivée/début/fin, les visites, la plage **entière** d'ouverture et le budget. Il compare les lieux, noms, positions, géométries des liaisons et géométrie globale au réseau. Une ouverture sans plage datée figure dans `unknown_openings` et exige un avertissement dans la réponse ; elle n'est jamais considérée comme ouverture confirmée.
- Les réponses non acceptées ne sont pas classées ici : l'objectif de la page 4 est de vérifier les parcours déclarés valides. Les accès physiques et murs restent les réserves du [rapport de réseau B](lot-6-b-reseau.md).

## Résultat des contrôles ciblés

`15` tests automatisés exécutés, `15` réussis. Ils couvrent les **six réponses témoins publiées** (deux demandes × trois stratégies), deux réponses contrôlées publiées (`attente-permise`, `horaire-inconnu`, stratégie réseau) et sept contrôles de falsification ou de contrainte. Aucune violation certaine n'est constatée dans ces huit réponses authentiques. Les ouvertures inconnues des lieux visités restent signalées ; le cas d'attente avec ouverture connue ne produit pas d'incertitude.

Pour le témoin `temoin-arrivee-visitee`, Dar Jamaï apparaît **une seule fois**, en dernière étape, avec **40 min** de visite, pour chacune des trois stratégies. Les durées publiées sont 133 min (géographique), 160 min (réseau) et 160 min (personnalisée), toutes sous le budget de 180 min. L'ouverture de Dar Jamaï reste inconnue à la date du scénario et figure dans les avertissements.

### Falsifications effectuées sur des copies en mémoire

| Test | Modification de la copie | Détection indépendante |
|---|---|---|
| A — marche minorée | Première étape du témoin personnalisé : `walk` abaissé de 7 à 6 min | « marche annoncée 6 min ; calcul 7 min pour 415.51 m » |
| B — visite obligatoire supprimée | `visit` de Dar Jamaï changé de 40 à 0 min, sans toucher à l'original | « Visite obligatoire manquante : dar-jamai » ; fin et total recalculés contradictoires |

La géométrie inversée, la répétition d'étape, le dépassement du budget et l'absence d'avertissement d'ouverture inconnue sont aussi rejetés. Une plage connue qui se termine une minute avant la fin de la visite est rejetée : l'arrivée dans la plage seule ne suffit pas.

## Reproduction depuis la racine du worktree Lot 6

L'environnement virtuel du dépôt principal contient `pytest` ; le Python global de ce PC ne le contient pas. Les commandes ci-dessous ne modifient aucun fichier de données et ne lancent aucun calcul OR-Tools.

```powershell
$python = 'C:\Projet_init_TourismoAi\Tourismo-Maroc-AI\.venv\Scripts\python.exe'
& $python -m pytest -q tests/test_lot6_b_validate.py
& $python -m scripts.lot6_b_validate
& $python -m scripts.lot6_b_validate --group controlled --case attente-permise --strategy network
```

La commande sans argument contrôle uniquement `temoin-arrivee-visitee` avec la stratégie `personalized`. Pour une autre réponse publiée, indiquer `--group`, `--case` et `--strategy`. Le processus retourne le code 1 dès qu'une violation certaine est relevée. Le détail des ouvertures inconnues figure dans la sortie JSON.

## Avant la Phase 3

Faire revoir ce contrôle par A, régler les accès géographiques et la version figée du réseau signalés en Phase 1, puis convenir de la révision commune. La Phase 3 pourra alors rejouer la campagne sur le PC B, contrôler les réponses avec ce module et confronter carte, liste, durées et statuts dans l'interface. Aucun résultat comparatif nouveau n'a été produit ici.
