# Lot 6 — Rapport final du membre B

**État au 30 novembre 2026.** Worktree `C:\Projet_init_TourismoAi\Tourismo-Maroc-AI-lot6`, branche `lot-6`, commit testé `e98e5931338f87396e819204e9acdb3e4d9c113b`. La révision demandée par A, `7a310235579797eecffcb0a2bdd44948b391133f`, est un ancêtre de ce commit. Le guide commun est [docs/lot-6-promenades.md](lot-6-promenades.md). Les données de référence, le solveur et les scénarios n'ont pas été modifiés pour cette recette.

## Architecture et démarrage local

`tourismo.api:app` expose `/itineraries`, `/places`, `/map`, `/health` et `/docs`. Après `npm run build`, FastAPI sert directement le frontend compilé à `/` et ses ressources à `/assets`. **Un second serveur Vite n'est pas nécessaire** pour cette recette de l'application compilée.

Depuis la racine du worktree Lot 6, dans PowerShell :

```powershell
Set-Location 'C:\Projet_init_TourismoAi\Tourismo-Maroc-AI-lot6'
Set-Location frontend
npm ci
npm run build
Set-Location ..
Remove-Item Env:TOURISMO_DATABASE_URL -ErrorAction SilentlyContinue
& 'C:\Projet_init_TourismoAi\Tourismo-Maroc-AI\.venv\Scripts\python.exe' -m uvicorn tourismo.api:app --host 127.0.0.1 --port 8765
```

Laisser cette console ouverte pour la recette. Arrêter avec `Ctrl+C`. Le 30 novembre, le processus Uvicorn **PID 19180** écoutait effectivement sur `127.0.0.1:8765` : [frontend local](http://127.0.0.1:8765/), [API `POST /itineraries`](http://127.0.0.1:8765/itineraries), [documentation API](http://127.0.0.1:8765/docs), [état](http://127.0.0.1:8765/health). Les GET de `/`, `/docs`, `/places` et `/map` ont répondu HTTP 200 ; `/health` a répondu `status: ok`, `network_ready: true`. L'appel HTTP direct aux trois demandes ci-dessous a également réussi. Ces contrôles HTTP sont distincts de la confirmation de B selon laquelle Chrome affiche l'interface et la carte.

L'environnement B utilise Python 3.12.0, OR-Tools 9.15.6755, pytest 9.2.0, FastAPI 0.165.0, Uvicorn 0.54.0 et `tzdata` 2026.6. Python et PyTorch diffèrent de la configuration décrite pour le PC A ; comparer les réponses et non les durées de calcul entre machines.

## Trois scénarios à saisir dans « Créer une promenade »

Pour chacun : ouvrir le [frontend](http://127.0.0.1:8765/), cliquer **Créer une promenade**, saisir **Date : 22/11/2026** et **Heure à Meknès : 10:00**, puis cliquer **Calculer la promenade**. Décocher les centres d'intérêt et étapes obligatoires du scénario précédent avant le suivant. Les valeurs ci-dessous ont été vérifiées par requêtes HTTP locales le 30 novembre 2026 ; leur concordance visuelle avec les parcours dans Chrome reste à contrôler.

| Champ | 1. Accepté direct | 2. Impossible | 3. Accepté, ouverture inconnue |
|---|---|---|---|
| Départ | Héri es-Souani | Bab Mansour | Bab Mansour |
| Arrivée | Médersa Bou Inania de Meknès | Dar Jamaï | Dar Jamaï |
| Durée maximale | **1 h** | **1 h** | **3 h** |
| Rythme | **Tranquille · 3 km/h** | **Modéré · 4 km/h** | **Modéré · 4 km/h** |
| Centres d'intérêt | Aucun | Architecture | Architecture |
| Étapes obligatoires | Aucune | Dar Jamaï **et** Héri es-Souani | Dar Jamaï seulement |
| Résultat API constaté | `ok`, 48 min, arrivée 10:48, une étape Bou Inania sans visite | `infeasible` ; « La marche et les visites obligatoires dépassent le budget. » | `ok`, 160 min, fin 12:40 ; Dar Jamaï une fois en dernière étape avec 40 min de visite |

Dans le scénario 3, la réponse API contient cinq étapes dans cet ordre : Mausolée Moulay Ismaïl (marche 7, visite 20 min), Prison Qara (marche 12, visite 15 min), Bab El Khemis (marche 13, visite 10 min), Médersa Bou Inania (marche 14, visite 25 min), Dar Jamaï (marche 4, visite 40 min). Aucune attente. Cinq avertissements d'ouverture inconnue accompagnent ces visites, notamment « Ouverture inconnue pour Dar Jamaï. ». Le scénario 1 n'est **pas** une preuve de praticabilité de la liaison Héri–Bou Inania : ses accès et murs restent à examiner sur le terrain.

### Checklist Chrome — concordance des parcours encore non vérifiée sur le PC B

- [ ] **Accepté direct :** le statut se traduit par « 48 min estimées » et une fin à 10:48 ; la liste montre uniquement Bou Inania, avec marche 48 min, attente 0, visite 0. La carte montre une polyligne de Héri es-Souani à Bou Inania, un repère de départ et un dernier repère nommé Bou Inania. Le nom et la durée de la liste concordent avec la réponse HTTP.
- [ ] **Impossible :** le motif exact de dépassement du budget apparaît ; aucune ancienne liste, durée ou polyligne de résultat accepté ne demeure après la nouvelle demande. La carte revient aux repères des lieux, sans ancien itinéraire.
- [ ] **Ouverture inconnue :** « 160 min estimées » et fin à 12:40 ; les cinq étapes apparaissent dans l'ordre indiqué ci-dessus ; Dar Jamaï n'apparaît qu'une fois, en dernier, avec 40 min de visite. La carte affiche la polyligne orientée de Bab Mansour à Dar Jamaï et ses cinq repères d'étape ; le dernier porte le nom de Dar Jamaï. La liste et la carte correspondent à la réponse HTTP.
- [ ] Vérifier que la carte porte **© OpenStreetMap contributors**, que les polylignes ne sont pas inversées, et enregistrer trois captures datées (ou un relevé équivalent) des états visibles. Noter tout écart avec la demande, la réponse HTTP et le résultat brut B.

**Constat Chrome communiqué par B :** Chrome affiche l'interface et la carte. Cette confirmation vient du membre B ; aucune capture Chrome n'a été versée à ce rapport. La session d'automatisation précédente n'a pas pu contrôler les parcours dans Chrome : l'hôte du navigateur intégré était indisponible, puis Computer Use a cessé la sélection de la fenêtre faute de pouvoir déterminer l'URL courante avec assez de certitude. **La concordance visuelle des parcours calculés — tracé, liste et durées — n'a pas été vérifiée sur le PC B.** Les cases ci-dessus restent ouvertes.

## Bilan des phases B

- **Réseau (Phase 1) :** [audit](lot-6-b-reseau.md) de huit identifiants, 64 chemins orientés dont 56 entre lieux distincts, 9 427 segments GeoJSON ; aucune incohérence interne de distance ou géométrie détectée. Les accès réels restent non confirmés, en particulier Agdal (nœud sur l'eau, raccordement 81 m), Qara (42 m), et les passages près des murs autour de Héri es-Souani.
- **Validateur (Phase 2) :** [méthode et tests](lot-6-b-validation.md), **15 tests exécutés et réussis**. Les deux falsifications impératives sont détectées : marche minorée de 7 à 6 min sur 415,51 m ; visite obligatoire de 40 min de Dar Jamaï supprimée dans une copie. Aucune fonction OR-Tools appelée par le validateur.
- **Reproduction (Phase 3) :** [résultats bruts B](../data/lot-6/resultats-b.json) : **48 résultats de campagne** (36 de référence et 12 contrôlés) et **six témoins**, sur les trois stratégies. [Comparaison et validation B](../data/lot-6/controle-b.json) : **zéro différence de réponse hors `compute_ms`** avec A, 48 parcours acceptés contrôlés par le validateur indépendant, **zéro violation certaine**. **38 réponses acceptées conservent au moins un avertissement d'ouverture inconnue** ; elles contiennent au total 128 messages individuels de ce type. Les 38 correspondent donc à des réponses signalées, pas au nombre de messages. L'empreinte du réseau est `57140f8a1991293aad1082dd27f256fe1918c815880f954e6e41e42b0b7d4e83` ; celle des scénarios est `70143a7709f24df3790d7cf64403a3e89885cb483038ec28d1d49be59a077e46`.

Les médianes des 12 demandes de référence sont, pour A puis B : géographique **2,54 / 6,46 ms**, réseau **2,36 / 5,96 ms**, personnalisée **2,33 / 6,02 ms**. Ce sont des temps d'exécution propres aux machines, pas des écarts de résultat.

## Clôture restante

L'affichage de l'interface et de la carte dans Chrome est confirmé par B. La concordance visuelle des trois parcours calculés, les captures correspondantes et la comparaison carte–liste–durées restent à réaliser sur le PC B. La validation commune doit également statuer sur les entrées et passages incertains du réseau, notamment Agdal, Qara et Héri es-Souani, conserver les limites géographiques et dater la relecture de A et B. Aucun fait de terrain n'est déduit des réponses identiques du solveur.
