# Lot 7 — recette finale du PC B

**Verdict : partiellement validé.** Les parcours applicatifs demandés sont exécutés et réussissent dans les deux clients. **23 cas navigateur distincts sur 24 passent après reprise des attentes du script de recette.** Le dernier contrôle ouvre la bonne URL de Bab Mansour depuis Streamlit, mais le site distant répond HTTP 429. La suite Python globale comporte aussi deux échecs d’intégrité des archives du Lot 5, laissées intactes. Aucune validation de Mehdi n’est revendiquée.

## Révision et environnement réellement testés

- Branche `main`, SHA **`f8c92ff1074eb7d825b342da52d16b57b1511ee9`**, fusion de la PR #7. L’historique contient la contribution A `cc894423b8127391de6e98dd7a7c193879f0cee6` et la contribution B `67ceb9b5ac72bcd0d5297ab5488dce37ba8ec0c2`. Le code présent contient la photo et les fiches React de B, la promenade et la carte React de A, la photo Streamlit de A et la promenade Streamlit de B.
- Windows 11 `10.0.26200`, Python **3.12.0**, Node **24.18.0**, npm **11.16.0**. FastAPI **0.165.0**, Uvicorn **0.54.0**, Streamlit **1.67.0**, Requests **2.34.2**, ONNX Runtime **1.32.0**, OR-Tools **9.15.6755**, psycopg **3.3.9**, pytest **9.2.0**.
- Chrome installé **158.0.8127.38**, piloté par Playwright **1.65.2** dans des contextes **headless isolés**, avec captures et traces. Bureau 1440 × 1000 ; écran étroit 390 × 844. Il s’agit d’exécutions réelles des interfaces dans Chrome, pas d’une validation manuelle de toutes les actions dans une fenêtre de l’utilisateur.
- Docker **29.5.2**, image déjà disponible `postgis/postgis:17-3.5`. Le moteur Docker a été démarré. Base dédiée `tourismo-lot7-b-f8c92ff`, port **18532**, PostGIS **3.5** : **12 documents, 8 géométries, SRID 4326**. Le catalogue est importé avec `scripts.load_postgis` dans cette seule base de recette. La base principale existante n’est pas modifiée.
- API de recette et React compilé : **http://127.0.0.1:18770/** ; documentation FastAPI : **http://127.0.0.1:18770/docs** ; Streamlit : **http://127.0.0.1:18571/**. Les deux clients utilisent la même API et le même catalogue PostGIS. Le modèle CLIP ONNX existant s’exécute sur CPU, sans modification.

[Versions et empreintes](../data/lot-7/recette-finale-b/environment.json) · [Processus et commandes de lancement](../data/lot-7/recette-finale-b/services.json). Les empreintes du catalogue, du réseau, des scénarios, des deux fichiers gelés du Lot 5 et du modèle correspondent à la version présente ; aucun de ces fichiers n’a été modifié par cette recette.

## Contrôles automatisés

| Contrôle exécuté | Résultat |
| --- | --- |
| `.\.venv\Scripts\python.exe -m pytest -q` | **87 réussis, 2 échecs**, 4 avertissements, 19,32 s |
| `.\.venv\Scripts\python.exe -m pytest -q tests/test_app.py tests/test_lot7_b_streamlit.py` | **22 réussis, 0 échec**, 4 avertissements, 4,02 s |
| `npm --prefix frontend ci` | Réussi avec le lockfile existant ; aucun changement de dépendance dans le dépôt |
| `npm --prefix frontend test` | **5 tests React réussis** |
| `npm --prefix frontend run build` | TypeScript et Vite réussis |
| Recette Chrome des deux interfaces | **23/24 cas distincts réussis** ; détails des tentatives conservés |
| Comparaison HTTP des trois témoins dans les deux interfaces | **6/6 réponses exactement identiques** aux références de A |
| `git diff --check` et contrôle des fichiers protégés | Aucun écart dans les données ou modèles protégés |

Les deux échecs globaux sont `test_real_execution_cpu_and_raw_integrity` et `test_scoring_reproduces_the_grid_without_rerunning_qwen` dans `tests/test_lot5_b_delivery.py`. Le JSONL publié est en LF avec SHA-256 `23e3ea42205664e915bceb9d5db0393a59e1dccb2eab148f8bd46fb45e055ad8`, tandis que les métadonnées enregistrent `fc0e254364ddfa264ccbd7d3a59f2da38a82fc84a73ba18c7e452e0588919da1`. La conversion en CRLF **en mémoire uniquement** retrouve cette dernière empreinte : l’écart est celui des fins de ligne. Aucun fichier du Lot 5 ni test d’intégrité n’a été corrigé ou contourné. Cette anomalie préexiste à toute modification de recette sur le SHA testé.

## Parcours exécutés

| Parcours | React | Streamlit |
| --- | --- | --- |
| Photo valide de Bab Mansour, candidat et confirmation, fait sur El Hédim et lien de preuve | Réussi | Réussi |
| Faux fichier JPG puis photo valide | Rejet 422 affiché, réessai réussi | Rejet 422 affiché, réessai réussi après fin du téléversement |
| Correction volontaire de la proposition Bab Mansour vers Bou Inania, recherche par alias `medersa` | Réussi, fiche `bou-inania` | Réussi, fiche `bou-inania` |
| Recherche `zellij`, fiche Zellige, source FNM, lieu associé Dar Jamaï, départ prérempli `dar-jamai` | Réussi | Réussi |
| Ouverture effective de la page source FNM depuis la fiche | Réussi | Réussi |
| Ouverture effective de la notice de Bab Mansour depuis la fiche | Réussi | Bonne URL ouverte, **contenu bloqué HTTP 429** |
| Héri es-Souani → Bou Inania, 22/11/2026 10:00, 1 h, 3 km/h, aucun intérêt ni visite imposée | **48 min**, fin **10:48**, carte et étape visibles | **48 min**, fin **10:48**, marche 48, attente 0, visite 0 |
| Bab Mansour → Dar Jamaï, même date/heure, 1 h, 4 km/h, Architecture, Dar Jamaï et Héri obligatoires | Refus explicite ; ancien tracé, liste et durée retirés | Refus explicite ; ancien résumé et anciennes étapes retirés |
| Bab Mansour → Dar Jamaï, 3 h, 4 km/h, Architecture, Dar Jamaï seul obligatoire | **160 min**, fin **12:40**, Dar Jamaï une fois et en dernier, visite **40 min**, avertissements visibles | **160 min**, marche **50**, attente **0**, visites **110** ; Dar Jamaï une fois et en dernier, fin **12:40**, visite **40 min** ; avertissements visibles |

Photo utilisée : `workspace-data/lot-4/images/commons-152724069.jpg`, SHA-256 `b72c679d9c5764c12e203a23efbfd6b0775f89c9dcb51dbdc6395daebd8d727a`. Le modèle réel renvoie le statut `candidate`, avec `bab-mansour` en premier ; aucune réponse de reconnaissance favorable n’a été simulée.

Les requêtes et réponses réelles figurent dans les fichiers `api-events.json` des tentatives. [Comparaison complète des six témoins](../data/lot-7/recette-finale-b/comparaison-temoins.json). Pour comparer les demandes, seul l’ordre de sélection de `required` et `interests` est normalisé ; les réponses sont comparées intégralement, géométries et ordre des étapes compris. Les scénarios de référence ne sont jamais modifiés et la campagne comparative des 48 cas n’a pas été relancée.

La carte React montre le tracé renvoyé, ses repères, les rues GeoJSON et l’attribution **© OpenStreetMap contributors**. Le contrôle automatisé vérifie la présence de la polyligne pour un parcours accepté, son absence après refus, l’ordre de la liste et la concordance de l’extrémité renvoyée avec l’arrivée. Les captures finales ont été prises après chargement des rues et fin de l’animation de cadrage. Cela ne constitue pas une vérification de terrain des accès piétons.

## Erreurs, clavier et écran étroit

- **API indisponible :** injection explicite d’une réponse HTTP 503 dans le serveur de recette isolé. React affiche l’erreur de reconnaissance, réactive le bouton et réussit le réessai. Streamlit affiche l’erreur de catalogue puis recharge les fiches après reprise. L’arrêt physique du processus API pendant un calcul n’a pas été rejoué ; les tests de l’état client couvrent aussi l’effacement après erreur.
- **Modèle indisponible :** le serveur isolé pointe temporairement le chargeur vers un répertoire vide et vide son cache en mémoire. Le véritable endpoint renvoie `unavailable`. Les deux clients affichent le message et ouvrent ensuite Zellige par recherche manuelle. Aucun fichier du Lot 4 n’est déplacé ou changé.
- **Lieux absents :** `/places` est temporairement servi vide. React explique l’indisponibilité et désactive le calcul ; le rechargement restaure le formulaire. Streamlit explique le problème et ne propose aucun calcul invalide.
- **Catalogue vide :** les deux clients affichent l’absence de fiche puis permettent la reprise après restauration du catalogue.
- **Fond de carte en panne :** `/map` renvoie temporairement 503. Les étapes React restent lisibles ; le bouton de reprise recharge les véritables rues GeoJSON.
- **Clavier React :** Tab atteint les actions de navigation, Entrée ouvre la photo ; le focus visible mesuré est de 3 px. Les tests React couvrent également la correction et l’ignorance d’une réponse ancienne.
- **Écran étroit :** à 390 px, recherche et fiche Zellige, puis les trois promenades sont exécutées. Aucun débordement horizontal ; carte, liste, durée, avertissements et dernière visite restent lisibles.

Les pannes sont des injections contrôlées, pas des défaillances spontanées observées. Le serveur de recette ajoute ses contrôles sous `/__recipe/` uniquement dans `scripts.lot7_recette_server` ; l’API de production n’a pas été modifiée. Tous les modes ont été remis à `normal` après chaque cas.

## Anomalies et corrections

**Aucune anomalie applicative reproductible n’a nécessité de modification des interfaces ou des règles métier.** Les reprises concernent uniquement l’outillage de recette :

1. Docker était arrêté ; son démarrage a rétabli l’accès au moteur. Lors de la création du conteneur dédié, `pg_isready` sur socket Unix détectait le serveur temporaire d’initialisation. Le lanceur attend maintenant la disponibilité TCP avant import.
2. Le premier essai Streamlit cliquait pendant la mise à jour du fichier téléversé. Il attend maintenant la disparition de l’erreur précédente avant d’analyser le fichier valide.
3. Une liste multisélection Streamlit restait ouverte et masquait le champ suivant. Le script ferme la liste avec Échap après chaque choix. Le cas des trois promenades passe ensuite.
4. Une attente du nom intégral du fichier ignorait la troncature visuelle appliquée par Streamlit. Cette assertion du script a été retirée ; la réponse réelle de reconnaissance et la confirmation sont vérifiées.
5. Les premières captures de carte pouvaient intervenir durant le cadrage animé. Les captures finales attendent les rues chargées et la fin de l’animation. Aucun changement de carte n’a été nécessaire.

Le contrôle externe restant provient du site `visit-meknes.com` : la navigation depuis Streamlit atteint bien `https://visit-meknes.com/fr/portfolio/bab-mansour-laalej-2/`, mais la page affiche **« HTTP 429 Ralentissez »** et une protection contre les accès répétés. L’erreur et l’arbre de page sont conservés dans `browser-04/browser.json` et sa trace. Aucun contournement de cette protection et aucune nouvelle référence n’ont été introduits.

## Preuves et reproduction

[Synthèse des 24 cas et résultats des suites](../data/lot-7/recette-finale-b/summary.json). Les tentatives sont conservées séparément :

- `browser-01` : 15 réussites, 2 arrêts du script de recette ;
- `browser-02` : promenade Streamlit réussie, assertion de nom de fichier à reprendre ;
- `browser-03` : photo Streamlit réussie ;
- `browser-04` : 6 réussites supplémentaires, 1 blocage externe HTTP 429 ;
- `browser-05` : deux contrôles finaux de carte bureau/écran étroit réussis.

Chaque dossier conserve `browser.json`, `api-events.json` et les captures. Les cinq `trace.zip` ont été retirés du checkout en préparation de la publication. La revue locale des cinq archives a relevé des cookies techniques et aucun indice de session d’équipe authentifiée. Aucune révocation n’a été effectuée. L’équipe a accepté de conserver les archives dans l’historique, dont le commit `5148092cf7a3ad42ca197b20af530a41f4d2085b`. L’inventaire du lot reste le relevé historique de la campagne. Les résultats du tableau sont les derniers résultats de chaque cas, pas une somme artificielle des essais répétés. Exemples : [carte et liste React](../data/lot-7/recette-finale-b/browser-05/react-promenades.png), [promenade React à 390 px](../data/lot-7/recette-finale-b/browser-05/react-mobile-promenades.png), [résultat Streamlit](../data/lot-7/recette-finale-b/browser-02/streamlit-promenades.png), [preuve FNM ouverte](../data/lot-7/recette-finale-b/browser-01/react-source-fnm.png).

Les services de recette sont laissés disponibles aux URL ci-dessus. Pour une nouvelle session isolée, arrêter préalablement les seuls services dédiés enregistrés dans `services.json`, utiliser un nom de conteneur de recette libre et un dossier de sortie neuf ; ne pas réutiliser la base principale. Le mot de passe de la base dédiée a été généré en mémoire et n’est pas enregistré dans les livrables.

```powershell
# Depuis la racine, Docker démarré et ports 18770, 18571, 18532 libres :
npm --prefix frontend ci
npm --prefix frontend run build
& '.\.venv\Scripts\python.exe' -m scripts.lot7_recette_services --output data/lot-7/nouvelle-recette --container tourismo-lot7-b-rejeu-01
# --resume permet seulement de reprendre le conteneur dédié après un démarrage interrompu.
& '.\.venv\Scripts\python.exe' -u -m scripts.lot7_recette_browser --output data/lot-7/nouvelle-recette/browser
# Contrôles sans nouvelle campagne Qwen :
& '.\.venv\Scripts\python.exe' -m pytest -q tests/test_app.py tests/test_lot7_b_streamlit.py
npm --prefix frontend test
npm --prefix frontend run build
```

Pour rejouer un seul cas, ajouter par exemple `--only streamlit-photo-confirmation` au lanceur navigateur avec un nouveau dossier de sortie. Playwright a été installé uniquement dans le venv local ; Chrome installé est utilisé directement. Le dépôt n’ajoute aucune dépendance de production.

**Pour lever les dernières réserves :** rouvrir une fois la notice Bab Mansour depuis Streamlit lorsque la limitation externe aura cessé ; traiter séparément, avec autorisation adaptée, l’écart de fins de ligne des archives du Lot 5. Aucun changement des lots protégés, aucun commit, push, merge ou rebase n’a été effectué. La vérification des accès à Agdal, Qara et Héri es-Souani reste celle du Lot 6 et n’est pas transformée en accès confirmé par cette recette.
