# Catalogue historique et artisanal

## Documents et identifiants

[`data/catalog.json`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/data/catalog.json) contient **12 documents** : huit monuments et quatre familles artisanales (`poterie`, `tapis`, `babouches`, `zellige`). Chaque document possède notamment `id`, `name`, `kind`, `aliases`, `facts`, `related` et `status`. Les faits portent `text`, `url`, `passage` et parfois `checked_on`. Les monuments peuvent ajouter `summary`, `history`, `architecture`, `visit_minutes`, `position`, `published_hours` et `crafts`. L'absence de certains champs ne signifie pas qu'une information a été vérifiée puis jugée négative : elle peut simplement ne pas être documentée.

[`scripts/load_postgis.py`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/scripts/load_postgis.py) copie les documents dans la table `entities`, avec `id` texte, `position` entier pour l'ordre, `document` JSONB et `location` de type `geometry(Point,4326)` lorsque le lieu a des coordonnées. [`store.catalog()`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/tourismo/store.py) lit ces documents en base dans la livraison Compose ; sans URL de base et hors mode obligatoire, il lit le JSON du dépôt. Les routes `GET /catalog` et `GET /entities/{identifier}` exposent les fiches. Le filtre serveur `q` compare noms et alias après suppression des accents ; `kind` limite à `monument` ou `artisanat`.

## Exemple : Bou Inania et zellige

La fiche `bou-inania` comprend `related: ["zellige"]` et un objet `crafts` avec `id: "zellige"`, `type: "decor"` et une URL de [notice source](https://visit-meknes.com/fr/portfolio/medersa-bou-inania/). La fiche `zellige` renvoie à `bou-inania` et `dar-jamai` par `related`. La présence de zelliges est ainsi un **décor attesté** pour la médersa ; `related` sert aussi à la navigation entre fiches. Elle ne prouve pas l'existence d'un atelier actif sur place. Les types possibles de `crafts` sont `decor`, `objet` et `atelier`, chacun avec une source.

[`Heritage.tsx`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/frontend/src/Heritage.tsx) charge la fiche, présente les faits et leurs liens source, puis affiche les liens artisanaux documentés. Si `crafts` est vide, l'interface indique que la présence sur place n'est pas documentée. Elle propose de vérifier les horaires lorsqu'ils manquent. Les fiches du catalogue restent accessibles si la reconnaissance photo s'abstient.

Les textes de synthèse reprennent des faits attribués dans la fiche ; les crédits et droits des photos, des textes sources et du réseau se lisent séparément dans [sources](dataset-sources.md) et [licences](licences.md).
