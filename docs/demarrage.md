# Démarrer depuis un clone neuf

Cette procédure reprend les commandes du [README du dépôt](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/README.md). Elle a été employée sur le PC B avec Docker Desktop et PostGIS. Prévoir Git et Git LFS, Docker Desktop avec moteur Linux et Compose, PowerShell 7, Python 3.13, Internet au premier lancement, ainsi que des ports 18960 et 15496 libres.

## Cloner et restaurer les ressources

Dans PowerShell, depuis le dossier qui recevra le clone :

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

Le clone récupère le code ; Git LFS restaure le modèle ONNX et les deux archives. `restore.py` contrôle et extrait **349 JPEG** dans `workspace-data/vision-final/images/` (256 stricts et 93 de réserve). `verify_delivery` vérifie l'empreinte du modèle et les ressources livrées. Une erreur d'empreinte ou un objet LFS absent doit être résolu avant de construire l'image.

## Construire et charger PostGIS

Conserver les deux fichiers de secret et le volume du projet pour les prochains démarrages. Depuis la racine du clone, dans la même console :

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

Le build doit se terminer sans erreur et vérifier l'encodeur. `config --quiet` doit retourner le code 0. `up --wait db` attend une base saine. Le chargeur PostGIS doit retourner le code 0, puis `up -d app` démarre l'application. La base utilise le volume nommé de ce projet Compose.

## Vérifier le service

```powershell
Invoke-RestMethod http://127.0.0.1:18960/health
```

Attendre quelques secondes si le modèle charge encore. La réponse attendue contient `status: ok`, `vision_configured: true`, `network_ready: true` et, pour V3, `vision.classifier: ridge_clip_fusion` avec `vision.candidate_version` commençant par `sha256:e089d4ab`. Ouvrir ensuite `http://127.0.0.1:18960/` et suivre la [démonstration](demo-photos.md). Les routes exactes figurent dans le [contrat API](api-v1.md).
