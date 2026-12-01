# Lot 8 · Remise locale de Tourismo AI

## Revue des huit lots du 1er décembre 2026

**Candidate applicative finale testée sur A : `7de2717`.** Les 94 tests Python, les 6 tests React et la compilation TypeScript/Vite réussissent. Les 24 cas navigateur ont passé sur ce même SHA en deux exécutions : 23 à la première, puis la source de Bab Mansour dans Streamlit après la levée de la limitation HTTP 429. La reprise du catalogue React se fait désormais depuis le bouton affiché à l’utilisateur. Le protocole de mesure CPU et le backend sont identiques à `aa46b00`. [Preuves par cas](../data/lot-8/recette-interfaces-a.json)

**L’export de B est restauré et utilisable sur le PC A.** B a testé `14ff60a` et déposé ses mesures dans `16d3e90`. La tête GitHub examinée est `599affb`, qui comprend aussi la recette navigateur publiée dans `5148092`. La restauration a été contrôlée avec l’API `ef900b5`, les deux clients avec `07519f1`, puis les derniers contrôles avec `aa46b00`. Entre ces deux dernières révisions, seuls les scripts de recette ont changé.

| Lot | Preuve disponible | Décision ou travail restant |
| --- | --- | --- |
| 1 · Catalogue | Les 8 monuments et 4 familles sont accessibles par identifiant. Les 29 faits monumentaux et 16 faits artisanaux ont fait l’objet des revues documentaires. Les fiches artisanales des deux clients précisent la limite d’identification d’un objet à partir d’une photo. [Revue des monuments](lot-5-b-revue-croisee.md) · [Revue de l’artisanat](lot-5-a-revue-artisanat.md) | Rattacher la revue initiale des exemples et contre-exemples au registre d’admission avec le binôme. |
| 2 · Audit photo | Le registre reconstitué recense 131 candidats. Les décisions couvrent les 12 classes. Le contrôle du manifeste a retrouvé les 45 JPEG, les empreintes et les groupes du gel utilisé au lot 4. [Décisions par classe](../data/lot-4/class-decisions.csv) · [Registre reconstitué](../data/lot-4/audit-candidates.json) | Retrouver le registre gelé d’origine ou faire accepter explicitement le dossier reconstitué par les deux membres. |
| 3 · Faisabilité CPU | La chaîne réelle de reconnaissance, le rejet suivi de reprise et la lecture PostGIS ont été reproduits sur A, B et Docker. [Rapport des deux PC](lot-3-faisabilite.md) | Faisabilité locale validée. Le rapport historique rattache la remise commune au registre du lot 2 et à la relecture. L’hébergement est hors de la livraison locale. |
| 4 · Comparaison visuelle | Lot clos dans le dépôt. Le rejeu de A retrouve les prédictions et les métriques de B pour CLIP et ResNet-50. Pour CLIP, premier candidat correct sur 9/9 connues, 2/9 acceptées au seuil gelé, 0/1 inconnue acceptée. Les quatre familles artisanales restent en recherche manuelle. [Comparaison](lot-4-comparaison.md) · [Rejeu du gel](../data/lot-8/recette-interfaces-a.json) | A et B doivent décider si cette couverture convient pour la remise visiteur. Une nouvelle calibration demande des groupes indépendants. |
| 5 · Fiches et Qwen | Gel, JSONL officiel et 24 verdicts contrôlés par les tests intégrés. Grille A avant correction éditoriale : exactitude 12/16, couverture 15/16, justification 1/19, abstention correcte 3/8. [Grille et divergences](lot-5-a-revue-campagne.md) | B doit relire Q12 (réponse de fond) et Q13 (affirmation « principalement »), puis consigner l’accord ou le désaccord. |
| 6 · Promenades | Même référence de calcul sur A et B. 42 acceptations et 6 refus sur 48, plus 6 témoins. Les captures B de la recette du lot 7 et les six réponses HTTP concordantes couvrent la demande de preuve visuelle du lot 6. [Comparaison A/B](../data/lot-6/comparaison-ab.json) · [Témoins B](../data/lot-7/recette-finale-b/comparaison-temoins.json) | Pour Agdal, Qara et Héri, documenter l’accès praticable ou convenir d’une restriction. Les corridors et trajets concernés sont déjà recensés. [Périmètre](../data/lot-6/perimetre-reserves-a.json) |
| 7 · Interfaces | A a validé 24 cas navigateur distincts après reprises. Les six réponses aux trois demandes de référence concordent intégralement. B a documenté 23/24 cas sur `f8c92ff`. [Détail des essais A](../data/lot-8/recette-interfaces-a.json) · [Recette B](lot-7-recette-finale.md) | B doit reproduire sur la candidate partagée la source de Bab Mansour dans Streamlit et les parcours touchés par les corrections. |
| 8 · Remise locale | Archive de B restaurée depuis `template0`. Les 12 documents SQL et HTTP correspondent au catalogue et les 8 points SRID 4326 correspondent au réseau. Les trois témoins HTTP reproduisent 48 min, un refus et 160 min. [Preuve SQL et HTTP](../data/lot-8/restauration-b-sur-a.json) | Obtenir le relevé d’installation indépendante de B avec les éventuels écarts au README et sa validation du SHA partagé. La recette de charge B cite un clone et un venv préparés. |

### Mesures de remise sur les deux PC

Même ONNX CLIP, même galerie, même photo autorisée `commons-152724069`, un worker CPU et une base PostGIS. Le P95 est la 19e valeur de la série de 20 durées triées.

| Machine et SHA applicatif ou de recette | Démarrage jusqu’à la santé | Première photo | Série chaude | P95 | Maximum | Pic worker |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| PC B, Windows 11, AMD, Python 3.13.17, `14ff60a` | 2,431 s | 1,192 s | 20/20 | 0,224 s | 0,247 s | 225,8 Mio |
| PC A, Windows 11, Intel, Python 3.13.3, `aa46b00` | 1,400 s | 0,949 s | 20/20 | 0,121 s | 0,123 s | 227,2 Mio |

Chaque PC a obtenu HTTP 200, 422, puis 200. Les répertoires temporaires inspectés étaient vides, le contenu de l’export logique avant et après était identique, et la recherche des photos en brut, Base64 et hexadécimal dans le journal du worker et l’export n’a trouvé aucune occurrence. Le journal brut cité par B est absent de `16d3e90` et de `599affb`. Son relevé contient sa taille, son empreinte et le résultat du contrôle. [Brut de B](../data/lot-8/recette-b-mesures-brutes.json) · [Brut de A](../data/lot-8/recette-a-mesures-brutes.json) · [Journal de A](../data/lot-8/recette-a-worker.log)

Sur A, **94 tests Python et 5 tests React** passent sur `07519f1`. TypeScript et Vite compilent. Les deux échecs d’intégrité d’archives signalés sur le SHA historique de B sont couverts par les tests verts de la révision intégrée. La recette conserve le modèle et les seuils gelés. Le rang explicite et la version ONNX figurent désormais dans les réponses de reconnaissance. Un checkout de contrôle avec `core.autocrlf=false` restitue les mêmes octets pour 11 entrées représentatives des lots 4, 5, 6 et 8.

Pour la redistribution du pilote, les crédits, les licences individuelles des photos et les transformations sont décrits avec le manifeste du lot 4. La provenance de l’encodeur ONNX figure dans les actifs du lot 3 et l’attribution OpenStreetMap est affichée sur la carte. [Photos](../data/lot-4/manifest.json) · [Encodeur](lot-3-assets.md) · [Attribution cartographique](lot-7-recette-finale.md)

### Correspondance avec le cahier des charges

| Exigences | Contrôle et portée |
| --- | --- |
| F01–F05, F15, F16 | Les deux clients utilisent la même API pour la reconnaissance, la correction et la recherche. Zellige ouvre Dar Jamaï et transmet ce départ à la promenade. Les candidats sont ordonnés, filtrés par type et portent le rang, le score et le SHA-256 du modèle chargé. La vision du pilote couvre deux monuments. [Contrat HTTP](lot-8-api.md) · [Parcours navigateur](../data/lot-8/recette-interfaces-a.json) |
| F06–F08, IA05 | Les dossiers documentent les passages, les formulations retenues et les affirmations écartées. Les réponses Qwen avant correction sont archivées séparément des fiches publiées. La notation A est reproductible et deux arbitrages restent à relire par B. [Dossiers monumentaux](../data/lot-5/dossiers-monuments-a.json) · [Revue du corpus et des sorties](lot-5-a-revue-campagne.md) |
| F09–F14, D05, IA06 | Les cas contrôlés couvrent contraintes, horaires connus ou inconnus, étapes obligatoires, refus et validateur indépendant. Les témoins des interfaces établissent la concordance du tracé, de l’ordre et des durées. La praticabilité des trois accès reste une décision distincte. [Validation](lot-6-b-validation.md) · [Comparaison](../data/lot-6/comparaison-ab.json) |
| D01–D04, IA01–IA03, IA08 | Les 45 photos admises ont un crédit, une licence, une source et un groupe. Les partitions ont été vérifiées et les deux modèles rejoués sur le test gelé. Le registre initial du lot 2 reste manquant. Les résultats artisanaux sont déclarés non mesurés faute de classe admise. [Décisions](../data/lot-4/class-decisions.csv) · [Test final](../data/lot-8/vision-b-all-models.json) |
| IA04 | L’export ResNet-50 dispose d’une comparaison PyTorch/ONNX sur validation. Pour CLIP, A a comparé le modèle quantifié et le FP32 de la même révision amont. Les neuf premiers candidats concordent. L’unique inconnue est acceptée en FP32 et refusée par le modèle livré au seuil gelé. [Écarts, latence et mémoire](lot-4-comparaison.md#effet-de-la-quantification-clip-sur-la-validation) |
| D06, Q05–Q08 | Les tests d’API couvrent les demandes invalides, les erreurs de décodage et la taille des photos. Les clients gèrent l’indisponibilité, la reprise, l’absence de résultat, le clavier et l’écran étroit. Le visiteur utilise les routes publiques de consultation et les calculs. La synchronisation du catalogue utilise un script de maintenance avec ses paramètres fournis par l’environnement. [Contrat de l’API](lot-8-api.md) · [Tests API](../tests/test_app.py) |
| Q01–Q04 | Les durées individuelles, le processus mesuré et les contrôles de confidentialité des deux PC sont consignés ci-dessus. Les résultats concernent la chaîne locale à un worker. |
| Q09–Q10 | L’archive de B a été restaurée. Les tailles et SHA-256 des six fichiers de remise ont aussi été revérifiés sur A : catalogue, réseau, rues, scénarios, galerie et ONNX. Le relevé de l’installation indépendante de B reste attendu. [Empreintes de référence](../data/lot-8/verification-api-a.json) · [Restauration](lot-8-restauration.md) |
| IA07 | Aucune session d’évaluation de satisfaction avec des testeurs distants n’est documentée. Satisfaction non mesurée. |

Les sections datées du 30 novembre ci-dessous conservent la chronologie de la répétition avec l’export de A.

## Recette après les livraisons de B

**30 novembre 2026 — version prête pour l’installation et la recette du PC B.** Derniers pushes de B examinés : 460ae759dfe9649a13b5627f41496254309d441c sur lot-5 et 67ceb9b5ac72bcd0d5297ab5488dce37ba8ec0c2 sur lot-7. Les publications de A intégrées sont 653f5586a71854680ccbe19930cda75fb3fd90e9 et c8bddf6b2410aa0e138f3f9493879540df4d1b91. **SHA testé du lot 8 : 642fa6f23b2005ff86f569d58242696e34c9bc69**. Le commit de ce rapport ajoute la documentation de la recette.

| Contrôle | Reproduit sur A |
| --- | --- |
| Environnement | Python 3.13.3 dans le venv neuf préparé pour lot-8, Node 22.15.0 et PostGIS de recette isolé pour les appels HTTP. Le contrôle de dépendances est réussi. |
| Tests intégrés | **92 tests Python et 5 tests React** réussis. Compilation TypeScript et Vite réussie. Quatre avertissements de dépréciation tiers en Python. |
| Données et artefacts | Les empreintes du catalogue, du réseau, de la galerie et du modèle ONNX correspondent à la répétition. Le JSONL rétabli conserve le SHA-256 annoncé par B. |
| API et client compilé | React répond HTTP 200. L’API sert les 12 fiches PostGIS et les huit lieux. La vraie photo propose Bab Mansour au premier rang. Les trois réponses HTTP sont identiques aux témoins du lot 6. |
| Interfaces | Les parcours navigateur et les reprises ont été reproduits sur A sur le SHA applicatif f07a282, dont le frontend, Streamlit, l’API et le catalogue sont identiques à la version intégrée. Les cas d’interface simulés sont signalés dans le rapport du lot 7. |

Le lot 5 comprend désormais une **campagne réelle de B et une notation indépendante de A**. B doit relire les écarts de notation de Q12 et Q13. Le lot 6 n’a pas reçu de nouveau push. Réseau, scénarios, solveur et validateur n’ont pas changé. Les preuves visuelles B et les décisions d’accès pour Agdal, Qara et Héri es-Souani restent attendues. Le lot 7 comprend les deux contributions de B et les correctifs Streamlit testés par A. La reproduction navigateur de B reste à faire.

**Point de reprise de la remise** — B installe depuis le README avec la tête publiée du lot 8 et remet son relevé, son export PostGIS et les preuves de vision, de charge CPU et de confidentialité. A restaurera cet export à réception. Le présent bilan conserve la preuve de restauration de répétition issue de A. A et B consigneront la recette commune et la décision d’accès avant la clôture.

[Revue Qwen de A](lot-5-a-revue-campagne.md) · [Recette des interfaces de A](lot-7-interfaces.md) · [Campagne et réserves d’accès](lot-6-promenades.md)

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
