# Infrastructure Docker et PostGIS

## Ressources livrées

La [procédure canonique depuis un clone neuf](demarrage.md) reste le point de départ. Git LFS fournit `artifacts/vision.onnx` et les deux archives de photos ; [`delivery/vision8/restore.py`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/delivery/vision8/restore.py) vérifie les archives et extrait 349 JPEG. [`scripts/verify_delivery.py`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/scripts/verify_delivery.py) vérifie la taille et le SHA-256 du modèle ONNX et de `vision.json`. La construction du site MkDocs n'utilise aucune de ces ressources.

Le [`Dockerfile`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/Dockerfile) utilise une étape Node 22 pour `npm ci` et le build React, puis une image Python 3.13 qui installe [`requirements-runtime.lock`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/requirements-runtime.lock), copie le backend, les données et les artefacts, puis lance Uvicorn avec **un worker**. Le serveur sert l'interface compilée sur `/` et l'API sur la même origine.

[`compose.delivery.yaml`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/compose.delivery.yaml) définit `db` et `app`. `db` utilise l'image PostgreSQL 17/PostGIS 3.5, expose par défaut `127.0.0.1:15496`, conserve ses données dans `delivery-db` et vérifie `pg_isready`. `app` attend que la base soit saine, expose par défaut `127.0.0.1:18960` vers le port interne 8000, est en lecture seule et dispose d'un espace temporaire limité. Les ports sont liés à la boucle locale, pas à toutes les interfaces.

## Configuration et secrets

`TOURISMO_IMAGE` désigne l'image locale à exécuter ; `TOURISMO_APP_PORT` et `TOURISMO_DB_PORT` peuvent déplacer les ports hôtes. `TOURISMO_VISION_CANDIDATE` sélectionne le candidat V3 ou V2. Compose monte les fichiers désignés par `TOURISMO_DB_PASSWORD_FILE` et `TOURISMO_API_DATABASE_URL_FILE` comme secrets. L'application lit la seconde valeur via `TOURISMO_DATABASE_URL_FILE` à l'intérieur du conteneur et `TOURISMO_REQUIRE_DATABASE=1` impose la présence de la connexion. Ne consignez pas les valeurs des secrets dans un rapport ou dans Git.

[`scripts/load_postgis.py`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/scripts/load_postgis.py) active l'extension PostGIS et charge les 12 documents du catalogue, leurs positions et leurs points `geometry(Point,4326)`. La commande figure **une seule fois** dans le [démarrage](demarrage.md) ; il n'est pas nécessaire de la relancer pour une consultation ou une reconstruction de la documentation. Le réseau piéton reste dans des fichiers JSON et GeoJSON de l'image applicative.

## Contrôler et reprendre

Depuis la même console PowerShell et avec les variables établies par le [guide de démarrage](demarrage.md), `docker compose @compose ps` montre l'état des services et `Invoke-RestMethod http://127.0.0.1:18960/health` vérifie le catalogue, le réseau et l'identité du classifieur. Pour suspendre sans supprimer le volume ni les secrets :

```powershell
docker compose @compose stop
docker compose @compose up -d --wait db
docker compose @compose up -d app
```

Si Compose signale une variable de secret absente, rétablir dans la console les chemins des deux fichiers existants. Si `db` n'est pas sain, vérifier son état et ses journaux avec `docker compose @compose ps` et `docker compose @compose logs db`. Si `/health` ne donne pas l'identité V3 attendue, comparer `TOURISMO_VISION_CANDIDATE` au [chemin V3 du démarrage](demarrage.md) et vérifier les objets LFS et le verrou du candidat. Un port occupé demande de choisir un autre port hôte avant le lancement. Le [retour en V2](demo-photos.md#revenir-en-v2) change uniquement la configuration candidate utilisée par `app`.
