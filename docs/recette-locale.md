# Recette de la version Meknès

## Tests depuis un clone neuf

Utiliser Git avec historique complet, Python 3.13 AMD64, Node 22 et le moteur Docker Linux. Depuis la racine du clone, suivre la récupération LFS du [README](../README.md). Les objets LFS des modèles de recherche sont à télécharger pour les expériences qui les demandent. Préparer un environnement Python dédié à la recette.

```powershell
py -3.13 -m venv .venv
$python = '.\.venv\Scripts\python.exe'
& $python -m pip install 'torch==2.9.1+cpu' 'torchvision==0.24.1+cpu' --index-url https://download.pytorch.org/whl/cpu
& $python -m pip install -r requirements-runtime.lock -r requirements-dev.txt -r requirements-streamlit.txt -r requirements-research.txt
& $python -m pip check
& $python -m scripts.verify_delivery
& $python -m scripts.validate_dataset
Remove-Item Env:TOURISMO_DATABASE_URL -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force tmp | Out-Null
& $python -m pytest -q -rs --basetemp=tmp/pytest-recette
npm --prefix frontend ci
npm --prefix frontend test
npm --prefix frontend run build
```

La suite générale ignore le test d’intégration PostGIS lorsqu’aucune URL de base n’est définie. Après le démarrage Docker du README, effectuer les deux contrôles dédiés depuis la même console. L’URL hôte vise la base du projet de démonstration.

```powershell
$env:TOURISMO_DATABASE_URL = "postgresql://tourismo:${password}@127.0.0.1:$($env:TOURISMO_DB_PORT)/tourismo"
try {
    & $python -m pytest -q -rs tests/test_catalog_postgis.py
} finally {
    Remove-Item Env:TOURISMO_DATABASE_URL
}
```

## Vérifier les candidats et le parcours

Les verrous [V3](../configs/vision-meknes-final.lock.json) et [V2](../configs/vision-meknes-ridge-v2.lock.json) permettent de comparer les empreintes SHA-256 des configurations et de l’encodeur. Conserver le checkout CRLF de V2 imposé par [les attributs Git](../.gitattributes).

Rejouer le parcours et l’abstention avec [les photos créditées](demo-photos.md). Relancer ensuite en V2 comme indiqué dans le [README](../README.md) et contrôler l’identité sur la route de santé. Pour le rejeu des 70 décisions V3, utiliser le fichier figé `References/validation-attendue.json` du dossier de phase 3 ou sa copie dans la livraison de phase 6.

```powershell
New-Item -ItemType Directory -Force output | Out-Null
& $python -m scripts.verify_phase2c_http --url http://127.0.0.1:18960 --config configs/vision-meknes-final.json --results (Read-Host 'Chemin vers validation-attendue.json') --report output/parite-v3.json
```

Le résultat attendu est 70 décisions, zéro divergence et HTTP 422 pour un JPEG illisible.

## Secours hors ligne

Sur le PC de soutenance, conserver ensemble les deux archives Docker de phase 6, `SHA256-images.txt` et les fichiers accompagnant `Demarrer-Release.ps1`. Suivre le `DEMARRAGE.md` de cette livraison pour restaurer le commit de soutenance. Le script charge les archives, vérifie les empreintes et démarre PostGIS et l’application. Exécuter `pwsh -NoProfile -File .\Demarrer-Release.ps1` pour V3 et ajouter `-RepliV2` pour V2.
