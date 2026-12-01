# Lot 6 — Promenades à pied à Meknès

**Revue du 1er décembre 2026 sur la branche de remise.** Les preuves visuelles attendues dans le rapport du 30 novembre ont été retrouvées dans la [recette navigateur de B](lot-7-recette-finale.md), exécutée sur `f8c92ff` et publiée dans `5148092`. Les trois témoins des deux clients ont les mêmes réponses que les références du lot 6. Les captures React de la cinquième tentative montrent le trajet direct, le refus et la promenade de 160 minutes. Le réseau, le solveur et les scénarios sont inchangés. La prochaine décision du binôme porte sur les accès physiques détaillés ci-dessous. [Comparaison des six appels](../data/lot-7/recette-finale-b/comparaison-temoins.json)

**État au 30 novembre 2026.** Reproduction informatique validée sur A et B. À cette date, la recette visuelle de B et la décision commune sur les limites d’accès restaient attendues.

La référence commune testée est [e98e5931338f87396e819204e9acdb3e4d9c113b](https://github.com/mehdiess44/Tourismo-Maroc-AI/commit/e98e5931338f87396e819204e9acdb3e4d9c113b). Le 30 novembre 2026, A a rejoué la campagne au même SHA que B. Son relevé d’origine, au SHA 89a5d88a9aa74881e218fa9d79b876e4f6a2c193, est conservé. Le rapport de B et son fichier brut ont été livrés dans ba1107c. [Premier relevé A](../data/lot-6/resultats-a.json) · [Rejeu A](../data/lot-6/resultats-a-rejeu.json) · [Rejeu B](../data/lot-6/resultats-b.json) · [Rapport B](lot-6-b-rapport-final.md)

## Révision et commandes de reproduction

| Entrée | SHA-256 des octets utilisés sur A et B |
| --- | --- |
| [Réseau pilote](../data/network.json) | 57140f8a1991293aad1082dd27f256fe1918c815880f954e6e41e42b0b7d4e83 |
| [Scénarios et attentes](../data/lot-6/scenarios.json) | 70143a7709f24df3790d7cf64403a3e89885cb483038ec28d1d49be59a077e46 |

Les 12 demandes de référence utilisent le réseau pilote. Les quatre cas contrôlés utilisent les sections controlled et simulation de scenarios.json pour définir des distances et horaires fictifs. Deux demandes témoins s’ajoutent à la campagne. Les trois stratégies utilisent les mêmes contraintes et les mêmes bornes OR-Tools, soit 800 ms et 100 solutions par calcul, avec insertion parallèle au moindre coût.

Depuis la racine d’un worktree au SHA testé, utiliser le Python de l’environnement virtuel du projet disposant de requirements-dev.txt et requirements-research.txt. Les tests de vision utilisent aussi la paire PyTorch et torchvision CPU. Choisir un fichier neuf pour la sortie.

```powershell
$python = 'C:/Users/mehdi/Tourismo-Maroc AI/.venv/Scripts/python.exe'
$resultatA = Join-Path $env:TEMP 'resultats-a-lot6-rejeu.json'
git rev-parse HEAD
Remove-Item Env:TOURISMO_DATABASE_URL -ErrorAction SilentlyContinue
& $python -m pytest -q
& $python -m scripts.lot6_b_audit_network
& $python -m scripts.evaluate_walks --output $resultatA
& $python -m scripts.lot6_b_validate --results $resultatA
& $python -m scripts.lot6_b_validate --results $resultatA --group controlled --case attente-permise --strategy network
```

Depuis un worktree de remise qui contient le comparateur et les preuves de B, comparer les deux fichiers avec un autre nom de sortie neuf.

```powershell
& $python -m scripts.lot6_b_compare --a data/lot-6/resultats-a-rejeu.json --b data/lot-6/resultats-b.json --output (Join-Path $env:TEMP 'comparaison-ab-lot6.json')
```

A a utilisé Windows 11 AMD64, Python 3.13.3, pytest 9.2.0, FastAPI 0.165.0, Uvicorn 0.54.0, tzdata 2026.6, PyTorch 2.9.1+cpu et torchvision 0.24.1+cpu. B a relevé Python 3.12.0 et les mêmes versions de pytest, FastAPI, Uvicorn et tzdata. Les deux fichiers bruts indiquent OR-Tools 9.15.6755. [Environnement de B](lot-6-b-rapport-final.md#architecture-et-démarrage-local)

## Comparaison des résultats et validation indépendante

| Groupe | Résultats comparés | Acceptés | Refus attendus | Écarts hors temps de calcul |
| --- | ---: | ---: | ---: | ---: |
| 12 demandes de référence | 36 | 36 | 0 | 0 |
| 4 scénarios simulés | 12 | 6 | 6 | 0 |
| 2 témoins | 6 | 6 | 0 | 0 |

Les 16 scénarios ont chacun trois résultats distincts. Les statuts, motifs, visites, temps de marche, attentes, durées, polylignes et avertissements concordent. Les attentes historiques sont satisfaites sur les deux PC. Les **48 parcours acceptés en comptant les témoins** ont été contrôlés, avec **zéro violation vérifiable**. Parmi eux, **38** comportent au moins un avertissement d’ouverture inconnue. Les six refus simulés renvoient une liste d’étapes vide, avec trois refus pour impossibilité de respecter les contraintes et trois pour étape obligatoire fermée ou inaccessible. [Comparaison A et B](../data/lot-6/comparaison-ab.json) · [Verdicts par scénario et stratégie](../data/lot-6/verdicts-a-rejeu.json)

Sur les 12 demandes de référence, les médianes de calcul A / B sont de **2,65 / 6,46 ms** pour la proximité géographique, **2,46 / 5,96 ms** pour le temps sur réseau et **2,51 / 6,02 ms** pour la personnalisation. Ces durées dépendent du PC. La stratégie réseau privilégie le temps de marche et le choix de visites, tandis que la personnalisation pondère les centres d’intérêt. Sur les 12 demandes, la comparaison historique compte 14, 47 et 38 visites respectivement, dont 12, 26 et 27 liées à l’intérêt demandé. [Résultats et métriques bruts](../data/lot-6/resultats-a-rejeu.json)

Le validateur de B lit la demande, la réponse et le réseau correspondant au cas. Il recalcule la marche en minutes par liaison, arrondie à l’entier supérieur, ainsi que les attentes, l’intégralité des plages d’ouverture, les durées, le budget et les visites obligatoires. Il vérifie les coordonnées, le sens des liaisons, la destination et les avertissements d’ouverture inconnue. Il est indépendant du solveur et d’OR-Tools. Les **43 tests** du dépôt ont réussi sur A, dont les **15 tests du validateur**. [Guide du validateur](lot-6-b-validation.md)

| Falsification sur une copie de la réponse personnalisée valide | Motif constaté sur A |
| --- | --- |
| Marche de la première liaison abaissée de 7 à 6 min | Marche annoncée 6 min, calcul 7 min pour 415,51 m. |
| Visite obligatoire de Dar Jamaï abaissée de 40 à 0 min | Visite obligatoire manquante. Fin annoncée à 12 h 40 au lieu de 12 h 00 après recalcul et total annoncé de 160 min au lieu de 120 min. |

Dar Jamaï apparaît une seule fois comme dernière étape du témoin avec visite obligatoire, avec **40 min** comptées une seule fois. Les durées totales sont de **133, 160 et 160 min** selon la stratégie.

## Réserves sur les accès et les passages

La relecture de A confirme la cohérence des **huit identifiants**, des **56 liaisons orientées distinctes** et des huit boucles de longueur nulle. Le recalcul de Haversine donne un écart maximal de **0,0048 m**. Chaque liaison est présente dans la couche des rues et chaque géométrie inverse est conforme. Le réseau et les réponses utilisent l’ordre latitude, longitude. Le GeoJSON utilise longitude, latitude. La date du dernier élément OSM est le 21 novembre 2026 à 18 h 44 min 27 s UTC. L’extrait d’origine, les identifiants des voies et leurs tags d’accès restent à documenter. [Audit de B et superposition](lot-6-b-reseau.md) · [Périmètre des réserves de A](../data/lot-6/perimetre-reserves-a.json)

| Point examiné | Verdict de A et suite |
| --- | --- |
| Bab Mansour ↔ Dar Jamaï | **Cohérence géométrique confirmée, accès à confirmer.** 374,78 m dans chaque sens, 27 segments dans la comparaison cartographique de B, dont 2 avec escaliers et 5 sur voies secondaires. Vérifier les traversées, le côté de la porte de Bab Mansour, son raccordement de 31 m et l’entrée de Dar Jamaï. À 4 km/h, 6 min de marche sont estimées sur le graphe. |
| Bassin Agdal | **Réserve confirmée et ouverte.** Le point OSM désigne l’eau. Le raccordement de 81 m n’identifie pas un accès public sur une rive. Contrôler la rive, le chemin de raccordement et la liaison Héri ↔ Agdal de 275,99 m. |
| Prison Qara | **Réserve ouverte.** Le décalage de 42 m rend incertains l’entrée et le côté de rue. Le détour de 742,10 m vers le mausolée, pour environ 235,74 m à vol d’oiseau, demande une vérification de la voie et des accès. |
| Héri es-Souani | **Réserve ouverte.** Le décalage de 6 m rapproche le repère de la voie. L’emplacement du portail et la praticabilité des passages proches des murs restent à confirmer, notamment vers Bou Inania sur 2 351,66 m. Le segment exact du passage auprès des murs et ses conditions d’accès demandent un relevé de terrain ou une preuve du gestionnaire. L’entrée doit être traitée séparément de celle d’Agdal. |
| Autres points et traçabilité | **Réserve ouverte.** L’audit de B relève aussi le côté ou l’entrée à confirmer pour les autres lieux. La géométrie et la symétrie n’établissent pas les droits de passage ni les sens piétons autorisés. |

Le fichier de périmètre répertorie les paires qui ont le lieu en extrémité ou partagent un segment avec le corridor à examiner. Il repère aussi les liaisons intermédiaires utilisées par les scénarios réels et les témoins. Ce filtre large retient **32 paires** pour Bab Mansour, **26** pour Agdal, **40** pour Qara et **42** pour Héri. Un recoupement signale un trajet à examiner. Il reste à identifier précisément les segments litigieux à l’intérieur des corridors. Les scénarios simulés sont hors de ce relevé cartographique.

Pour l’usage visiteur, garder le statut **pilote cartographique** et présenter les durées comme des estimations hors raccordements. Suspendre toute garantie de praticabilité pour les liaisons concernées jusqu’à vérification du passage public ou accord explicite sur leur exclusion. L’ouverture inconnue est une réserve différente qui porte sur les horaires de visite à la date choisie. La modification d’un fichier commun de calcul ou du validateur demandera un nouveau SHA et un rejeu des deux PC. Le lieu artisanal supplémentaire reste conditionné à la validation de sa fiche et de son accès à pied.

## Recette de l’application et clôture

Le 30 novembre 2026, A a compilé le frontend avec npm ci et npm run build, puis l’a servi depuis FastAPI au SHA testé. Playwright a exécuté les trois cas dans Edge sur A. Les formulaires et le résultat sont cohérents avec les réponses HTTP archivées. Les deux tracés acceptés partent du premier repère et aboutissent au dernier. Le contrôle SVG du refus retrouve les huit lieux et aucune polyligne d’itinéraire. L’attribution **© OpenStreetMap contributors** reste affichée dans les trois cas. [Réponses HTTP de A](../data/lot-6/recette-http-a.json)

| Cas à 10 h le 22 novembre 2026 | Relevé de A |
| --- | --- |
| Direct Héri es-Souani → Bou Inania, 1 h, 3 km/h, sans intérêt ni étape imposée | 48 min, fin 10 h 48. Une étape Bou Inania avec 48 min de marche, 0 min d’attente et 0 min de visite. Deux repères et tracé dans le bon sens. |
| Impossible Bab Mansour → Dar Jamaï, 1 h, 4 km/h, architecture, Dar Jamaï et Héri obligatoires | « La marche et les visites obligatoires dépassent le budget. » Le tracé, la durée et la liste du résultat précédent ont disparu. |
| Ouverture inconnue Bab Mansour → Dar Jamaï, 3 h, 4 km/h, architecture, Dar Jamaï obligatoire | 160 min, fin 12 h 40. Cinq étapes dans l’ordre de la réponse HTTP et six repères. Dar Jamaï apparaît une seule fois en dernière étape avec 40 min de visite. Cinq avertissements d’ouverture inconnue, dont Dar Jamaï. |

B a livré les résultats de calcul et ses contrôles HTTP. Sa [checklist Chrome](lot-6-b-rapport-final.md#checklist-chrome--concordance-des-parcours-encore-non-vérifiée-sur-le-pc-b) reste à renseigner avec trois captures datées ou un relevé équivalent de la carte, de la liste, des durées et des avertissements. Les deux membres doivent ensuite dater leur décision sur les réserves d’accès. Ces deux éléments conditionnent la clôture du lot.
