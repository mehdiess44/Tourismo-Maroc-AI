# Lot 8 · Remise locale de Tourismo AI

**État du 30 novembre 2026 — répétition du PC A, recette finale en attente.** Référence applicative de la répétition [cc894423b8127391de6e98dd7a7c193879f0cee6](https://github.com/mehdiess44/Tourismo-Maroc-AI/commit/cc894423b8127391de6e98dd7a7c193879f0cee6). Cette branche ajoute la procédure de remise et un réglage du port de recette PostGIS. Le SHA final sera choisi quand les deux membres auront intégré leurs contributions et pourront tester les mêmes fichiers.

- [Installation depuis un dossier neuf](../README.md)
- [Entrées, sorties et erreurs de l’API locale](lot-8-api.md)
- [Procédure d’export et de restauration PostGIS](lot-8-restauration.md)

## Preuves de la répétition de A

| Contrôle | Résultat observé sur A |
| --- | --- |
| Installation | Copie neuve et venv AMD64 créé avec Python 3.13.3. Git 2.43.0, Git LFS 3.4.0, Node 22.15.0, npm 10.9.2, Docker 29.5.2 et Compose 5.1.3. Le venv complet occupe 1 487 Mio, node_modules 56 Mio. L’image PostGIS 17-3.5 est affichée à 887 MB par Docker. |
| Tests et compilation | pip check réussi, **43 tests Python réussis**, compilation TypeScript et Vite réussie. Quatre avertissements de dépréciation, dont celui de Starlette TestClient. |
| Restauration | L’archive produite sur A a été vérifiée et restaurée dans tourismo_restore, créée depuis template0 dans un second projet. PostgreSQL **17.5** et PostGIS **3.5.2**. La première cible comportait le schéma tiger préchargé. La création depuis template0 a résolu le conflit. [Métadonnées et empreinte](../data/lot-8/restauration-a.json) |
| API sur la base restaurée | Les **12 documents** concordent avec le catalogue candidat. Les **8 lieux** correspondent aux géométries et au réseau, avec SRID 4326 en base. La photo invalide renvoie HTTP 422, puis la vraie photo valide propose bab-mansour en premier. Les témoins renvoient 48 min, le refus et 160 min. [Preuves API, versions Python et empreintes](../data/lot-8/verification-api-a.json) |
| React compilé | Le prototype du lot 7 ouvre la fiche après la photo et transmet bab-mansour. Zellige mène à Dar Jamaï. Les trois témoins passent dans l’ordre, sur le même serveur. Navigation au clavier sur bureau, avec vérification du focus. À 390 px, la liste reste lisible et l’écran ne déborde pas. |
| Streamlit | Photo connue confirmée, notice de Bab Mansour ouverte, départ bab-mansour transmis. Zellige → Dar Jamaï transmet dar-jamai. La planification complète attend le formulaire de B. |
| Panne et reprise | L’arrêt de l’API isolée donne « Connexion au service impossible. Réessayez. » dans Streamlit. Après redémarrage sur la même base, /health répond HTTP 200 et le bouton de reprise recharge le catalogue. Lors d’un essai distinct avec PostgreSQL arrêté, la requête /health a dépassé le délai client de 6 s. |
| Contrôle des promenades | Le rejeu de A au SHA de répétition retrouve les **48 réponses de campagne et 6 témoins** de B, hors temps de calcul. **Zéro violation** sur les **48 réponses acceptées**, témoins compris. Le brut de A est conservé dans output/lot-8/promenades-a.json dans la copie de recette. [Comparaison et mesures](../data/lot-8/comparaison-promenades-a.json) |

Première récupération Git LFS. Le téléchargement automatique des modèles expérimentaux du dépôt a bloqué le checkout initial. Le checkout a été terminé avec le téléchargement automatique désactivé, puis le modèle ONNX du pilote a été récupéré avec une commande Git LFS ciblée. Son empreinte et celle de la galerie correspondent à la recette du lot 7. Le README reprend cette méthode. L’image Docker et certains paquets étaient déjà en cache sur le PC A. La taille du clone local est mesurée et le temps de téléchargement à froid dépend du réseau et du cache.

## Fiches et promenades à l’aveugle

Le corpus du lot 5 est encore candidat. Les [24 questions proposées](../data/lot-5/campagne-proposee.json), le [corrigé](../data/lot-5/corrige-propose.json) et la [grille](../data/lot-5/grille-notation.csv) préparent l’évaluation. Après accord de B, relever les deux SHA-256 gelés et la sortie Qwen liée à ce gel. Archiver son JSONL avant notation et confirmer les 24 identifiants uniques. Le corrigé reste réservé à la notation.

| Critère | Effectif à publier |
| --- | --- |
| Exactitude | Nombre de réponses correctes sur les 16 répondables. Compter une abstention comme une réponse incorrecte. |
| Couverture | Nombre de réponses de fond sur les 16 répondables. |
| Justification | Nombre de réponses de fond entièrement étayées sur toutes les réponses de fond. Indiquer « non calculable » si ce total est nul. |
| Abstention correcte | Nombre d’abstentions explicites et sans spéculation sur les 8 questions inconnues. |

B relit les verdicts et A contrôle les preuves effectivement affichées dans les deux clients. [État du lot 5](lot-5-fiches.md)

Le réseau, les scénarios, le solveur et le validateur de la répétition reprennent la référence e98e593. La campagne compte **16 scénarios × 3 stratégies**, soit **42 acceptations et 6 refus**. Les **6 témoins** s’ajoutent à cette campagne. La validation porte sur les parcours acceptés. Comparer les réponses hors temps de calcul. Toute modification d’un accès ou d’un élément du calcul impose de consigner les parcours touchés, les attentes et le SHA, puis de rejouer sur les deux PC. [Campagne et réserves du lot 6](lot-6-promenades.md)

## Démonstration sur le SHA commun

| Essai | Action et résultat à relever |
| --- | --- |
| Photo et preuve | Charger la photo autorisée de Bab Mansour, confirmer ou corriger le résultat, ouvrir le passage source, puis choisir la fiche comme départ. |
| Recherche manuelle | Chercher Zellige, ouvrir son décor à Dar Jamaï et reprendre dar-jamai comme départ. Réessayer avec le modèle indisponible. |
| Promenades | Rejouer dans l’ordre les témoins du 22 novembre 2026 à 10 h. Le premier donne 48 min. Le refus suivant efface le tracé, la liste et la durée. Le dernier donne 160 min, avec ouvertures inconnues et Dar Jamaï une seule fois en dernière étape, pour 40 min. |

Les demandes exactes sont dans les [témoins HTTP](../data/lot-6/recette-http-a.json). Refaire les essais dans Streamlit et React, puis vérifier React au clavier et sur écran étroit. Couper un service de test isolé, vérifier le message et rétablir le service. Pour chaque écart, relever le SHA, le scénario, le résultat attendu, le résultat observé, la correction et le nouvel essai.

## Preuves attendues pour la décision commune

| Responsable | Preuve à remettre |
| --- | --- |
| B | Installation depuis un dossier neuf en suivant le README. Indiquer toute intervention hors guide. A corrige puis B rejoue les étapes modifiées. |
| B puis A | B transmet l’export et ses métadonnées. A vérifie son SHA-256, le restaure dans une base neuve et contrôle les 12 fiches et les huit lieux. |
| A et B | Lot 5 approuvé et gelé, sorties officielles Qwen notées puis relues. Lot 6 avec preuves visuelles B et décisions sur l’accès à Agdal, Qara et Héri es-Souani. Lot 7 avec promenade Streamlit et parcours photo et fiches React de B intégrés. |
| B | Vision au seuil CLIP gelé, groupes séparés, Top-1 sur les connus, macro-F1 après abstention, confusions, effectifs et inconnues acceptées. Documenter la confirmation ou la correction manuelle. |
| B avec A pour le PC A | Mesures CPU sur chaque PC, même photo et configuration, un worker et PostGIS. Démarrage et première requête séparés de la série à chaud. Exiger 20/20 résultats exploitables, chaque réponse chaude sous 30 s et pic backend au plus 400 Mio. Conserver les durées brutes, le P95, le maximum et la méthode mémoire. |
| B | Vérification de la conservation des photos après succès, erreur puis nouvel envoi valide. Archiver les statuts HTTP et le constat sur les répertoires, la base et les traces. Vérifier les licences, les attributions dont OpenStreetMap, les manifestes, les droits de redistribution et les empreintes. |
| A et B | Reproduction finale des deux clients sur le même SHA. Inscrire la date, les PC testés, les critères atteints et les validations de chacun. |

Les durées sont des estimations du réseau pilote. Les horaires inconnus et les limites d’accès piéton sont deux informations distinctes. La remise locale est achevée lorsque la reproduction sur les deux PC, la restauration de l’export de B et les contrôles qualité sont établis sur le SHA commun.
