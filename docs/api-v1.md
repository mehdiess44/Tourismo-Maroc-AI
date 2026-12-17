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
  "candidates": [{"id":"bab-mansour","score":0.9155676364898682,"rank":1}]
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
