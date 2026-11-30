# Lot 6 — Promenades à pied à Meknès

Le membre A a préparé la campagne et exécuté la première recette locale le 30 novembre 2026. Le calcul testé correspond à `89a5d88`, sur la branche `lot-6`. Le réseau reste celui du pilote OpenStreetMap. Le contrôle des accès et du réseau et la recette sur le PC B sont attendus.

## Révision à reproduire sur le PC B

Utiliser le commit `7a310235579797eecffcb0a2bdd44948b391133f` de la branche `lot-6`. Le PC A a exécuté les **28 tests avec succès** sur ce commit le 30 novembre 2026. Le rejeu des **48 résultats de campagne** et des **six résultats témoins** a retrouvé les mêmes réponses que le rapport brut initial. Les temps de calcul restent propres à chaque exécution.

Depuis la racine du dépôt sous Windows, récupérer la révision, puis installer les dépendances dans le `.venv` du projet. L’environnement testé utilise Python 3.13.3, pytest 9.2.0, PyTorch 2.9.1+cpu, torchvision 0.24.1+cpu, ONNX 1.23.2, ONNX Runtime 1.32.0, OR-Tools 9.15.6755 et tzdata 2026.6.

```powershell
git fetch origin
git switch --detach 7a310235579797eecffcb0a2bdd44948b391133f
git rev-parse HEAD
$python = '.\.venv\Scripts\python.exe'
& $python -m pip install 'torch==2.9.1+cpu' 'torchvision==0.24.1+cpu' --index-url https://download.pytorch.org/whl/cpu
& $python -m pip install -r requirements-dev.txt -r requirements-research.txt
& $python -m pip check
Remove-Item Env:TOURISMO_DATABASE_URL -ErrorAction SilentlyContinue
& $python -m pytest -q
& $python -m scripts.evaluate_walks --output data/lot-6/resultats-b.json
```

Si le `.venv` manque, le créer d’abord avec `py -3.13 -m venv .venv`. Relever le SHA et les versions réellement utilisées. Après le rejeu, créer une branche de travail à partir de ce commit pour ajouter les preuves de B.

## Données et parcours à contrôler avec B

Les huit identifiants concordent entre le catalogue, les points du pilote et le réseau. Les durées de visite du pilote sont conservées. Le registre distingue la visite intérieure de l’observation extérieure et consigne les intérêts, les horaires affichés, leur source et leur date de consultation. Les notices consultées ne permettent pas de confirmer des créneaux applicables au 22 novembre 2026. Les huit ouvertures de cette campagne restent donc inconnues et les avis s’affichent pour les lieux visités. [Registre des huit lieux](../data/lot-6/lieux.json)

- **Trajet témoin court** — Bab Mansour → Dar Jamaï, 10 h le 22 novembre 2026 à Meknès, 3 h disponibles, 4 km/h, architecture. Le chemin direct dans le réseau du pilote mesure 374,78 m, soit 6 min arrondies. Comparer la demande avec une arrivée simple et celle qui impose aussi 40 min de visite à Dar Jamaï. L’heure limite est 13 h dans les deux cas.
- **Second tracé à contrôler** — Héri es-Souani → médersa Bou Inania, 2 351,66 m sur le réseau actuel, soit 36 min arrondies à 4 km/h. Comparer les polylignes aux accès réels et relever les éventuels obstacles. Distinguer les accès de Héri es-Souani et du bassin Agdal.

Le jeu du PC A utilise le réseau fourni dans le dépôt. Le dernier élément de l’extrait est daté du 21 novembre 2026 à 18 h 44 UTC. Les réponses et les empreintes du fichier réseau et des scénarios sont dans le résultat brut. Les distances sont en mètres. Les polylignes de l’API destinées à Leaflet utilisent latitude puis longitude. La couche GeoJSON des rues utilise longitude puis latitude. © OpenStreetMap contributors. [Réseau pilote](../data/network.json) · [Licence et attribution](https://www.openstreetmap.org/copyright)

Le lieu artisanal reste à intégrer après validation de son association au lot 5 et contrôle de son accès piéton.

## Campagne du PC A

Comparer les 12 demandes de référence et les quatre cas simulés sur les trois stratégies. Les deux variantes témoins figurent en annexe. Le script enregistre les requêtes, les réponses avec leur tracé, les attentes, les durées et les écarts. Les horaires et distances des quatre cas contrôlés sont **simulés**. [Scénarios et attentes](../data/lot-6/scenarios.json) · [Réponses et métriques du PC A](../data/lot-6/resultats-a.json)

```powershell
.\.venv\Scripts\python.exe -m scripts.evaluate_walks --output data/lot-6/resultats-b.json
```

Utiliser un chemin de sortie neuf pour chaque nouvelle exécution. Les bornes sont 800 ms et 100 solutions par calcul, avec insertion parallèle au moindre coût en première stratégie de recherche. Les trois méthodes partagent les contraintes de marche, visite, horaires, étapes imposées et budget. La proximité géographique utilise l’écart entre coordonnées. Le temps sur réseau utilise la marche sur les chemins. La personnalisation renforce la préférence pour les visites qui correspondent aux intérêts demandés.

| Sur les 12 demandes du pilote | Géographique | Temps sur réseau | Personnalisée |
|---|---:|---:|---:|
| Parcours acceptés | 12 | 12 | 12 |
| Visites cumulées | 14 | 47 | 38 |
| Visites correspondant à l’intérêt demandé | 12 | 26 | 27 |
| Temps cumulé de marche | 252 min | 669 min | 531 min |
| Temps cumulé d’attente | 0 min | 0 min | 0 min |
| Diversité des intérêts, somme des nombres distincts par demande | 10 | 33 | 34 |
| Temps de calcul médian sur A | 2,54 ms | 2,36 ms | 2,33 ms |

Sur ces demandes, le temps sur réseau produit plus de visites et de marche. La personnalisation propose une visite correspondant à l’intérêt de plus, avec neuf visites totales de moins. Pour étudier un cas précis, comparer les étapes des trois réponses d’une même demande dans le JSON.

Les quatre cas simulés donnent le statut et les durées attendus pour chaque stratégie. Le budget d’une heure avec ouverture à 10 h 30 est insuffisant. Avec trois heures, l’itinéraire prend 65 min, dont 20 min d’attente. Avec ouverture inconnue, il prend 45 min et le résultat nomme Bou Inania dans l’avertissement. La fermeture attestée de Bou Inania rend sa visite obligatoire impossible. Les deux trajets témoins sont acceptés avant 13 h, avec la durée prévue pour Dar Jamaï. Les 48 résultats de référence et les six témoins satisfont les vérifications de A. Le contrôle indépendant de B doit encore statuer sur le réseau et les parcours.

## Recette HTTP et interface

- Le solveur réserve la visite obligatoire de la destination à l’étape finale. Son attente et sa durée entrent dans le total. Dar Jamaï compte 40 min lorsque la demande impose sa visite.
- Le test HTTP local a couvert un résultat accepté, un lieu invalide, une requête de forme invalide avec HTTP 422 et un budget insuffisant. Le code distingue aussi un délai de recherche expiré et une erreur technique.
- Dans Chrome sur A, l’essai Bab Mansour → Dar Jamaï avec visite obligatoire a montré Dar Jamaï une seule fois, une fin à 12 h 40 et l’avertissement d’ouverture inconnue. La liste suit les étapes de la réponse HTTP et le dernier repère de carte porte le nom de Dar Jamaï. Avec une heure et Héri es-Souani ajouté en visite obligatoire, l’interface affiche le refus et retire l’ancien itinéraire.
- Pour reproduire le test dans l’interface, compiler le frontend, lancer `tourismo.api:app` localement et ouvrir l’onglet **Créer une promenade**. Renseigner le trajet témoin et cocher Dar Jamaï dans **Étapes obligatoires**. Pour le refus, choisir une heure et cocher aussi Héri es-Souani.

## Éléments attendus de B pour la clôture

1. Vérifier les entrées et segments, le crédit et la version de l’extrait. Documenter les passages incertains et les parcours concernés. Figer ensemble les données après les corrections.
2. Fournir le validateur indépendant du solveur. Il doit reprendre les demandes, les réponses et le réseau, recalculer les temps à partir des mètres et vérifier la chronologie, les ouvertures, les visites obligatoires, le budget et la géométrie. Démontrer qu’il détecte une durée minorée et une visite obligatoire manquante.
3. Rejouer la campagne sur le second PC et fournir la preuve d’une promenade acceptée, d’une demande impossible et d’une ouverture inconnue dans l’interface. Comparer la carte, la liste et les durées. Consigner le commit et les versions. Les deux membres dateront leur validation après correction de toute violation.
