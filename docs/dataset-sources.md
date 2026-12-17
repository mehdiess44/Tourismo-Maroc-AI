
# Sources des données

## Catalogue

Le [catalogue](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/data/catalog.json) contient huit monuments et quatre familles artisanales. Les fiches indiquent leurs sources, dont Visit Meknès, la Fondation Nationale des Musées et le ministère chargé de la culture.

Chaque fait porte une URL, un passage de référence et, lorsqu'il est renseigné, une date de contrôle. Les relations documentées entre monuments et artisanat sont détaillées dans le [catalogue technique](catalogue.md). Le champ `published_hours` reprend une information publiée ; il ne remplace pas la vérification d'ouverture au moment de la visite.

## Réseau piéton

Les [rues GeoJSON](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/data/streets.geojson) et le [réseau de promenade](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/data/network.json) dérivent des données OpenStreetMap. Les distances et durées sont indicatives. Les horaires et l’accès réel aux lieux sont à vérifier avant la visite. [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)

Le script [`prepare_network.py`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/scripts/prepare_network.py) prépare un graphe de rues praticables à pied et les chemins entre lieux ; la [page de planification](planification.md) décrit les filtres, les distances et les limites. Les coordonnées du GeoJSON suivent longitude, latitude ; les positions et polylignes internes du réseau suivent latitude, longitude.

## Photos

Le [manifeste du corpus](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/data/vision-final/manifest.json) identifie les images et leurs empreintes. Le [fichier d’attribution](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/data/vision-final/attribution.csv) indique la source, l’auteur, la licence et les modifications pour chaque photo restaurée. Les [photos de test](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/data/pilot-manifest.json) disposent de leur propre registre. Les variantes de Bab Mansour de 2018, de Dar Jamaï et du zellige de Meknès sont redimensionnées. Les exemples du [guide de démonstration](demo-photos.md) proviennent du corpus de validation.

Le [manifeste Phase 2c](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/data/vision-final/phase2c-training-manifest.json) identifie les 162 références d'entraînement V3 sans déplacer la validation ni le test stricts. La [page Données et entraînement](donnees-entrainement.md) compare précisément les partitions, les archives restaurées et le test encore ouvert.

Voir les [crédits et licences](licences.md) pour les conditions de réutilisation.
