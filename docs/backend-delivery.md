# Livraison backend du 16 décembre 2026

Branche `feat/meknes-api` créée dans un clone indépendant depuis `950838c2e2462cf2200310de410a0443c5e12531`. Le frontend reste inchangé. La branche est destinée à la recette du binôme.

## État de départ et changements

La référence proposait jusqu’à trois suggestions, même en cas d’incertitude. L’import JSONB existant conserve déjà les champs supplémentaires et les points PostGIS en SRID 4326. Le réseau contient des chemins piétons issus d’OpenStreetMap et des durées estimées. Les horaires par date étaient vides. Le chargement LFS a été vérifié pour le binaire de production. Les deux modèles expérimentaux sous workspace-data restent des pointeurs dans le clone.

- [Contrat de l’API](api-v1.md) avec fiche unique, rejet, erreurs HTTP et promenade. Streamlit efface les suggestions en cas de doute et reprend le monument choisi comme départ et arrivée.
- [Mesures et collecte](vision-evaluation.md) avec galerie reproductible à deux classes. L’autorisation des six autres classes et une campagne indépendante restent nécessaires.
- Les huit fiches et le réseau partagent noms, positions, intérêts et durées. Les sources figurent sur chaque fait. [Bou Inania](https://visit-meknes.com/fr/portfolio/medersa-bou-inania/) et [Dar Jamaï](https://fnm.ma/museums/37) documentent le zellige comme décor. Aucune preuve retenue d’un atelier en activité ou d’un objet des quatre familles exposé sur ces sites. Le musée de la poterie proche de [Bab El Khemis](https://visit-meknes.com/fr/portfolio/bab-el-khemis/) est un autre lieu.
- Relancer `python -m scripts.load_postgis` sur la base dédiée après mise à jour. L’import synchronise les douze fiches et retire les identifiants absents. La base PostgreSQL existante ne se met pas à jour par simple déploiement du code.

## Promenades

Pour huit sites, au plus 13 700 préfixes ordonnés, préfixe vide inclus, couvrent les permutations des sept autres lieux. Le moteur essaie chaque suite sans répétition et arrête une branche si le déplacement ou la visite dépasse le budget ou les fenêtres. À chemin fixé, avancer chaque visite au premier créneau possible laisse au moins autant de temps pour les étapes suivantes, puisque l’attente est autorisée et les durées fixes. Chaque préfixe peut se terminer dès que les contraintes, le retour ou l’arrivée et une autre visite sont satisfaits.

Une visite est pertinente si elle partage au moins un intérêt ou si aucun filtre n’est demandé. Le classement maximise ce nombre, minimise les minutes de marche arrondies au supérieur par tronçon, puis compare les suites d’identifiants. Les visites imposées aux extrémités sont constantes entre solutions. Le contrôle final recalcule horaires, durée, distance et obligations. L’optimalité porte sur ce modèle discret et les chemins fournis. Les temps de marche et de visite réels restent estimatifs.

La commande `python -m scripts.compare_routes` compare à l’heuristique OR-Tools historique avec contrôle de visite supplémentaire. Le 23 décembre à 10 h, avec histoire et architecture, les 144 combinaisons de huit départs, six durées et trois vitesses donnent 94 objectifs égaux et 50 meilleurs résultats pour la recherche exhaustive. Les deux méthodes trouvent 144 parcours. La recherche exhaustive prend 3,58 ms en médiane, 21,51 ms au maximum, réseau en mémoire. Les pénalités OR-Tools ne garantissent pas l’ordre des objectifs. La méthode exhaustive est retenue pour cette taille de catalogue. Un test indépendant énumère les permutations sur un cas de référence.

Les exceptions datées priment sur les horaires indicatifs. Dar Jamaï ferme le mardi selon la FNM. L’ouverture de Bab El Khemis reste inconnue. Les accès à Agdal, Héri es-Souani et Qara restent à confirmer sur place. Les fêtes et fermetures exceptionnelles ne sont pas suivies en temps réel. Le budget doit tenir dans la journée locale et éviter les changements d’heure. Les distances excluent le trajet initial de l’utilisateur. [Origine du réseau et limites](lot-6-promenades.md) · [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright).

## Recette et intégration

Python 3.13.3, environnement existant et dépendances de recherche. Référence à 102 tests réussis après sélection d’un répertoire temporaire accessible. Commandes depuis le clone avec Git LFS et l’environnement du README.

```powershell
git lfs pull --include=artifacts/vision.onnx --exclude=
python -m pip check
python -m scripts.verify_delivery
python -m pytest -q --basetemp=tmp/pytest-recette
python -m uvicorn tourismo.api:app --host 127.0.0.1 --port 18880
```

Utiliser un sous-répertoire temporaire neuf réservé à pytest. La suite locale a donné 279 succès, un test PostGIS ignoré sans connexion et quatre avertissements de dépréciation Starlette et SWIG. Aucun conflit pip. Les tests Streamlit utilisent AppTest. La recette Docker a validé `docker compose config --quiet`, la construction du Dockerfile, l’import dans PostGIS 17-3.5 et les deux tests de `tests/test_catalog_postgis.py` avec TOURISMO_DATABASE_URL. Vérification dans le conteneur applicatif avec la base temporaire, douze fiches, huit lieux, CPUExecutionProvider et boucle de deux heures depuis Bou Inania, 2 068,37 m. Le décalage calculé avec tzdata 2026.6 pour cette date est +00:00. Le volume temporaire a été supprimé.

Pour la recette React, utiliser la cible locale de l’API dans le proxy de développement. Tester les deux fichiers JPEG de validation dans `workspace-data/lot-4/images`. Avec commons-152724069, ouvrir bab-mansour. Avec commons-92840564, vider la suggestion et proposer une reprise de photo. Ouvrir ensuite bou-inania depuis le catalogue, vérifier le lien zellige et transmettre son identifiant à la promenade. Vérifier le retour au départ et la somme des temps. La compilation Docker a utilisé le frontend de référence. L’intégration avec la branche React parallèle reste à vérifier par le binôme.
