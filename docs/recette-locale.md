# Recette locale Docker et PostGIS

Depuis la racine du dépôt, dans PowerShell, préparer Python 3.13, Git LFS et le moteur Linux de Docker. Les dépendances de recette sont décrites dans le [README](../README.md). Vérifier que les ports locaux 15496, 18960 et 18961 sont libres.

Pour essayer la branche de finalisation avant son intégration, récupérer la branche de tête indiquée sur la pull request avec `git fetch origin <branche>`, puis sélectionner le commit à tester avec `git switch --detach FETCH_HEAD`.

```powershell
git lfs pull --include=artifacts/vision.onnx --exclude=
$python = '.\.venv\Scripts\python.exe'
& $python -m scripts.verify_delivery
if ($LASTEXITCODE -ne 0) { throw 'Artefacts incorrects' }
docker build -t tourismo-recette:local .
if ($LASTEXITCODE -ne 0) { throw 'Image non construite' }
$image = docker image inspect tourismo-recette:local --format '{{.Id}}'
& $python -m scripts.delivery_recipe --image $image --project tourismo-recette-locale --output output/recette-locale
if ($LASTEXITCODE -ne 0) { throw 'Consulter la sortie et le rapport de recette' }
```

Utiliser un nom de projet et un dossier de sortie neufs pour chaque répétition. La recette crée un volume dédié, importe 12 fiches et contrôle les huit points SRID 4326. Le service HTTP dispose d’un compte de lecture. Le script restaure aussi un export dans une base distincte et vérifie les reprises après indisponibilité du modèle et de PostGIS.

Pour libérer les ports avant une répétition tout en conservant le volume précédent, arrêter les deux conteneurs de cette recette. Avec le nom de projet utilisé dans l’exemple, la commande est `docker stop tourismo-recette-locale-app-1 tourismo-recette-locale-db-1`. Adapter les deux noms si le projet précédent portait un autre nom.

La démonstration locale s’ouvre sur `http://127.0.0.1:18960`. Les résultats, le contrat OpenAPI observé et l’export se trouvent dans le dossier de sortie. La [procédure du lot 8](lot-8-restauration.md) décrit également la restauration manuelle.

Le pilote photo couvre Bab Mansour et Héri es-Souani. Les quatre familles artisanales restent accessibles par le catalogue. Sur le test visuel historique, le premier candidat est correct pour 9 photos connues sur 9, le seuil en accepte 2 et l’unique photo inconnue est rejetée. Ces chiffres correspondent à ce jeu de test.

La qualification de l’hébergement, la reproduction indépendante sur le PC B et les arbitrages métier restent ouverts. Les arbitrages portent sur le périmètre photo, le registre des images, Q12 et Q13 ainsi que les accès Agdal, Qara et Héri es-Souani.
