# Tourismo AI · API locale du pilote

FastAPI expose le contrat OpenAPI sur /docs et /openapi.json. L’API sert le catalogue depuis PostGIS quand TOURISMO_DATABASE_URL est définie. Les lieux et les tracés viennent des fichiers réseau du dépôt.

| Appel | Entrée | Réponse attendue |
| --- | --- | --- |
| GET /health | Aucune | status, vision_configured et network_ready. Une reconnaissance réelle vérifie aussi que le moteur peut charger le modèle. |
| GET /catalog | q facultatif, recherche par nom ou alias. kind facultatif, monument ou artisanat. | Tableau de fiches. Une recherche sans résultat renvoie un tableau vide. |
| GET /entities/{id} | Identifiant de fiche, par exemple bab-mansour. | Fiche avec id, name, aliases, kind, facts, related et éventuelles informations pratiques sourcées. Chaque fait contient notamment text, url, passage et checked_on. |
| POST /recognitions | Multipart avec kind (monument ou artisanat) et photo (JPEG, PNG ou WebP, 5 Mio maximum). | status et candidats dans l’ordre du score, avec id, score et rank (à partir de 1). model_version identifie le fichier ONNX chargé par son SHA-256 et vaut null si le modèle est indisponible. candidate invite à confirmer. uncertain invite à vérifier ou choisir manuellement. unavailable indique que le modèle est indisponible. |
| GET /places | Aucune | Objet indexé par identifiant de lieu. Les positions suivent l’ordre latitude, longitude. |
| GET /map | Aucune | FeatureCollection GeoJSON des rues locales. Les positions suivent l’ordre longitude, latitude. |
| POST /itineraries | Objet JSON avec departure, arrival, day, start, hours, speed et éventuellement interests, required. | En cas de succès, status ok, minutes, steps, warnings, geometry et departure_position. Chaque étape contient le lieu, les instants start et end, et les minutes walk, wait, visit. Les autres statuts métier fournissent reason. |

## Exemples

Pour chercher une fiche, ouvrir /catalog?q=medersa, puis /entities/bou-inania. Pour la photo depuis PowerShell, utiliser curl.exe et un fichier autorisé.

```powershell
curl.exe -f -F "kind=monument" -F "photo=@C:/chemin/photo.jpg" http://127.0.0.1:18880/recognitions
```

Exemple de demande à /itineraries et résultat attendu sur le réseau de référence. Les dates et heures sont celles de Meknès, hours vaut 1 à 6 et speed vaut 3, 4 ou 5 km/h.

```json
{"departure":"heri-es-souani","arrival":"bou-inania","day":"2026-11-22","start":"10:00","hours":1,"speed":3,"interests":[],"required":[]}
```

Le témoin donne status ok, minutes 48 et une étape bou-inania avec walk 48, wait 0, visit 0 et fin à 10 h 48. L’exemple et les réponses complètes figurent dans la recette HTTP du lot 6. [Réponses brutes](../data/lot-6/recette-http-a.json)

## Refus et erreurs

- **404** sur une fiche inexistante. **422** sur une demande mal formée ou un fichier photo illisible. **413** lorsque l’envoi dépasse la limite. Le contrôle des envois photo exige également une longueur déclarée et peut renvoyer **411**.
- Un itinéraire impossible peut renvoyer **HTTP 200** avec status infeasible, un motif et aucune étape. Les statuts invalid, unavailable, no_solution et invalid_solution signalent respectivement une demande métier invalide, un réseau indisponible, une recherche sans résultat et une erreur de calcul.
- Une panne de connexion à PostGIS configurée peut produire une erreur serveur. Vérifier /health, la cible locale et la disponibilité de PostgreSQL. Les preuves d’une remise doivent préciser la base et le réseau réellement utilisés.
