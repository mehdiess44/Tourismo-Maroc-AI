# Lot 7 — Intégration des interfaces

**Candidate applicative `7de2717`.** React attend désormais la réponse du catalogue avant d’annoncer une recherche vide. Un bouton permet de réessayer après un catalogue vide. Six tests React passent, y compris le cas d’une réponse retardée. Sur ce même SHA, A a validé 23 cas navigateur au premier passage, puis ouvert la source de Bab Mansour depuis Streamlit lors d’une reprise isolée après HTTP 429. B dispose ainsi de 24 cas à reproduire, avec les attentes et résultats de A. [Journal des tentatives](../data/lot-8/recette-interfaces-a.json)

**Revue du 1er décembre 2026 sur la branche de remise.** B a publié dans `5148092` le résultat de 23/24 cas sur `f8c92ff`. Sur A, la candidate affiche la limite des photos artisanales dans les deux clients. Le script de recette attend la fin du filtrage Streamlit par alias et vérifie les cinq débuts d’étape sous leur libellé actuel. Les 24 cas distincts passent après reprises sur `07519f1` et `aa46b00`, dont l’ouverture effective des sources, les parcours Zellige → Dar Jamaï, le clavier et l’écran de 390 px. Une première tentative d’ouverture de la source Bab Mansour avait rencontré la page HTTP 429 de l’hébergeur. Reprise attendue sur B au SHA partagé. [Résultats par tentative et réponses des deux clients](../data/lot-8/recette-interfaces-a.json)

## Recette de A après l’intégration de B

**30 novembre 2026.** Le dernier push de B examiné est [67ceb9b](https://github.com/mehdiess44/Tourismo-Maroc-AI/commit/67ceb9b5ac72bcd0d5297ab5488dce37ba8ec0c2). Le code testé sur A est f07a28267e1a2676da326a5a7bd3aab53ecee61b. Streamlit calcule la date par défaut à Meknès et présente step.start comme le début de l’étape après l’attente. Deux régressions ont été reproduites puis corrigées. **48 tests Python et 5 tests React** passent. La compilation Vite réussit.

A a utilisé Edge et FastAPI avec un worker sur PostGIS. L’API sert les 12 fiches du catalogue et les huit lieux. Les deux clients ont confirmé Bab Mansour avec la photo pilote, ouvert sa notice, traité un JPG invalide puis valide et permis une correction manuelle après une photo incertaine. Le lien Zellige mène à Dar Jamaï puis au départ dar-jamai. La source FNM a été ouverte depuis Streamlit. Le formulaire conserve ce départ.

| Contrôle sur A | Observation |
| --- | --- |
| Trois témoins React, dans la même session | 48 min, refus avec effacement de la polyligne et des étapes, puis 160 min et une visite finale unique de Dar Jamaï de 40 min. Crédit OpenStreetMap visible. |
| Trois témoins Streamlit | AppTest a actionné le formulaire et envoyé les trois demandes à FastAPI. Les réponses concordent avec les témoins HTTP de référence. Le refus efface le total précédent. |
| Attente dans Streamlit | Le cas contrôlé issu du réseau simulé du lot 6 donne 65 min. La première visite affiche « début 10:30 » et 20 min d’attente. |
| Reprises Streamlit | Après arrêt de FastAPI, le catalogue signale la panne. Après redémarrage, le réessai fonctionne. En démarrant sans modèle, le choix manuel et la source Zellige restent accessibles. |
| React au clavier et à 390 px | Confirmation par Tab et Entrée avec focus visible, trajet lisible, sans débordement. |
| React et incidents HTTP | Une réponse photo retardée est invalidée par le changement de type. Le modèle indisponible injecté laisse le choix manuel. Une réponse 503 de /map conserve la liste et le fond peut être rechargé. |

Les comparaisons numériques du lot 6 restent la référence. Les deux clients laissent visibles l’incertitude des ouvertures et les limites d’accès. **Point de reprise** — B doit reproduire la recette navigateur des deux clients sur la révision commune du lot 8. [Témoins HTTP](../data/lot-6/recette-http-a.json) · [Preuves automatisées de B](lot-7-b-integration.md)

**Partie A réalisée et vérifiée localement le 30 novembre 2026.** Le parcours photo et fiches fonctionne dans Streamlit. Le parcours de la fiche vers la promenade fonctionne dans React compilé. La validation croisée attend les deux livrables de B et la recette commune au même SHA.

## Versions et données

La branche lot-7 intègre lot-6 à e635187 et le catalogue candidat du lot 5 à bfa403a. Le premier commit d’intégration est 86c66ce73bbfaf4349d21b6f24c572e34b806d5e. Le réseau et les scénarios sont identiques à ceux de la recette e98e593. L’API de cet essai lit le catalogue JSON candidat et le réseau local. Les 12 fiches et les 8 lieux ont été contrôlés.

| Fichier | SHA-256 sur le PC A |
| --- | --- |
| data/catalog.json | c7846720589468061b3a47e182a362e9756266d88c420f39299da4226914473f |
| data/network.json | 57140f8a1991293aad1082dd27f256fe1918c815880f954e6e41e42b0b7d4e83 |
| data/lot-6/scenarios.json | 70143a7709f24df3790d7cf64403a3e89885cb483038ec28d1d49be59a077e46 |
| artifacts/vision.json | d7fa92bb991efed4f3f22325de02eabb7a49f65eb41531a2bf4438c6dacd1434 |
| artifacts/vision.onnx | 583fd1110a514667812fee7d684952aaf82a99b959760c8d7dca7e0ab9839299 |

Environnement A sur Windows AMD64. Python 3.13.3, Streamlit 1.67.0, Requests 2.34.2, FastAPI 0.165.0, Uvicorn 0.54.0, ONNX Runtime 1.32.0, OR-Tools 9.15.6755, Node 22.15.0 et npm 10.9.2. L’encodeur s’exécute sur CPU.

## Lancer en local

Depuis la racine, remplacer la valeur de $python par le chemin réel du venv. Récupérer les modèles et installer les dépendances. Pour reproduire les tests du dépôt, garder aussi les dépendances de recherche et la paire PyTorch et torchvision CPU utilisées au lot 4.

```powershell
$python = '.\.venv\Scripts\python.exe'
git rev-parse HEAD
git lfs pull
& $python -m pip install -r requirements-dev.txt -r requirements-streamlit.txt
& $python -m pip check
Remove-Item Env:TOURISMO_DATABASE_URL -ErrorAction SilentlyContinue
npm --prefix frontend ci
npm --prefix frontend run build
& $python -m uvicorn tourismo.api:app --host 127.0.0.1 --port 18770
```

FastAPI sert React compilé sur http://127.0.0.1:18770/. Dans une autre console, lancer Streamlit depuis la racine. Le port 18770 est celui de la recette. La valeur par défaut sans variable est 8000.

```powershell
$python = '.\.venv\Scripts\python.exe'
$env:TOURISMO_API_URL = 'http://127.0.0.1:18770'
& $python -m streamlit run streamlit_app.py --server.address=127.0.0.1 --server.port=18571 --server.headless=true --browser.gatherUsageStats=false
```

## Contrat entre A et B

- Dans Streamlit, conserver l’appel à render_trip(api, departure_id, revision) depuis streamlit_app.py. B remplace le contenu provisoire dans tourismo/streamlit_trip.py. Le client HTTP partagé accepte api.get('/places') et api.post('/itineraries', json=payload). Quand revision change, B initialise le départ avec departure_id et efface le dernier résultat. Le changement signale aussi une nouvelle demande de départ depuis la même fiche.
- Dans React, garder le raccord depuis la fiche. L’action startTrip(identifier) remonte l’identifiant sélectionné, ouvre la vue et réinitialise TripPlanner. Le composant possède l’état du calcul et de la carte. Pour la photo et les fiches, B travaille dans le client React autour de ce point d’entrée. Le prototype déjà présent a servi au premier essai local de A.
- Les clients utilisent la même API. Le parcours Streamlit charge la fiche exacte via GET /entities/{id}. Une fiche peut proposer un départ si son identifiant est présent dans GET /places.

## Recette de A

Les photos utilisées sont les copies approuvées du lot 4. Leurs empreintes ont été vérifiées. [Manifeste avec auteurs et licences](../data/lot-4/manifest.json) · [Empreintes des deux photos](../data/lot-4/a-clip-recipe.json)

| Essai | Attendu | Observé sur le PC A | Verdict |
| --- | --- | --- | --- |
| Streamlit, photo commons-152724069 | Proposer Bab Mansour et afficher sa fiche après confirmation | L’API a retourné candidate. Bab Mansour précède Héri es-Souani. Confirmation de bab-mansour, notice ouverte et départ transmis. | Réussi |
| Streamlit, photo commons-49023822 et correction | Signaler l’incertitude puis ouvrir le choix manuel | L’API a retourné uncertain. Recherche par l’alias medersa, choix bou-inania et lien de la notice correspondant. | Réussi |
| Streamlit, fichier invalide puis valide, changement de photo ou de type | Expliquer le rejet, réessayer, effacer les candidats obsolètes | Le faux JPG reçoit HTTP 422. Le JPG valide suivant affiche les candidats. Le changement de fichier et de type efface le résultat précédent. | Réussi |
| Streamlit, panne puis modèle absent | Afficher la panne, réessayer et garder le catalogue utilisable | Uvicorn a été arrêté puis redémarré dans un processus de test sans artefacts. La relance du catalogue réussit. La reconnaissance indique que le modèle est indisponible, puis le choix manuel ouvre Bab Mansour. | Réussi |
| Streamlit, artisanat | Rechercher une famille et atteindre une fiche associée | L’alias Terre cuite trouve Poterie. Zellige affiche la preuve FNM et ouvre Dar Jamaï. Le départ dar-jamai arrive dans la vue de B. | Réussi jusqu’au raccord |
| React compilé, chaîne du pilote | Proposer Bab Mansour, afficher sa preuve puis préremplir le départ | La photo connue passe par le parcours hérité. L’identifiant bab-mansour est prérempli et dar-jamai peut être choisi. En revenant d’un trajet antérieur, le tracé est effacé. | Réussi sur le prototype |
| React, fond de carte indisponible | Garder les étapes visibles et permettre de réessayer | Erreur 503 injectée sur GET /map. Les 5 étapes restent visibles. Le fond se recharge avec le bouton prévu. | Réussi |
| React, calcul lent, réponse obsolète et panne | Empêcher le double envoi, ignorer l’ancienne réponse et réessayer | Une seule requête malgré une seconde soumission simulée. Changer le départ annule le résultat en attente. Une 503 injectée sur POST /itineraries est signalée et le calcul suivant aboutit. | Réussi |
| React, écran 1440 et 390 px, clavier | Garder les actions et l’ordre du trajet accessibles | Navigation Tab et activation Entrée, focus visible sur les actions vérifiées, pas de débordement horizontal à 390 px, liste lisible. | Réussi sur le prototype |

### Les trois témoins dans la même session React

Les trois essais ont été joués dans l’ordre, le **22 novembre 2026 à 10 h** pour la demande. [Demandes et réponses exactes du lot 6](../data/lot-6/recette-http-a.json)

| Entrée | Attendu et observé |
| --- | --- |
| Héri es-Souani → Bou Inania, 1 h, 3 km/h, sans intérêt ni arrêt imposé | **48 min**, fin **10 h 48**. Les extrémités de la polyligne correspondent aux repères de départ et d’arrivée. |
| Bab Mansour → Dar Jamaï, 1 h, 4 km/h, Architecture, Dar Jamaï et Héri obligatoires | Refus pour budget insuffisant. Le tracé, la liste et la durée précédents disparaissent. |
| Bab Mansour → Dar Jamaï, 3 h, 4 km/h, Architecture, Dar Jamaï seul obligatoire | **160 min**, fin **12 h 40**, ouvertures inconnues affichées, Dar Jamaï **une fois en dernière étape** avec **40 min** de visite. La réserve d’accès piéton de Qara est indiquée séparément. |

[Capture du résultat React avec carte et liste](lot-7-a-parcours-react.png)

**Contrôles techniques** — Compilation TypeScript et Vite réussie. Suite Python **43 tests réussis**. pip check réussi. Recette dans Edge via Playwright. Les commandes de lancement Streamlit et FastAPI ci-dessus utilisent les ports réellement testés.

## Reprise et validation commune

1. B branche le formulaire et les résultats Streamlit. Il réalise dans React la confirmation, la correction manuelle et le chargement via GET /entities/{id}, puis vérifie les réponses tardives et la reprise de la photo après erreur.
2. A et B refont le parcours complet dans Streamlit, puis dans React compilé. Sur les deux PC, consigner le SHA, les versions, les empreintes, les demandes, les résultats, les éventuels écarts et la capture du parcours complet. La première vérification de la transition Bab Mansour → Dar Jamaï a été faite sur A. Sa revue avec B reste à faire.
3. Avant la remise finale du MVP, relire les fiches après le gel du lot 5 et rejouer les trajets touchés par l’arbitrage des accès du lot 6. Pour cette recette, les durées restent des estimations sur le réseau pilote. [Catalogue candidat](lot-5-fiches.md) · [Réserves d’accès du lot 6](lot-6-promenades.md)
