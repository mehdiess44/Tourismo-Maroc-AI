# Lot 8 — recette B : vision, CPU et confidentialité

**Exécution réelle sur le PC B : 1er décembre 2026.** Clone `Tourismo-Maroc-AI-recette-B`, SHA Git `14ff60ae4225eb7a17f9c840469351df1aab1ad3`. Aucun commit, push, merge ou rebase effectué. Les fichiers gelés des Lots 4 et 5 et les données de référence du Lot 6 n'ont pas été modifiés.

## Configuration et preuves

- Windows 11 build 26200, Python 3.13.17, FastAPI 0.165.0, Uvicorn 0.55.0, ONNX Runtime 1.32.0, psutil 7.2.2, psycopg 3.3.9, Pillow 12.3.0, NumPy 2.5.5 et python-multipart 0.0.34.
- Worker FastAPI local à un processus effectif, port 18881 ; base PostGIS isolée sur `127.0.0.1:15482/tourismo`, PostgreSQL 17.5, PostGIS 3.5.2, 12 fiches. `TOURISMO_DATABASE_URL` est passé au seul worker, sans enregistrer le mot de passe.
- ONNX `CPUExecutionProvider` seul. Modèle officiel `artifacts/vision.onnx` SHA-256 `583fd1110a514667812fee7d684952aaf82a99b959760c8d7dca7e0ab9839299`. Configuration `artifacts/vision.json` SHA-256 `d7fa92bb991efed4f3f22325de02eabb7a49f65eb41531a2bf4438c6dacd1434`. Ces empreintes correspondent aux fichiers CLIP préparés du Lot 4. Seuil monument gelé : `0.8774516582489014`.
- Manifeste `data/lot-4/manifest.json`, SHA-256 `470e3c824518a65c380a46f8dba4d75ae39058af8ecdeba62ebf498c89a7fa87`. Les JPEG ont été relus et leurs empreintes contrôlées par la commande `check`.
- Mesures et réponses HTTP complètes : [recette-b-mesures-brutes.json](../data/lot-8/recette-b-mesures-brutes.json). Prédictions individuelles et matrices : [vision-b-all-models.json](../data/lot-8/vision-b-all-models.json). Effectifs par classe et partition : [vision-b-manifest-check.json](../data/lot-8/vision-b-manifest-check.json). Journal du worker : [recette-b-worker.log](../data/lot-8/recette-b-worker.log). Protocole exécutable : [lot8_recette_b.py](../scripts/lot8_recette_b.py).

## Reconnaissance visuelle

Le manifeste comporte **45 photos** : 26 entraînement, 9 validation, 10 test. Le test compte 5 Bab Mansour, 4 Héri es-Souani et 1 inconnue. La galerie CLIP comporte 26 références, toutes d'entraînement. `compare_vision check` a vérifié les empreintes des 45 JPEG, l'unicité des photos, la séparation des groupes entre partitions et l'absence de groupe, d'empreinte ou de source du manifeste pilote dans le test. Le test est donc indépendant de la galerie selon ces métadonnées et les empreintes ; une similarité visuelle non identique reste possible.

Le modèle officiel CLIP a été inféré sur les **10 images de test réelles** avec le seuil gelé. Le résultat reproduit exactement la matrice du test final du Lot 4. Top-1 avant abstention : **9/9 images connues**. Après abstention : **macro-F1 = 0,296296** sur les classes Bab Mansour, Héri es-Souani et inconnue ; **0/1 inconnue acceptée**. Sept des neuf connues sont également abstinentes. La matrice indique les effectifs réels, lignes attendues et colonnes prédites :

| Attendu \\ Prédit après seuil | Bab Mansour | Héri es-Souani | Abstention |
| --- | ---: | ---: | ---: |
| Bab Mansour | 0 | 0 | 5 |
| Héri es-Souani | 0 | 2 | 2 |
| Inconnue | 0 | 0 | 1 |

La photo de test connue `commons-185744639` a reçu HTTP 200, statut `uncertain`, meilleur score Bab Mansour `0,864902` sous le seuil. La recherche manuelle `GET /catalog?q=Bab%20Mansour&kind=monument` a renvoyé `bab-mansour` et `GET /entities/bab-mansour` a ouvert la fiche HTTP 200. **Correction manuelle vérifiée au niveau API** ; le clic effectif dans React ou Streamlit n'a pas été rejoué ici. L'inconnue `commons-49023822` a aussi reçu `uncertain` avec un meilleur score de `0,827408`.

**Verdict vision :** mesures et indépendance vérifiées. Le seuil protège l'unique inconnue de test, mais la couverture des connues après seuil est faible (2/9). Aucun nouveau seuil n'a été calibré ; ce point reste une anomalie qualité à arbitrer avant de qualifier la reconnaissance comme satisfaisante.

## Charge CPU

Le chronomètre de démarrage part du lancement du processus et s'arrête au premier `/health` valide, avant chargement du modèle dans le worker : **2,431 s**. La **première** photo valide `commons-152724069` inclut chargement ONNX et inférence : **1,192 s**, HTTP 200, Bab Mansour premier. Le point de contrôle du fournisseur ONNX est interrogé *après* cette première photo. Un envoi invalide, un second valide, une inconnue et une connue abstinente précèdent la série à chaud. La série utilise ensuite la même photo JPEG autorisée, sans redémarrer le worker.

Les **20/20** reconnaissances chaudes ont reçu HTTP 200 et une réponse exploitable. Durées individuelles en secondes, dans l'ordre : `0,219; 0,247; 0,192; 0,207; 0,195; 0,179; 0,205; 0,223; 0,187; 0,207; 0,224; 0,217; 0,187; 0,215; 0,189; 0,191; 0,211; 0,171; 0,170; 0,206`. P95 empirique au rang 19/20 : **0,224 s** ; maximum : **0,247 s**. Pic mémoire du **PID effectif du worker FastAPI**, compteur Windows `peak_wset` lu par psutil après la série : **225,8 Mio** ; RSS final : 209,9 Mio. Le PID du lanceur Windows et celui du worker sont consignés séparément dans le brut.

**Critères Lot 8 : réussis** — 20/20 réponses exploitables, chacune strictement sous 30 s, pic worker inférieur ou égal à 400 Mio. Ces mesures concernent ce PC, ce modèle, cette image et cette série ; elles ne prouvent pas le comportement du PC A.

## Confidentialité des photos

Le worker a été lancé avec `TEMP`, `TMP` et `TMPDIR` pointant vers un répertoire temporaire isolé et vide. Le journal de cette exécution n'existait pas avant le lancement. La base contenait avant essai les tables `public.entities` et `public.spatial_ref_sys`, 12 fiches, et son export SQL de données avait le SHA-256 `e5632fc28c6c48470a3188603ebde5c8e6b4905090d23bdb38945e6bd6e60cb5`.

Séquence HTTP observée : photo valide **200**, fichier invalide **422**, nouvel envoi valide **200**. Le répertoire temporaire était vide après chacun de ces essais, après les reconnaissances supplémentaires et après la série à chaud. Le journal du worker mesure 203 octets. Aucune des trois photos envoyées n'y a été retrouvée en octets bruts, Base64 ou hexadécimal ; même contrôle sur l'export de données PostgreSQL après les essais. L'export est identique octet pour octet avant et après, les 12 fiches et la taille de base sont inchangées. Aucune donnée binaire photo n'a été écrite dans le rapport ni dans les journaux.

**Critère confidentialité : réussi dans ce périmètre isolé.** Le contrôle couvre les fichiers temporaires du processus, son journal et l'export logique de la base. Il ne démontre pas l'absence d'une copie transformée, ni ne sonde tous les journaux système Windows ou Docker. Le multipart de ces petites photos peut rester en mémoire ; aucune persistance n'a été observée.

## Reproduction

Depuis le clone B, avec le venv et le conteneur PostGIS de recette déjà préparés :

```powershell
git rev-parse HEAD
.venv/Scripts/python.exe -m scripts.compare_vision check data/lot-4/manifest.json workspace-data/lot-4/images > data/lot-8/vision-b-manifest-check.json
.venv/Scripts/python.exe -m scripts.compare_vision test data/lot-4/manifest.json workspace-data/lot-4/images workspace-data/lot-4/prepared-b-common data/lot-4/model-decision.json data/lot-8/vision-b-all-models.json
.venv/Scripts/python.exe -m scripts.lot8_recette_b
```

La commande `test` et le script HTTP créent leurs sorties avec le mode exclusif ; retirer ou renommer les **sorties de cette recette uniquement** avant un nouveau passage. Le script attend le conteneur `tourismo-lot8-b-db-1` sur le port 15482, récupère son mot de passe uniquement en mémoire et échoue si le port API 18881 est occupé. Aucune modification du code applicatif n'a été nécessaire.

## Points restants

- Décider si la couverture de 2/9 images connues après seuil est acceptable pour le pilote ; tout changement de seuil demanderait une nouvelle validation et ne fait pas partie de cette recette du gel.
- Rejouer la correction après abstention dans les deux clients si une preuve de parcours utilisateur complet est exigée.
- Répéter les mesures CPU et la décision commune sur le PC A, puis traiter les autres contrôles du Lot 8 hors de cette mission.
