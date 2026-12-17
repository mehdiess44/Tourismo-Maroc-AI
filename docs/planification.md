# Calcul des promenades

## Réseau et lieux

[`scripts/prepare_network.py`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/scripts/prepare_network.py) filtre un extrait OSM pour retenir des voies praticables à pied et écarter notamment les accès privés. Il construit un graphe dirigé avec NetworkX, rattache chaque lieu à un nœud proche et calcule des plus courts chemins par distance avec Dijkstra. Le résultat figé est [`data/network.json`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/data/network.json) : `places` décrit les huit lieux et `paths` contient, pour chaque paire atteignable, `meters` et la polyligne `geometry`. [`data/streets.geojson`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/data/streets.geojson) fournit le fond de rues. Les chemins de promenade sont lus depuis ce JSON en production ; **PostGIS n'est pas interrogé pour le calcul d'itinéraire**. La base PostGIS conserve le catalogue et ses points `geometry(Point,4326)`.

Le temps de marche d'une arête est calculé par [`planning.travel()`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/tourismo/planning.py) : `ceil(distance_m × 60 / (1 000 × vitesse_km/h))` minutes. L'arrondi se fait **par trajet entre deux lieux**, avant la somme. Les minutes de visite viennent de `places[id].minutes` ; un départ ou une arrivée ne compte comme visite que si son identifiant est obligatoire. Le trajet vers le départ est hors budget.

## Contraintes et objectif de l'API publique

[`Trip`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/tourismo/planning.py) impose un départ, une date, une heure locale, un budget de 1 à 6 heures et une vitesse de 3, 4 ou 5 km/h. L'arrivée omise revient au départ. Les intérêts possibles sont histoire, architecture, artisanat et musées ; `required` désigne les étapes obligatoires. Le calcul refuse les lieux inconnus, une heure avec secondes ou fuseau, une promenade dépassant minuit et une plage traversant un changement d'heure à Casablanca.

La route `POST /itineraries` appelle `plan()` avec la stratégie par défaut **`personalized`**. Cette stratégie appelle [`exhaustive()`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/tourismo/planning.py), une recherche récursive d'ordres de visite sur les huit lieux du pilote. Elle écarte les visites répétées, les trajets manquants et les étapes qui dépassent le budget ou leurs fenêtres d'ouverture. Elle choisit d'abord le parcours qui compte le plus de lieux correspondant aux intérêts (ou tous les lieux si aucun intérêt n'est choisi), puis celui qui marche le moins en mètres ; l'ordre des identifiants sert à départager les égalités. Une visite sans intérêt correspondant peut figurer dans le parcours si elle reste réalisable. Aucun coefficient pondéré supplémentaire n'est appliqué dans cette stratégie.

[`opening()`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/tourismo/planning.py) consulte d'abord un horaire daté `hours`, puis les jours fermés et les fenêtres publiées `published_windows`. Quand aucune fenêtre n'est connue, le calcul peut conserver le lieu et ajoute un avertissement « Ouverture inconnue ». `confirm_access` déclenche un avertissement d'accès. Les fenêtres sont des contraintes calculatoires à partir des données du pilote, pas une garantie d'ouverture réelle.

```mermaid
flowchart TD
  Q[Préférences POST /itineraries] --> V[Valider lieux, heure et budget]
  V --> N[Lire places et paths du réseau JSON]
  N --> W[Calculer marche et fenêtres de visite]
  W --> S[Explorer les ordres compatibles]
  S --> B{Au moins une autre visite réalisable ?}
  B -- non --> F[infeasible et raison]
  B -- oui --> O[Maximiser les lieux pertinents, minimiser les mètres]
  O --> C[Vérifier ordre, budget et horaires]
  C --> R[Étapes, minutes, mètres, géométrie, avertissements]
```

La fonction [`verify()`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/tourismo/planning.py) recalcule le parcours retenu et construit `steps` avec `walk`, `wait`, `visit`, `start` et `end`. Elle concatène les géométries des trajets et renvoie `departure_position`. Les coordonnées de ces tableaux sont en **latitude, longitude** pour le client ; le GeoJSON de `/map` suit **longitude, latitude**. L'interface Leaflet affiche le tracé et garde la liste des étapes accessible si le fond de carte échoue.

## Place d'OR-Tools

Le même module contient une formulation OR-Tools `RoutingModel` pour des stratégies **alternatives** (`ortools` et `geographic`) appelables en interne. Elle emploie un véhicule, une dimension temps, des fenêtres et des pénalités de visites facultatives, avec une limite de 100 solutions et de 800 ms. **L'API publique ne sélectionne pas ces stratégies** : elle utilise la recherche exhaustive décrite ci-dessus. Les réponses métier possibles sont détaillées dans le [contrat API](api-v1.md). Une absence de solution est différente d'une erreur de schéma HTTP 422.
