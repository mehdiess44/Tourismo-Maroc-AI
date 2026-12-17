# Évaluation de la reconnaissance au 16 décembre 2026

Le moteur CLIP sur ONNX Runtime CPU garde 14 références de Bab Mansour et 12 de Héri es-Souani. Les vecteurs reconstruits sont identiques à ceux du commit 950838c. Aucun des deux monuments n’atteint la cible de réponse. Les six autres restent accessibles par le catalogue.

## Données et collecte

Les [décisions du lot 4](../data/lot-4/class-decisions.csv) et [l’audit](../data/lot-4/audit-candidates.json) donnent les effectifs suivants. Les 52 pistes des six classes absentes sont en attente, sans licence documentée. Le classeur local d’audit ne contient aucune image intégrée. Les 124 nouvelles pistes de collection du lot 4 concernent les deux classes déjà présentes.

| Classe | Pistes | Approuvées | Déficit minimal images / groupes |
| --- | ---: | ---: | ---: |
| bou-inania | 9 | 0 | 20 / 6 |
| moulay-ismail | 4 | 0 | 20 / 6 |
| dar-jamai | 3 | 0 | 20 / 6 |
| bab-el-khemis | 12 | 0 | 20 / 6 |
| agdal | 10 | 0 | 20 / 6 |
| qara | 14 | 0 | 20 / 6 |

Il manque au moins 120 photos et six groupes indépendants par classe. Prévoir aussi des négatifs variés, dont des portes et médersas ressemblantes, intérieurs, rues et photos sans monument. Ces minima permettent d’ouvrir une campagne, sans garantie de généralisation.

1. Tenir les pistes hors du manifeste jusqu’à vérification humaine du sujet, de la licence, des conditions de redistribution, de l’auteur et de la provenance. Conserver id, kind, label, source, direct_url si disponible, author, license, group, sha256, status et partition selon le [manifeste](../data/lot-4/manifest.json). Archiver en plus la date et les conditions de prise de vue. Varier orientation, distance, météo, lumière et occultations.
2. Garder ensemble les vues d’une même séance, d’un auteur sur une même série, les recadrages et les rafales. Réserver au moins deux groupes au test de chaque classe. Écarter les témoins du pilote du test. Répartir les inconnues (label nul) entre validation et test uniquement.
3. Le responsable des données lance collect_gallery sur les JPEG approuvés avant le gel. Il vérifie les empreintes, les groupes, les doublons binaires et les rapprochements dHash à cinq bits ou moins. Il peut récupérer les fichiers HTTPS de Wikimedia déjà documentés avec empreinte et licence admissible. Fournir localement les autres originaux autorisés. Examiner review.json et retirer les doublons avant de relancer. Une empreinte perceptuelle ne détecte pas toutes les variantes.
4. Geler le manifeste puis lancer prepare dans un répertoire neuf. Le script utilise uniquement train pour les vecteurs et validation pour les seuils. Il rejette les sources répétées. Conserver lock.json sous contrôle de version avant de transmettre le lot de test à un évaluateur indépendant. Tester une seule fois sur un nouveau lot réservé avant toute promotion. Le script vérifie le gel, il ne contrôle pas les permissions de l’évaluateur.

```powershell
python -m scripts.collect_gallery data/lot-4/manifest.json workspace-data/lot-4/images
python -m scripts.vision_campaign prepare tmp/campagne
python -m scripts.vision_campaign test tmp/campagne
python -m scripts.verify_delivery
```

La collecte locale sur les 45 images a signalé zéro paire proche. Deux préparations ont reproduit le SHA-256 de la galerie livrée. Le [rapport de test](../data/vision-test.json) contient les empreintes du modèle, de la galerie et du manifeste. La version HTTP identifie le binaire ONNX seul.

## Décision et résultats

Pour chaque monument, conserver la plus grande similarité cosinus de ses références. Accepter le premier si sa similarité atteint 0,87745 et si son avance sur le meilleur autre monument atteint 0,03. La grille explore les similarités observées en validation et des marges de 0,01 à 0,20. Elle minimise d’abord les acceptations hors catalogue puis les erreurs, maximise le rappel minimal et la somme des F1, et privilégie les seuils les plus stricts en cas d’égalité.

[Validation](../data/vision-validation.json) sur neuf photos, dont une inconnue. Quatre réponses correctes sur quatre pour Bab Mansour et trois sur quatre pour Héri. L’inconnue est rejetée. Le test utilise des groupes disjoints, mais il s’agit d’une réévaluation du test historique déjà publié, sans nouveau test aveugle.

| Vérité du test | Bab Mansour | Héri es-Souani | Abstention |
| --- | ---: | ---: | ---: |
| Bab Mansour | 0 | 0 | 5 |
| Héri es-Souani | 0 | 2 | 2 |
| Hors catalogue | 0 | 0 | 1 |

| Classe | Précision des réponses | Rappel | F1 | Réponse sur la classe |
| --- | ---: | ---: | ---: | ---: |
| Bab Mansour | indéfinie (0 réponse) | 0 % | 0 | 0 % |
| Héri es-Souani | 100 % (2/2) | 50 % | 0,667 | 50 % |

Les dix photos appartiennent à six groupes. Réponse globale 20 %, abstention 80 %, réponse sur monuments connus 2/9. La matrice est identique à celle du [pilote CLIP](../data/lot-4/final-test-results.json). Le changement garantit le retrait des suggestions en cas de doute. Aucune comparaison à huit classes n’est possible.

Les écarts à la cible de réponse de 70 % sont de 70 et 20 points. Deux réponses correctes ne suffisent pas à établir une précision de 95 %. Avec zéro faux positif sur une seule inconnue, la borne supérieure binomiale unilatérale à 95 % est de 95 %. Pour descendre sous 2 % avec zéro erreur, il faudrait au moins 149 inconnues indépendantes et représentatives. La corrélation par groupe réduit encore la portée des estimations.

Temps CPU de prétraitement, inférence et classement, hors ouverture des JPEG, chargement du modèle et HTTP, deux threads intra-op. Médiane 44,11 ms et p95 au rang supérieur 60,55 ms sur dix mesures. Ce p95 est le maximum de ce petit échantillon.
