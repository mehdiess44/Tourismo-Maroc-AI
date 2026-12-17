# Phase 4 — recette du frontend de Meknès

## Références et périmètre

Branche locale `feat/meknes-ui-phase4`, créée depuis `feat/meknes-ui` au SHA `8ea2bce2cb00d2180a2d01750c5e7285ef2d6ecd`. Backend V3 isolé au SHA `25b75e90728a2d63cd6c4017ba409dba0aae05e7`. `GET /health` a renvoyé `classifier=ridge_clip_fusion` et `candidate_version=sha256:e089d4abcc7108e3e88278dbbed7ebef0797ff8b28c93ac5ea6e1d18a8e689bb`. Seul `frontend/**` est modifié dans la branche de livraison.

Le frontend existant, son design, la navigation photo → fiche → promenade et les fiches ont été conservés. La cible des sept routes du proxy Vite est désormais configurable par `TOURISMO_API_TARGET`. Les requêtes du client restent relatives. Le retour au départ omet `arrival`, conformément à la valeur par défaut du contrat V3. L'écran photo accepte un MIME vide si le fichier porte une extension JPEG, PNG ou WebP et passe le décodage. HTTP 411 a son message propre. Le test navigateur exige l'identité V3 et un candidat Bab Mansour unique pour la photo positive réelle; il ne remplace plus ce cas par une navigation manuelle. Il vérifie aussi l'abstention d'une photo inconnue et le refus d'un JPEG illisible.

## Préparation et incidents

La première installation `npm ci` a échoué avec `EPERM` sur un ancien fichier dans `node_modules/.vite`. Une nouvelle exécution avec les droits du dossier a installé 112 paquets, sans vulnérabilité annoncée. Les premiers tests après les modifications ont donné 26/27 : une ancienne attente imposait `arrival=departure`; l'attente a été mise en accord avec le contrat V3. Un premier build a échoué avec `EPERM` sur l'ancien `dist`; le build relancé avec les droits du dossier a réussi.

Lors de la première recette, Docker 29.5.2 était installé mais son démon n'était pas disponible (`npipe:////./pipe/docker_engine`, fichier introuvable). La recette réelle a alors utilisé Uvicorn natif avec le backend V3, puis une copie intégrée isolée. Une vérification Docker ultérieure est décrite ci-dessous. Node 24.18.0 a été utilisé; `npm.ps1` étant bloqué par la stratégie PowerShell, les commandes ont utilisé `npm.cmd`.

## Vérifications V3 réelles

Le clone V3 possède l'historique complet et le SHA attendu. Git LFS a restauré les poids et les deux archives; `restore.py` a vérifié 349 JPEG, dont 256 stricts et 93 de réserve. Les trois scénarios HTTP ont donné : Bab Mansour seul pour `commons-111476823.jpg`, abstention avec liste vide pour `commons-103327010.jpg`, HTTP 422 pour un JPEG invalide. Le script `verify_phase2c_http` a contrôlé 70 décisions de validation : **0 divergence**, médiane 174,97 ms, p95 217,95 ms sur cette exécution native.

Sur la copie intégrée, les sept routes ont été interrogées. Le catalogue contient 8 monuments et 4 familles artisanales; les huit fiches monument ont répondu avec le bon identifiant; `/places` fournit 8 lieux et `/map` 9 427 objets géographiques. Une demande exigeant les huit étapes en une heure a répondu `status=infeasible` avec une raison. La photo inconnue a répondu `uncertain` avec `candidates=[]`.

Une copie jetable de V3 a reçu les **58 fichiers frontend suivis** de la branche de travail, suppressions comprises : les 58 empreintes source/copie concordaient. Le build `dist` finalisé et les artefacts V3 ont été placés dans cette copie, puis l'API et l'interface ont été servies depuis `http://127.0.0.1:18886` sur la même origine. Cette copie n'est pas un commit de livraison et aucune branche backend n'a été fusionnée.

## Tests frontend et navigateur

Résultat final : **29/29 tests Vitest réussis** et `npm.cmd --prefix frontend run build` réussi (TypeScript et Vite). `git diff --check` ne signale pas d'erreur. Les nouveaux tests couvrent HTTP 411, un JPEG à MIME vide et le retour au départ sans champ `arrival`; les tests existants couvrent notamment les erreurs réseau, les réponses tardives, les limites d'image, les fiches et les itinéraires impossibles.

Le navigateur Chrome automatisé a exercé le frontend via Vite puis via la copie intégrée V3. La photo positive a ouvert directement la fiche Bab Mansour; la promenade de deux heures a donné `status=ok`, 119 min, 5 étapes et 3 109,84 m, puis l'édition et le recalcul ont préservé les choix. La photo inconnue est restée sans nom reconnu; le JPEG illisible a été refusé avant l'envoi. Les huit fiches monument ont ensuite été ouvertes depuis le catalogue dans le navigateur. Le scénario de caméra virtuelle et de carte indisponible est **simulé séparément**. Le script a exécuté 96 contrôles de vues à 100 % et 200 % de texte, sans problème de débordement, de cible tactile ou d'erreur console détecté. Les tailles comprennent 320×568, 390×844, 844×390, 768×1024, 1024×768, 1440×900 et 1920×1080, ainsi que cinq formats supplémentaires.

Les captures locales de la recette sont sous `frontend/screenshots/`, hors Git : `photo`, `fiche`, `preferences` et `carte` en 390, 768 et 1440 pixels de largeur, soit 12 JPEG du parcours final. Le contrôle automatisé vérifie le focus et la navigation clavier prévus par le script. Aucun smartphone physique ni origine HTTPS de téléphone n'était disponible; la caméra réelle sur mobile et un lecteur d'écran vocal restent à vérifier.

## Reprise de la recette Docker

Le démon Docker Desktop 4.75.0 a ensuite répondu dans le contexte `desktop-linux` (moteur Linux 29.5.2). Le processus standard n'avait pas accès au tuyau Windows (`permission denied`); l'exécution avec les droits Docker a fonctionné. Dans la copie isolée V3 au SHA `25b75e9`, l'image `tourismo-phase4:bb0deac` a été construite avec le frontend de cette branche. La construction a réussi, y compris `npm ci`, le build TypeScript/Vite et `python -m scripts.verify_delivery` (ONNX SHA-256 `583fd1110a514667812fee7d684952aaf82a99b959760c8d7dca7e0ab9839299`). Aucun fichier du backend ni des données n'a été modifié dans la branche frontend.

Le conteneur de recette a été exposé sur `127.0.0.1:18887`. Depuis **cette même origine**, `/` a répondu HTTP 200; `/health` a confirmé `ridge_clip_fusion` et l'empreinte candidate attendue. La photo positive a donné Bab Mansour seul, la photo inconnue `uncertain` avec liste vide, et le JPEG invalide HTTP 422. Le vérificateur HTTP Docker a contrôlé **70 décisions, zéro divergence**; médiane 221,29 ms et p95 276,82 ms sur cette exécution. Le navigateur a rejoué le parcours réel photo → fiche → promenade de 2 h → édition et recalcul : 119 min, 5 étapes, 3 109,84 m. Il a ouvert les huit fiches, vérifié l'abstention et le refus du JPEG illisible, puis exécuté 96 contrôles d'affichage sans problème signalé. Le scénario caméra virtuelle/carte indisponible demeure identifié comme simulation.

Commandes de cette reprise, depuis la copie V3 intégrée :

```powershell
docker build -t tourismo-phase4:bb0deac .
docker run --rm -d --name tourismo-phase4-b-verify -p 127.0.0.1:18887:8000 -e TOURISMO_VISION_CANDIDATE=/app/configs/vision-meknes-final.json tourismo-phase4:bb0deac
```

Depuis `frontend/` dans le clone UI, définir `BASE_URL=http://127.0.0.1:18887`, `POSITIVE_PHOTO` et `UNKNOWN_PHOTO` sur les deux JPEG indiqués plus haut, puis lancer `node tests/browser.mjs`. Le rapport détaillé des 70 réponses se trouve dans `Tourismo-V3-Phase4-Integrated/workspace-data/phase4-docker-validation-http.json`, hors Git. Pour arrêter uniquement ce conteneur de recette : `docker stop tourismo-phase4-b-verify`.

## Reproduire

Depuis le clone frontend :

```powershell
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend test
npm.cmd --prefix frontend run build
$env:TOURISMO_API_TARGET='http://127.0.0.1:18885'
npm.cmd --prefix frontend run dev -- --host 127.0.0.1 --port 5174
```

Depuis le clone V3 séparé, avec ses fichiers LFS et JPEG restaurés :

```powershell
$env:TOURISMO_VISION_CANDIDATE='configs/vision-meknes-final.json'
.\.venv\Scripts\python.exe -m uvicorn tourismo.api:app --host 127.0.0.1 --port 18885
```

Depuis `frontend/`, dans une autre fenêtre :

```powershell
$env:BASE_URL='http://127.0.0.1:5174'
$env:POSITIVE_PHOTO='C:\Projet_init_TourismoAi\Tourismo-V3-Phase4\workspace-data\vision-final\images\commons-111476823.jpg'
$env:UNKNOWN_PHOTO='C:\Projet_init_TourismoAi\Tourismo-V3-Phase4\workspace-data\vision-final\images\commons-103327010.jpg'
node tests/browser.mjs
```

Pour la recette intégrée native, copier exactement le dossier frontend suivi et son build dans une copie jetable du clone V3, démarrer Uvicorn sur un port libre et définir `BASE_URL` sur cette même origine. La recette Docker effectivement rejouée et ses commandes figurent dans la section précédente.

## Verdict

Le parcours principal a été validé contre V3 réel sur ce PC, dans une copie intégrée native puis dans le conteneur Docker construit depuis la même copie. La Phase 5 peut reprendre le frontend et ces preuves. Restent à vérifier sur matériel réel : caméra de smartphone en contexte HTTPS et lecteur d'écran vocal; la simulation de caméra ne remplace pas ces essais.
