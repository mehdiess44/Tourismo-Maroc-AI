# API v1 du guide de Meknès

Le client enchaîne photo, identification, fiche et artisanat, puis préférences et promenade. Il conserve l’identifiant du monument et le transmet dans `departure`. Le serveur ne mémorise aucune photo entre les requêtes. Le catalogue manuel reste accessible.

| Route | Réponse |
| --- | --- |
| GET /health | status, vision_configured et network_ready. La présence des fichiers ne garantit pas le chargement ONNX. |
| GET /catalog | Tableau de fiches. Filtres facultatifs q et kind (monument ou artisanat). |
| GET /entities/{identifier} | Fiche ou HTTP 404. |
| GET /places | Dictionnaire indexé par identifiant, avec position, minutes, intérêts et horaires. |
| GET /map | FeatureCollection GeoJSON en longitude, latitude. |
| POST /recognitions | Photo multipart et décision unique. |
| POST /itineraries | Requête JSON et résultat du calcul. |

Une panne PostgreSQL retourne HTTP 503 pour les routes qui consultent le catalogue. Les erreurs de validation FastAPI retournent HTTP 422 avec detail.

## Photo

Envoyer `kind=monument` et le fichier `photo` en multipart/form-data, avec Content-Length. Le navigateur construit le séparateur multipart. JPEG, PNG et WebP sont admis jusqu’à 5 Mio et 16 000 000 pixels. HTTP 413 indique un dépassement en octets, 422 un format ou une résolution invalide et 411 une longueur absente. Le formulaire complet dispose de 64 Kio supplémentaires.

Les trois décisions métier utilisent HTTP 200. Voici une réponse de validation mesurée.

```json
{
  "status": "candidate",
  "model_version": "sha256:583fd1110a514667812fee7d684952aaf82a99b959760c8d7dca7e0ab9839299",
  "candidates": [{"id":"bab-mansour","score":2.044370525091064,"rank":1}],
  "candidate_version": "sha256:e089d4abcc7108e3e88278dbbed7ebef0797ff8b28c93ac5ea6e1d18a8e689bb",
  "classifier": "ridge_clip_fusion",
  "score_type": "standardized_fusion"
}
```

- **candidate** contient exactement un élément. Ouvrir sa fiche. Le score dépend du classificateur. Le mode historique fournit une similarité cosinus CLIP. Les candidats ajoutent `score_type` et `candidate_version`. Le type `standardized_fusion` combine les scores Ridge et CLIP et peut dépasser 1. Ces scores ne sont pas des probabilités.
- **uncertain** conserve la version ONNX et renvoie un tableau vide. Demander une autre photo sans afficher de suggestion.
- **unavailable** renvoie une version nulle et un tableau vide. Proposer le catalogue manuel.

La forme des réponses est conservée. Le nombre de résultats change intentionnellement. Effacer la décision précédente avant chaque essai. L’ancien type artisanat reste accepté, sans référence dans cette galerie.

## Fiches

Conserver id, name, kind, aliases, interests, facts, related et status. Chaque fait fournit text, url, passage et checked_on. Les monuments ajoutent summary, history, architecture, visit_minutes, position et crafts. Les textes de synthèse sont aussi dans facts pour leur attribution. Éviter de les afficher deux fois. Les horaires publiés sont facultatifs. La durée est une estimation du pilote.

```json
{"id":"zellige","type":"decor","source":"https://visit-meknes.com/fr/portfolio/medersa-bou-inania/"}
```

Les types decor, objet et atelier désignent respectivement un savoir-faire architectural, une pièce de collection et un atelier en activité. Un tableau vide signifie que le lien reste à documenter.

## Promenade

```json
{
  "departure":"bou-inania", "arrival":"bou-inania",
  "day":"2026-12-23", "start":"10:00", "hours":2, "speed":4,
  "interests":["histoire","architecture"], "required":[]
}
```

Omettre arrival pour revenir au départ. L’heure locale Africa/Casablanca est donnée à la minute, sans décalage. Les dates ISO des étapes portent le décalage calculé. Le budget entier va de 1 à 6 heures et la vitesse de 3 à 5 km/h par pas de 1, avec 4 par défaut. Les intérêts admis sont histoire, architecture, artisanat et musees. Les deux tableaux sont facultatifs. Un départ ou une arrivée constituent une visite uniquement si leur identifiant figure dans required. Un départ imposé est visité une seule fois au début. La marche vers le départ est exclue.

**ok** fournit minutes, meters, geometry, departure_position, warnings et steps. Chaque étape donne id, name, position, walk, wait, visit, start, end et reason. Les durées sont en minutes. start suit l’attente et end termine la visite. La dernière étape peut représenter le seul déplacement final avec visit égal à zéro. Le tracé et les positions suivent l’ordre latitude, longitude. Afficher les réserves d’accès et d’ouverture.

Les échecs métier utilisent HTTP 200 avec status, reason, steps et warnings, les deux tableaux étant vides. Les statuts sont infeasible (contraintes impossibles), no_solution (interruption), unavailable (réseau absent ou illisible), invalid (lieu ou heure incompatible) et invalid_solution (échec de vérification). Une requête hors schéma, par exemple sept heures, retourne HTTP 422.

Dans le mode candidat, `GET /health` fournit le classificateur et les empreintes de la configuration et de CLIP. Un chemin candidat invalide empêche le démarrage. En mode historique, les champs du candidat sont absents.

## Référence par route

Le schéma publié par l'instance locale est disponible à `GET /openapi.json` et dans l'interface `/docs`. Il déclare sept routes métier ; les réponses JSON détaillées ci-dessous reprennent [`tourismo/api.py`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/tourismo/api.py), le modèle [`Trip`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/tourismo/planning.py) et des lectures de l'instance V3 locale. FastAPI décrit formellement les entrées et les HTTP 422 ; plusieurs réponses n'ont pas de modèle Pydantic de sortie déclaré. Leur forme est donc déterminée par le code et les données.

### `GET /health`

Aucun paramètre. La route lit le catalogue puis signale sa disponibilité, celle des fichiers de vision et du réseau. Avec V3, elle ajoute l'objet `vision` ; sa présence ne prouve pas qu'une photo quelconque sera reconnue.

```json
{"status":"ok","vision_configured":true,"network_ready":true,"vision":{"candidate_version":"sha256:e089d4abcc7108e3e88278dbbed7ebef0797ff8b28c93ac5ea6e1d18a8e689bb","classifier":"ridge_clip_fusion","score_type":"standardized_fusion","model_version":"sha256:583fd1110a514667812fee7d684952aaf82a99b959760c8d7dca7e0ab9839299"}}
```

`GET /health` renvoie HTTP 503 si la base est inaccessible ou si la configuration candidate ne peut plus être chargée. Le client peut l'utiliser pour le diagnostic, sans en faire une étape obligatoire avant chaque autre appel.

### `GET /catalog` et `GET /entities/{identifier}`

`GET /catalog?kind=monument&q=Bab%20Mansour` filtre le tableau par type (`monument` ou `artisanat`) et par nom ou alias, sans sensibilité à la casse ni aux accents. Les deux paramètres sont facultatifs ; sans filtre, la réponse contient les 12 fiches. Une recherche sans résultat renvoie `[]` avec HTTP 200. Un type hors liste donne HTTP 422. Exemple de réponse à `GET /catalog?kind=monument&q=introuvable` :

```json
[]
```

`GET /entities/bou-inania` prend un identifiant **obligatoire dans le chemin** et renvoie le document complet de la fiche. L'extrait suivant montre des champs réellement présents ; les autres champs sont décrits plus haut dans cette page et dans le [catalogue](catalogue.md).

```json
{"id":"bou-inania","name":"Médersa Bou Inania de Meknès","kind":"monument","related":["zellige"],"crafts":[{"id":"zellige","type":"decor","source":"https://visit-meknes.com/fr/portfolio/medersa-bou-inania/"}],"visit_minutes":25}
```

Cet objet est un **extrait**, pas une réponse JSON complète de `/entities`. Un identifiant absent renvoie HTTP 404 avec `{"detail":"Fiche introuvable."}`. Une base indisponible renvoie HTTP 503. Le client affiche les sources de chaque fait et évite de présenter un champ absent comme une information confirmée.

### `GET /places` et `GET /map`

Ces routes n'ont pas de paramètre. `/places` renvoie un objet indexé par identifiant depuis `network.json`. Exemple d'une **entrée extraite** de la réponse :

```json
{"bou-inania":{"name":"Médersa Bou Inania de Meknès","interests":["architecture","histoire","artisanat"],"minutes":25,"position":[33.8950318,-5.5653307],"snap_meters":15,"osm_node":"622292210","hours":{},"published_windows":[[540,720],[840,1080]],"hours_source":"https://visit-meknes.com/fr/portfolio/medersa-bou-inania/"}}
```

`/map` renvoie une `FeatureCollection` GeoJSON ; ses objets sont des `Feature` de type `LineString` avec `coordinates` en **longitude, latitude**. Exemple de structure, avec une rue réelle extraite :

```json
{"type":"FeatureCollection","features":[{"type":"Feature","geometry":{"type":"LineString","coordinates":[[-5.5559248,33.8958696],[-5.5559473,33.8959349]]},"properties":{}}]}
```

La collection complète contient d'autres rues. Si le fichier réseau manque, `/places` retourne `{}` ; si le GeoJSON manque, `/map` retourne une collection vide. Le client doit alors signaler l'indisponibilité de la promenade ou de la carte, sans perdre l'accès aux fiches.

### `POST /recognitions`

Le formulaire multipart doit fournir `kind` (`monument` ou `artisanat`) et `photo` (fichier). Exemple avec une photo restaurée dans le clone et l'application au port du [démarrage](demarrage.md) :

```powershell
curl.exe -X POST -F 'kind=monument' -F 'photo=@workspace-data/vision-final/images/commons-111476823.jpg;type=image/jpeg' http://127.0.0.1:18960/recognitions
```

La réponse V3 mesurée pour cette photo est donnée dans la section [Photo](#photo). `candidate`, `uncertain` et `unavailable` sont des **statuts métier HTTP 200**. `uncertain` a un tableau `candidates` vide et conserve `model_version` ; `unavailable` retourne `model_version: null` et un tableau vide. Le navigateur fournit normalement `Content-Length` et la frontière multipart. Le middleware renvoie HTTP 411 sans longueur, HTTP 413 pour un formulaire trop grand ; le décodeur renvoie HTTP 413 au-delà de 5 Mio de photo et HTTP 422 pour format, décodage ou résolution invalides. Le client efface la décision précédente avant un nouvel essai.

### `POST /itineraries`

Le corps JSON requiert `departure` (chaîne), `day` (date ISO), `start` (heure locale) et `hours` (entier de 1 à 6). `arrival` vaut le départ si omis ; `speed` vaut 4 km/h par défaut et accepte 3, 4 ou 5. `interests` accepte au plus quatre valeurs parmi `architecture`, `histoire`, `musees`, `artisanat` ; `required` accepte au plus 12 identifiants. L'exemple complet de requête figure dans [Promenade](#promenade). Un appel PowerShell reproductible :

```powershell
$trip = @{ departure='bou-inania'; day='2026-12-23'; start='10:00'; hours=2; speed=4; interests=@('histoire','architecture'); required=@() } | ConvertTo-Json
Invoke-RestMethod http://127.0.0.1:18960/itineraries -Method Post -ContentType 'application/json' -Body $trip
```

Pour cette requête, une exécution locale V3 a renvoyé `status: ok`, `minutes: 118`, `meters: 2068.37`, **des tableaux** `steps` et `geometry`, `departure_position: [33.8950318,-5.5653307]` et un avertissement d'accès à Qara. Ces nombres dépendent des données et de la date fixées. La forme complète est décrite dans [Promenade](#promenade). Un échec métier, par exemple une contrainte irréalisable, reste HTTP 200 :

```json
{"status":"infeasible","reason":"Aucune autre visite compatible avec le budget, les chemins et les horaires.","steps":[],"warnings":[]}
```

La valeur de `reason` dépend de la contrainte en cause. Une requête hors schéma donne HTTP 422 avec `detail` fourni par FastAPI. Un lieu inconnu avec un JSON valide donne `status: invalid` et HTTP 200. L'interface n'ouvre la carte que pour `status: ok` et conserve les avertissements du résultat.
