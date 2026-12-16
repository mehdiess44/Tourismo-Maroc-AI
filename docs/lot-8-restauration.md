# Lot 8 · Export et restauration PostGIS

## Export de B restauré le 1er décembre

Le fichier `tourismo-lot8-b.dump` reçu de B fait 9 693 octets. Le SHA-256 obtenu avant et après copie dans le conteneur est `52ad3009b40a6998ec2aeaa174b5649962a72b2619201e61974c99d923420abb`. Le sommaire de l’archive indique CUSTOM et pg_dump 17.5. Sur le PC A, le projet isolé `tourismo-revue-599affb` a servi la base `tourismo_restore` sur le port 15489. La vérification de vacuité a précédé la restauration transactionnelle. PostgreSQL 17.5 et PostGIS 3.5.2 ont restitué les 12 documents et huit points attendus. L’API a relu la base avant tout import de catalogue. [Identifiants, coordonnées et témoins HTTP](../data/lot-8/restauration-b-sur-a.json)

Pour reproduire le contrôle de charge et de confidentialité après restauration, choisir le nom du conteneur dédié et un dossier de sortie neuf. Le script utilise le port local publié par ce conteneur et démarre son worker de mesure sur le port 18881.

```powershell
& $python -m scripts.lot8_recette_b --container tourismo-revue-599affb-db-1 --database tourismo_restore --member a --output-dir output/lot-8/rejeu-a
```

## Remise attendue de B

B transmet l’export brut, le SHA de la version testée, sa commande pg_dump, le format, le SHA-256, les versions PostgreSQL et PostGIS et les 12 identifiants attendus. Il joint les empreintes du modèle, de la galerie, du réseau et du GeoJSON des rues. La base contient les fiches et les positions PostGIS. Les fichiers de la promenade et de la vision sont récupérés séparément depuis la version livrée.

## Procédure sur une base neuve

Depuis la racine du dépôt, reprendre les variables de configuration du README. Choisir un projet Compose distinct, un port libre et un volume neuf. Dans la procédure suivante, A utilise 15483 pour la restauration et une archive de test issue de sa base d’installation.

```powershell
$env:TOURISMO_DB_PORT = '15483'
docker compose -p tourismo-lot8-restauration up -d db
docker compose -p tourismo-lot8-restauration exec -T db pg_isready -U tourismo -d tourismo
docker compose -p tourismo-lot8-restauration exec -T db createdb -U tourismo -T template0 -O tourismo tourismo_restore
docker compose -p tourismo-lot8-restauration exec -T db psql -X -v ON_ERROR_STOP=1 -U tourismo -d tourismo_restore -c "SELECT to_regclass('public.entities') IS NULL AND to_regnamespace('tiger') IS NULL AS destination_vierge;"
```

Exécuter createdb après la confirmation de pg_isready. La base doit être issue de template0. La base par défaut de l’image PostGIS peut déjà contenir le schéma tiger, qui entre en conflit avec un export complet. Vérifier que destination_vierge vaut true avant de poursuivre. Vérifier l’empreinte annoncée avant de copier l’export. La commande Compose cp préserve les octets d’une archive binaire sous PowerShell.

```powershell
$export = 'output/lot-8/recette-a.dump'
Get-FileHash -Algorithm SHA256 -LiteralPath $export
docker compose -p tourismo-lot8-restauration cp $export db:/tmp/tourismo.dump
docker compose -p tourismo-lot8-restauration exec -T db pg_restore --exit-on-error --single-transaction --no-owner --no-privileges -U tourismo -d tourismo_restore /tmp/tourismo.dump
```

Pour un export SQL, copier le fichier sous /tmp/tourismo.sql avec Compose cp et utiliser psql -X -v ON_ERROR_STOP=1 --single-transaction -U tourismo -d tourismo_restore -f /tmp/tourismo.sql avec le même projet Compose. Demander un export compatible avec une base neuve si le fichier contient des commandes de changement de base, des propriétaires absents ou des extensions incompatibles. Conserver le brut et le message d’erreur en cas d’échec.

Pour la répétition de A, le fichier a été créé puis copié depuis le conteneur source avec les commandes suivantes.

```powershell
New-Item -ItemType Directory -Force 'output/lot-8' | Out-Null
docker compose -p tourismo-lot8-a exec -T db pg_dump -U tourismo -d tourismo -Fc --file=/tmp/recette-a.dump
docker compose -p tourismo-lot8-a cp db:/tmp/recette-a.dump output/lot-8/recette-a.dump
```

## Vérifications après restauration

- Connecter FastAPI à la base tourismo_restore sur 127.0.0.1:15483 avec le mot de passe du projet de restauration. Lire /health, /catalog et /entities/{id} pour chaque identifiant. Vérifier le fait sur la place El Hédim dans Bab Mansour et le lien Zellige → Dar Jamaï.
- Vérifier les huit identifiants de /places et comparer leurs coordonnées aux points du réseau. Contrôler en SQL les 12 fiches et les huit géométries monumentales en SRID 4326. Les positions du réseau sont en latitude, longitude. ST_X et ST_Y lisent respectivement longitude et latitude.
- Conserver les réponses et les versions. Pendant cette vérification, la base est alimentée par l’export restauré. Lancer l’import du catalogue écraserait la preuve de son contenu initial.
