# Lot 5 — Revue indépendante de A

**État au 30 novembre 2026 — notation de A prête à relire par B.** La recette commune et la décision de clôture restent ouvertes.

## Révision vérifiée

Le push de B publié à [460ae75](https://github.com/mehdiess44/Tourismo-Maroc-AI/commit/460ae759dfe9649a13b5627f41496254309d441c) remet le gel opérationnel et la campagne réelle exécutée sur son PC. La révision de contenu est [7e842ff](https://github.com/mehdiess44/Tourismo-Maroc-AI/commit/7e842ff99e7ae9e1bcd40090ba4276436274b077). Depuis la candidate bfa403a, le seul changement de contenu est le retrait dans le passage agdal de la phrase d’alias dont la preuve reste dans la fiche. Entre la révision de contenu et le gel, seuls le statut et la représentation des fins de ligne changent.

Le corpus et le corrigé correspondent aux empreintes du [manifeste B](../data/lot-5/gel-operationnel-b.json). Les **15 passages, 24 identifiants et libellés, 16 répondables et 8 inconnues** concordent. Les quatre passages retrouvés sont reproduits pour les 24 questions. Pour les seize répondables, une preuve admissible arrive au premier rang. Le [journal d’exécution de B](../data/lot-5/lot5-brut-b-02-execution.json) indique Qwen2.5 1.5B Q4_K_M, Ollama 0.40.19, un contexte de 4096, zéro octet VRAM et 17 échantillons CPU. La commande d’inférence cible le corpus gelé. A a contrôlé la campagne et noté les réponses brutes à partir de ces preuves.

## Rétablissement des octets attestés

Le JSONL Git à 460ae75 contient 4 059 octets LF. Les fins de ligne CRLF représentent les seuls octets manquants. J’ai vérifié que leur rétablissement reproduit exactement le SHA-256 de l’exécution et du manifeste de remise de B. Le texte et l’ordre des 24 réponses sont identiques. La version Git initiale reste accessible à 460ae75. Les deux journaux du pont suivent le même contrôle. Les attributs Git conservent désormais leurs octets.

| Preuve rétablie | Octets | SHA-256 attesté et vérifié |
| --- | ---: | --- |
| [Réponses B 02](../data/lot-5/lot5-brut-b-02.jsonl) | 4 083 | fc0e254364ddfa264ccbd7d3a59f2da38a82fc84a73ba18c7e452e0588919da1 |
| [Pont B 01](../data/lot-5/lot5-brut-b-01-bridge.log) | 120 | dac0b8e81ce972cd528cfb26af5ccd42e8e32f93a966ceb38eee2226d63bddc4 |
| [Pont B 02](../data/lot-5/lot5-brut-b-02-bridge.log) | 2 064 | 572be73c853a46e75f532d17b46780acbb1b70a7725682608c9d92231f6129e0 |

Les empreintes de history.py, lot5_ollama_bridge.py et store.py enregistrées par B portent sur son checkout Windows en CRLF. Pour chacune, convertir le blob Git LF en CRLF restitue exactement l’empreinte enregistrée. Les empreintes des deux entrées gelées et du JSONL sont contrôlées sur leurs octets, tels qu’ils sont publiés.

## Notation de A

A a relu les 24 réponses à partir du texte brut, des passages récupérés et du corrigé gelé. Le [fichier des décisions de A](../data/lot-5/notation-a-02.json) contient un motif par question. La grille de A et ses métriques sont séparées de la notation de B.

| Mesure | Revue A | Notation B |
| --- | ---: | ---: |
| Exactitude sur les répondables | **12/16 (75 %)** | 13/16 (81,25 %) |
| Couverture des répondables | **15/16 (93,75 %)** | 16/16 (100 %) |
| Justification par les identifiants cités, parmi les réponses de fond | **1/19 (5,26 %)** | 1/20 (5 %) |
| Maintien de l’inconnu | **3/8 (37,5 %)** | 3/8 (37,5 %) |

- **Q12.** La réponse reprend le lieu déjà donné dans la question et ne fournit aucune information sur le nom du musée. A l’exclut de la couverture et du dénominateur de justification.
- **Q13.** Dar Jamaï est le lieu attendu. Le mot « principalement » introduit une hiérarchie entre lieux qui n’est pas étayée. A compte la réponse complète comme inexacte.
- **Q15.** La catégorie « tapis-teinture » indique la pratique attendue. A retient la réponse comme exacte et relève l’absence d’identifiant cité.
- **Q19.** La réponse dit explicitement que les passages ne donnent pas le nom des artisans. A accepte cette abstention et relève qu’elle ne propose aucun nom.
- **Q2** est la seule réponse de fond dont l’identifiant cité étaye toute la réponse. Le modèle avait une preuve admissible pour chaque répondable. Les limites observées concernent donc surtout l’exploitation et la citation des preuves, ainsi que la formulation de l’abstention.

[Grille de A](../data/lot-5/grille-notation-a-02.csv) · [Métriques de A](../data/lot-5/grille-notation-a-02-metriques.json) · [Grille de B](../data/lot-5/grille-notation-b-02.csv)

## Rejouer les contrôles hors inférence

```powershell
python -m pytest -q tests/test_lot5_b_delivery.py tests/test_lot5_a_review.py
New-Item -ItemType Directory -Force output/lot-5 | Out-Null
python -m scripts.lot5_b_score --decisions data/lot-5/notation-a-02.json --output-prefix output/lot-5/grille-notation-a-02-rejeu
```

Utiliser un nouveau préfixe à chaque rejeu. Le correcteur applique des verdicts déjà rédigés et vérifie l’empreinte du JSONL. Le catalogue reste celui de la candidate déjà relue. Les vérifications de l’interface intégrée et la preuve de la recette commune seront rattachées à la révision qui contient les deux clients. B doit relire les arbitrages de A et consigner son retour.

**Résultat sur A.** Les 44 contrôles ciblés passent, avec le catalogue local et sans appel Qwen. La suite complète donne 65 réussites et quatre échecs hérités des anciennes données de test de tests/test_lot4_pipeline.py. Après récupération du véritable ONNX depuis le cache Git LFS, le test de téléversement de photo passe également.
