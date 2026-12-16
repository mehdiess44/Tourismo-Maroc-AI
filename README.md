# Tourismo AI · Pilote de Meknès

La [recette locale Docker et PostGIS](docs/recette-locale.md) explique comment construire l’image, vérifier les artefacts, importer le catalogue et tester la restauration. Le guide ci-dessous décrit aussi le lancement natif de React et Streamlit sous Windows.

Explorez 8 monuments et 4 familles artisanales, ouvrez les sources des fiches et calculez une promenade à pied. Le pilote CPU propose au plus une fiche pour Bab Mansour ou Héri es-Souani. Les objectifs de couverture restent hors de portée sur le test actuel. Voir [les mesures](docs/vision-evaluation.md), [le contrat v1](docs/api-v1.md) et [la livraison backend](docs/backend-delivery.md). Le catalogue manuel donne accès aux 12 fiches.

Ce guide décrit l’installation locale sous Windows avec PowerShell. La remise rassemble les versions testées, les preuves et l’état des deux clients. [Rapport de remise](docs/lot-8-remise.md) · [Contrat de l’API](docs/lot-8-api.md) · [Restauration PostGIS](docs/lot-8-restauration.md)

## 1. Prérequis et récupération

Préparer Python 3.13 AMD64, Node 22 et npm, Git avec Git LFS, Docker avec Compose et un moteur Docker Linux démarré. Compter **au moins 5 Gio libres pour commencer sur un PC**. Le premier lancement récupère le dépôt Git, le modèle ONNX de 89 Mo, les dépendances Python et npm, ainsi que l’image PostGIS. Les tests de recherche ajoutent notamment PyTorch et torchvision CPU. Docker et les caches de paquets utilisent leur propre espace disque.

Cloner une copie neuve. Pour une recette à deux, remplacer la révision de la branche par le SHA complet annoncé dans la remise avec git switch --detach suivi de ce SHA. Relever ensuite la sortie de git rev-parse HEAD.

```powershell
$env:GIT_LFS_SKIP_SMUDGE = '1'
git clone https://github.com/mehdiess44/Tourismo-Maroc-AI.git Tourismo-Maroc-AI
Set-Location Tourismo-Maroc-AI
git rev-parse HEAD
Remove-Item Env:GIT_LFS_SKIP_SMUDGE
git lfs install --local
git lfs pull --include=artifacts/vision.onnx --exclude=
Get-FileHash artifacts/vision.onnx,artifacts/vision.json -Algorithm SHA256
```

| Fichier | SHA-256 de la configuration testée |
| --- | --- |
| artifacts/vision.onnx | 583fd1110a514667812fee7d684952aaf82a99b959760c8d7dca7e0ab9839299 |
| artifacts/vision.json | c8ee0a6dd01d3d7c9692b66ff6cebdc9adbbe01f279bdb4321a1654c7821e3db |

Si un fichier ONNX pèse quelques centaines d’octets, Git LFS doit encore récupérer le binaire. Le téléchargement ciblé évite de récupérer les modèles expérimentaux du lot 4. Vérifier les empreintes avant de poursuivre. Les fichiers LFS de recherche sont nécessaires uniquement pour les essais qui les utilisent explicitement.

## 2. Installer et compiler

```powershell
py -3.13 -m venv .venv
$python = '.\.venv\Scripts\python.exe'
& $python -m pip install -r requirements-dev.txt -r requirements-streamlit.txt
& $python -m pip check
npm --prefix frontend ci
npm --prefix frontend test
npm --prefix frontend run build
```

Pour **la suite Python complète**, préparer aussi les dépendances de recherche. Sur le PC A, l’environnement de test neuf a installé la paire CPU avant les autres fichiers de dépendances.

```powershell
& $python -m pip install 'torch==2.9.1+cpu' 'torchvision==0.24.1+cpu' --index-url https://download.pytorch.org/whl/cpu
& $python -m pip install -r requirements-dev.txt -r requirements-streamlit.txt -r requirements-research.txt
& $python -m pip check
Remove-Item Env:TOURISMO_DATABASE_URL -ErrorAction SilentlyContinue
& $python -m pytest -q
```

## 3. Créer la base locale et démarrer FastAPI

Dans la console PowerShell où l’API tournera, préparer un mot de passe propre à ce projet. Le modèle de configuration indique les mêmes variables. Garder les valeurs réelles dans la session ou un fichier local ignoré par Git. Conserver le même mot de passe tant que le volume Docker de ce projet est utilisé. L’image PostGIS applique ce mot de passe lors de la création initiale du volume.

```powershell
$env:TOURISMO_DB_PASSWORD = [guid]::NewGuid().ToString('N')
$env:TOURISMO_DB_PORT = '15482'
$env:TOURISMO_DATABASE_URL = "postgresql://tourismo:$($env:TOURISMO_DB_PASSWORD)@127.0.0.1:$($env:TOURISMO_DB_PORT)/tourismo"
docker compose -p tourismo-lot8-a up -d db
docker compose -p tourismo-lot8-a exec -T db pg_isready -U tourismo -d tourismo
& $python -m scripts.load_postgis
& $python -m uvicorn tourismo.api:app --host 127.0.0.1 --port 18880 --workers 1
```

Attendre que pg_isready annonce que les connexions sont acceptées avant l’import. L’import synchronise le catalogue et retire de la table les fiches absentes du fichier. Vérifier que l’URL cible bien la base dédiée. Si le port 15482 est occupé, choisir un port libre et reconstruire l’URL avant de démarrer Compose. Si le mot de passe est refusé avec un volume existant, utiliser les paramètres initiaux de ce volume ou créer un projet Docker de recette avec un nouveau nom.

## 4. Ouvrir les deux clients et vérifier le pilote

Depuis une seconde console ouverte à la racine du dépôt, lancer Streamlit. Une compilation React réussie permet à FastAPI de servir le client sur le port 18880.

```powershell
$python = '.\.venv\Scripts\python.exe'
$env:TOURISMO_API_URL = 'http://127.0.0.1:18880'
& $python -m streamlit run streamlit_app.py --server.address=127.0.0.1 --server.port=18581 --server.headless=true --browser.gatherUsageStats=false
```

- [API et OpenAPI](http://127.0.0.1:18880/docs) · [État de l’API](http://127.0.0.1:18880/health) · [React](http://127.0.0.1:18880/) · [Streamlit](http://127.0.0.1:18581/)
- Vérifier que /catalog affiche **12 fiches** et que /places compte **8 lieux**. Choisir une photo autorisée de Bab Mansour. La photo commons-152724069 et sa licence sont dans le manifeste du lot 4. Vérifier la fiche confirmée et sa source, puis ouvrir une promenade depuis la fiche. [Manifeste](data/lot-4/manifest.json) · [Demande et témoins](data/lot-6/recette-http-a.json)
- Consulter le statut actuel des contributions et les parcours de remise dans le rapport. Pour arrêter les serveurs, utiliser Ctrl+C dans leurs consoles. Arrêter ensuite la base avec docker compose -p tourismo-lot8-a stop db. Le volume conserve la base. [État de la remise](docs/lot-8-remise.md)

Le réseau est un pilote et les durées sont des estimations. Une ouverture inconnue concerne les horaires. Les réserves d’accès à Agdal, Qara et Héri es-Souani concernent les entrées et passages piétons. [Rapport réseau](docs/lot-6-promenades.md) · [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
