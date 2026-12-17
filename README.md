# Tourismo-Maroc AI · Meknès

Identifiez un monument de Meknès à partir d’une photo. La démo CPU V3 couvre huit monuments et propose une seule fiche si la reconnaissance est suffisamment certaine. En cas de doute, elle s’abstient. Le catalogue permet de consulter les huit monuments et quatre familles artisanales, puis de composer une promenade à pied selon la durée, les intérêts et les lieux choisis.

## Démarrer la démo avec Docker et PostGIS

Prévoir Git avec Git LFS, Docker avec Compose en mode Linux, PowerShell 7 et Python 3.13 pour vérifier et extraire les photos. Le premier lancement nécessite Internet pour les objets Git LFS, les images de base et les dépendances du build. La [release de soutenance](https://github.com/mehdiess44/Tourismo-Maroc-AI/tree/release/meknes-final) reste disponible pour reproduire la remise initiale.

Pour installer depuis `main`, exécuter les commandes suivantes. Pour une revue de la branche de préparation, ouvrir le clone de cette branche et commencer à la ligne `git lfs install`.

```powershell
$env:GIT_LFS_SKIP_SMUDGE = '1'
git clone --branch main https://github.com/mehdiess44/Tourismo-Maroc-AI.git Tourismo-Meknes
Remove-Item Env:GIT_LFS_SKIP_SMUDGE
Set-Location Tourismo-Meknes
git lfs install --local
git lfs pull --include='artifacts/vision.onnx,delivery/vision8/*.zip' --exclude=''
python delivery/vision8/restore.py
python -m scripts.verify_delivery
```

La restauration vérifie et extrait 349 JPEG dans `workspace-data/vision-final/images/`. Le Dockerfile vérifie l’encodeur lors de la construction. Utiliser un nom de projet et des ports libres. Garder les fichiers de secrets et le volume ensemble pour les prochains démarrages de ce projet.

```powershell
$project = 'tourismo-meknes-demo'
$secretDir = Join-Path ([IO.Path]::GetTempPath()) "$project-secrets"
New-Item -ItemType Directory -Force $secretDir | Out-Null
$env:TOURISMO_DB_PASSWORD_FILE = Join-Path $secretDir 'db-password'
$env:TOURISMO_API_DATABASE_URL_FILE = Join-Path $secretDir 'api-url'
if (!(Test-Path -LiteralPath $env:TOURISMO_DB_PASSWORD_FILE)) {
    [guid]::NewGuid().ToString('N') | Set-Content -LiteralPath $env:TOURISMO_DB_PASSWORD_FILE -Encoding ascii -NoNewline
}
$password = Get-Content -LiteralPath $env:TOURISMO_DB_PASSWORD_FILE -Raw
$dsn = "postgresql://tourismo:${password}@db:5432/tourismo"
Set-Content -LiteralPath $env:TOURISMO_API_DATABASE_URL_FILE -Value $dsn -Encoding ascii -NoNewline
$env:TOURISMO_IMAGE = 'tourismo-meknes:local'
$env:TOURISMO_APP_PORT = '18960'
$env:TOURISMO_DB_PORT = '15496'
$env:TOURISMO_VISION_CANDIDATE = '/app/configs/vision-meknes-final.json'
$compose = @('-f', 'compose.delivery.yaml', '-p', $project)

docker build -t $env:TOURISMO_IMAGE .
docker compose @compose config --quiet
docker compose @compose up -d --wait db
$env:TOURISMO_DATABASE_URL = $dsn
try {
    docker compose @compose run -T --rm --no-deps -e TOURISMO_DATABASE_URL app python -m scripts.load_postgis
} finally {
    Remove-Item Env:TOURISMO_DATABASE_URL
}
docker compose @compose up -d app
```

Ouvrir [l’application](http://127.0.0.1:18960/) et [la route de santé](http://127.0.0.1:18960/health). Attendre quelques secondes si le service charge encore. Le classificateur doit être `ridge_clip_fusion` et l’empreinte candidate doit commencer par `sha256:e089d4ab`. Suivre les [exemples de démonstration crédités](docs/demo-photos.md).

Pour revenir en V2, utiliser la même console et le même projet. L’empreinte attendue commence par `sha256:b2b69018`. Pour réactiver V3, reprendre son chemin ci-dessus et relancer la même commande Compose.

```powershell
$env:TOURISMO_VISION_CANDIDATE = '/app/configs/vision-meknes-ridge-v2.json'
docker compose @compose up -d app
```

Pour arrêter la démo en conservant la base, exécuter `docker compose @compose stop`.

## Résultats et limites

Sur le jeu de **validation** qui a servi au choix du candidat, V3 identifie correctement **35 des 50 photos connues** et rejette **20 des 20 photos hors catalogue**. La part de photos connues donnant une identification correcte atteint au minimum **50 % par monument**. Le test indépendant, la caméra sur smartphone via HTTPS et le contrôle avec un lecteur d’écran vocal restent ouverts. Les durées sont des estimations et certains horaires et accès restent à confirmer. [Rapport de validation](docs/phase2c.md) · [Réseau et limites](docs/lot-6-promenades.md)

## Développer et retrouver les données

- [Contrat API v1](docs/api-v1.md) et [OpenAPI sur l’instance locale](http://127.0.0.1:18960/docs).
- [Recette, tests et restauration](docs/recette-locale.md) · [Contribution](CONTRIBUTING.md).
- [Sources des données](docs/dataset-sources.md) · [Crédits et licences](docs/licences.md).
- [Expériences et preuves historiques](docs/recherche.md). Le démarrage de la démo utilise les candidats gelés.
