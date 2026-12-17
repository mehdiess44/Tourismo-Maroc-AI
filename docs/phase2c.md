# Tourismo-Maroc AI · Phase 2C

## Résultat utilisable pour la soutenance

Le candidat retenu est la fusion à 75 % Ridge et 25 % CLIP, avec pondération des groupes d’auteurs et 39 photographies admises de la réserve. L’encodeur ONNX reste gelé. Le candidat tourne sur CPU et répond au maximum avec un monument. Il peut s’abstenir.

| Candidat | Top-1 brut | Couverture des monuments | Couverture minimale | Précision des réponses | Hors catalogue | Macro-F1 |
|---|---:|---:|---:|---:|---:|---:|
| V1 CLIP Top-2 de B | 80 % | 34 % | 16,7 % | 100 % | 0/20 | 0,496 |
| V2 de B | 82 % | 62 % | 33,3 % | 100 % | 0/20 | 0,768 |
| V3 avec réserve | 86 % | 70 % | 50 % | 100 % | 0/20 | 0,829 |
| **V3 avec réserve et poids par groupe** | **90 %** | **70 %** | **50 %** | **100 %** | **0/20** | **0,829** |
| V3 à deux prototypes par classe | 90 % | 70 % | 45,5 % | 100 % | 0/20 | 0,832 |
| V3 à deux cadrages | 92 % | 52 % | 16,7 % | 100 % | 0/20 | 0,679 |

Les 70 images ont servi à choisir les candidats et les seuils. V3 donne 35 réponses correctes sur 50 photos connues, quatre de plus que V2. Le minimum de 70 % par classe est atteint pour trois monuments. Les prototypes améliorent légèrement la macro-F1, au prix d’une couverture minimale plus faible. Les variantes réserve et groupes donnent la même couverture minimale, macro-F1 et couverture globale après abstention. Le coût à l’inférence étant identique, le Top-1 brut a départagé ces deux variantes. Le groupe pondéré arrive en tête.

| Monument | Correct V2 | Correct V3 | Couverture V3 | Succès supplémentaires pour atteindre 70 % sur ce lot |
|---|---:|---:|---:|---:|
| Agdal | 4 | 4/6 | 66,7 % | 1 |
| Bab El Khemis | 4 | 4/4 | 100 % | 0 |
| Bab Mansour | 3 | 5/6 | 83,3 % | 0 |
| Bou Inania | 6 | 6/6 | 100 % | 0 |
| Dar Jamaï | 5 | 6/11 | 54,5 % | 2 |
| Héri es-Souani | 2 | 3/6 | 50 % | 2 |
| Moulay Ismaïl | 4 | 4/6 | 66,7 % | 1 |
| Habs Qara | 3 | 3/5 | 60 % | 1 |

## Données et expériences

Les 44 réserves positives autorisées ont été inspectées sur planches et contrôlées par licence, auteur rapproché, groupe, source, SHA-256, dHash et pHash. Les groupes de validation et du test historique restent isolés. Trois vues d’Agdal manquaient de repères utiles et deux vues de Héri étaient trop proches d’une vue de la même série. Les 39 ajouts sont répartis entre Héri (18), Bab Mansour (10), Agdal (3), Bou Inania (4) et Moulay Ismaïl (4). La réserve ne fournit aucune vue de Dar Jamaï, Habs Qara ou Bab El Khemis.

Le nouveau manifeste conserve les 256 affectations d’origine et ajoute uniquement 39 références train. Le train contient 162 originaux et 648 transformations. CLIP extrait des vecteurs de 512 dimensions. Ridge pondère les classes, les groupes au sein d’une classe et les vues de chaque original. L’alpha 0,01 a été retenu par validation à cinq plis par groupe. Les plis évaluent uniquement les originaux. Le score combine le Ridge standardisé et la similarité maximale de CLIP par classe. Les seuils utilisent le score, la marge entre deux classes distinctes et la similarité minimale. Le programme regroupe les seuils par lots et calcule la précision sur toutes les réponses acceptées.

Le diagnostic V2 attribue dix refus à de bonnes premières prédictions. Sept butent uniquement sur le score fusionné, deux sur la similarité et une sur les deux. Parmi les neuf mauvais classements bruts, trois confondent Héri avec Qara. Priorité future aux vues des arcades et des espaces intérieurs, avec une vérification des étiquettes. Les onze images de validation de Dar Jamaï appartiennent à un seul groupe. Les données restent trop concentrées pour prouver la généralisation.

Trois sous-agents Antigravity ont examiné le protocole de réserve, les variantes Ridge/prototypes et les contrôles Docker/API. Codex a vérifié leurs recommandations sur le code et les données locales.

## Démarrer sur le PC A

Ouvrir [le conteneur de démonstration local](http://127.0.0.1:18883/) s’il est actif. La route de santé indique l’empreinte de la configuration et celle de l’encodeur.

Démarrage autonome sans base de données externe. Le catalogue embarqué prend le relais. Dans PowerShell, depuis la racine du clone avec Git LFS restauré.

```powershell
docker build -t tourismo-phase2c:final .
docker run --rm -p 127.0.0.1:18885:8000 -e TOURISMO_VISION_CANDIDATE=/app/configs/vision-meknes-final.json tourismo-phase2c:final
```

Ouvrir [le guide sur le port 18885](http://127.0.0.1:18885/). Pour la recette avec PostGIS, utiliser une base dédiée initialisée par `python -m scripts.load_postgis`. Pour un retour V2, choisir `/app/configs/vision-meknes-ridge-v2.json` et relancer le conteneur. Le démarrage sans variable active le mode historique. Un chemin erroné arrête le serveur avec un diagnostic dans les journaux. Les scores fusionnés ne sont pas des probabilités.

## Reproduire les expériences

Depuis un clone avec historique complet et binaires Git LFS, utiliser un venv avec `requirements-runtime.lock`, les outils de test et le paquet `onnx` pour la suite historique. Installer NumPy, Pillow et ONNX Runtime aux versions de `requirements-runtime.lock`. Le rendu PNG/SVG demande aussi Matplotlib. La sortie V2 recalculée va dans le répertoire des expériences.

```powershell
python delivery/vision8/restore.py
python -m scripts.verify_delivery
python -m scripts.validate_dataset
python -m scripts.audit_phase2c_reserve --review data/vision-final/phase2c-reserve-review.json
$env:OPENBLAS_NUM_THREADS = '1'
python -m scripts.phase2c --modes reserve group prototypes multi_view
```

La commande de campagne encode, entraîne et rapporte la validation. Les caches sont identifiés par les empreintes des images, du modèle, du prétraitement, du code et par les versions des dépendances. `python -m scripts.freeze_phase2c` permet de régénérer une configuration candidate dans un clone consacré à la reproduction. Vérifier la parité de décisions sur un serveur local avec `scripts.verify_phase2c_http`. Pour reconstituer les variantes de B, exécuter d’abord `python -m scripts.diagnose_clip_validation`, puis suivre les modules Ridge de son rapport.

## Recette du candidat gelé sur le PC A

- Suite Python avec historique Git complet, test PostGIS passé séparément sur une base dédiée et six tests Vitest. Le build TypeScript/Vite et le build Docker aboutissent.
- Le conteneur avec PostGIS répond avec l’empreinte V3, reproduit les 70 décisions et retourne HTTP 422 pour un fichier invalide. Une configuration manquante arrête le serveur. Le démarrage en mode historique fonctionne après retrait de la variable.
- La latence HTTP V3 mesurée après échauffement sur les 70 validations est de 126,9 ms en médiane et 306,0 ms au p95. Cette mesure dépend de la charge du PC. La mesure locale du calcul seul donne 165,2 ms en médiane et 176,2 ms au p95 pour V3 pondérée, contre 333,4 et 352,6 ms pour la variante à deux cadrages.
- Edge a vérifié trois écrans sur cinq fenêtres de 375 à 1920 px, l’ouverture des huit fiches après reconnaissance, le lien Bou Inania vers le zellige, la reprise de photo, les erreurs et la promenade de 112 minutes avec carte. La recette mobile est une émulation de dimensions sur le PC A.

## Validation indépendante à conduire après la soutenance

Le test historique de 63 images est déjà exposée et ne doit servir de preuve indépendante. Constituer un nouveau lot avec huit classes et hors catalogue, par auteurs et séquences inédits. Prévoir des vues mobiles, intérieures et extérieures, des angles difficiles et des lieux voisins ressemblants. Fixer les objectifs et les tailles avant le test. Pour une borne binomiale unilatérale à 95 % sous 2 % de fausses acceptations, il faut au moins 149 inconnues indépendantes et zéro erreur. Un résultat observé de 0/20 sur les inconnues actuelles laisse une borne supérieure de 13,9 % sous hypothèse d’indépendance.

Préparer un verrou avec `test_manifest_sha256`, `config_sha256`, `config_lock_sha256`, `model_sha256` et `code_sha256` pour l’inférence et l’évaluateur. L’évaluateur contrôle l’intégrité, les recoupements d’auteurs, de groupes, de sources et d’images, puis consomme une passe par manifeste dans son répertoire de résultats. Conserver ce marqueur. Les noms de fichiers et formats d’empreintes suivent les manifestes actuels.

```powershell
python -m scripts.test_phase2c_independent --seal --config configs/vision-meknes-final.json --freeze workspace-data/test-frais/freeze.json --manifest workspace-data/test-frais/manifest.json
python -m scripts.test_phase2c_independent --config configs/vision-meknes-final.json --freeze workspace-data/test-frais/freeze.json --manifest workspace-data/test-frais/manifest.json --images workspace-data/test-frais/images --output workspace-data/test-frais/evaluation/test.json
```

Publier précision, couverture, fausses acceptations, intervalles par classe et limites d’échantillonnage. En cas d’échec, conserver le statut expérimental et constituer un nouveau test indépendant après la prochaine modification.
