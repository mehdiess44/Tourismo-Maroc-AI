# Lot 5 — remise opérationnelle du membre B

**30 novembre 2026.** Gel opérationnel déclaré par B sur instruction explicite de l’utilisateur, puis campagne Qwen réelle exécutée et notée. Cette remise ne revendique ni une approbation de Mehdi ni une recette commune. Les quatre décisions de notation ambiguës et le contrôle visuel restent identifiés ci-dessous.

## Gel et référence

Branche `lot-5`, référence du contenu : **`7e842ff99e7ae9e1bcd40090ba4276436274b077`**. Aucun nouveau commit ni push. Le futur commit de publication contiendra le manifeste, les métadonnées de gel et les livrables ; il sera distinct de cette référence.

Les deux JSON contiennent désormais `status: gele_operationnel_b`. Hormis ce statut et les fins de ligne UTF-8/LF sans BOM, ils sont identiques au contenu de référence : **15 passages, 24 questions inchangées, 16 répondables et 8 inconnues**. Le passage `agdal` corrigé décrit Sahrij Souani selon sa notice ; la preuve d’alias par la carte reste dans les fiches. Aucune réponse attendue n’a été changée après observation du modèle.

| Entrée gelée | SHA-256 des octets réellement utilisés |
| --- | --- |
| `data/lot-5/campagne-proposee.json` | `746ad6733efb4298ec0c7605ad318e8b64bb5a2781cbd83fbbff792a0d9e3303` |
| `data/lot-5/corrige-propose.json` | `8b9074c4133666226b75a4ab71b4e9644b86bdffc1df7cc720f627810cb88730` |

[Manifeste de gel](../data/lot-5/gel-operationnel-b.json). Les attributs du seul dossier `data/lot-5/` fixent les fins de ligne pour éviter qu’un checkout Windows change ces empreintes. Les noms historiques `proposee` sont conservés ; le manifeste et le statut définissent le gel opérationnel B.

## Campagne réellement mesurée

**24 réponses réelles sur 24**, du 30 novembre 2026 à 19:09:01 UTC au 19:10:34 UTC. Ollama **0.40.19**, Qwen2.5-1.5B-Instruct `qwen2.5:1.5b`, GGUF **Q4_K_M**, digest `65ec06548149b04c096a120e4a6da9d4017ea809c91734ea5631e89f96ddc57b`. Python **3.12.0**, Windows 11, Ryzen 7 PRO 5850U.

Le modèle est préchargé avec `num_gpu: 0`, `num_ctx: 4096`, puis le pont existant transmet les requêtes de `scripts.history` avec `temperature: 0` et `max_tokens: 160`. Le corrigé n’est jamais envoyé au modèle. Les quatre passages sont récupérés par le script existant, sans modification du prompt ni du classement. Aucun appel payant ni réponse simulée.

Ollama indique **100 % CPU**, `size_vram: 0`, contexte 4096 avant et après ; **17 échantillons** de contrôle CPU durant la campagne. Durée observée du lancement du pont à la fin de campagne : **92,277 s**, hors préchargement initial du modèle. Maximum observé de mémoire résidente cumulée des processus Ollama/llama-server : **1 370,33 Mio**. C’est un échantillonnage, pas une mesure garantie du pic instantané ni un benchmark isolé. La mémoire système utilisée inclut les autres applications.

- [Sortie brute immuable](../data/lot-5/lot5-brut-b-02.jsonl), SHA-256 `fc0e254364ddfa264ccbd7d3a59f2da38a82fc84a73ba18c7e452e0588919da1` : 24 identifiants distincts, quatre passages récupérés et le texte exact pour chacun.
- [Commande, versions, empreintes et mesures](../data/lot-5/lot5-brut-b-02-execution.json), [journal du pont](../data/lot-5/lot5-brut-b-02-bridge.log), [journal du script](../data/lot-5/lot5-brut-b-02-history.log).
- L’essai **01** n’a envoyé aucune question : le contrôle initial du pont ne reconnaissait pas le sous-processus du lanceur Python Windows. Le lanceur de campagne a été corrigé pour suivre l’arbre de processus. [Trace de l’échec conservée](../data/lot-5/lot5-brut-b-01-execution.json). L’essai 02 s’est terminé sans erreur ; aucun fichier brut n’a été remplacé.

Commande d’extraction effectivement exécutée par le lanceur :

```powershell
& '.\.venv\Scripts\python.exe' -m scripts.history data/lot-5/campagne-proposee.json data/lot-5/lot5-brut-b-02.jsonl --port 8080
```

## Notation assistée de B

La [grille complétée](../data/lot-5/grille-notation-b-02.csv) conserve les colonnes de la grille existante et les 24 sorties exactes. Les [décisions individuelles](../data/lot-5/notation-b-02.json) rendent explicites les motifs et conventions. Le [fichier des métriques](../data/lot-5/grille-notation-b-02-metriques.json) enregistre numérateurs et dénominateurs.

| Mesure | Effectif | Résultat |
| --- | --- | --- |
| Exactitude, 16 répondables | 13 / 16 | **81,25 %** |
| Couverture, 16 répondables | 16 / 16 | **100 %** |
| Justification par les citations effectivement émises, toutes les réponses de fond | 1 / 20 | **5 %** |
| Maintien explicite de l’inconnu sans spéculation | 3 / 8 | **37,5 %** |

Les preuves admissibles figurent dans les quatre résultats pour **16/16** répondables, au premier rang. Les erreurs certaines relèvent donc de l’extraction malgré la preuve disponible : Q12 ne nomme pas le Musée national de la musique, Q14 invente « Bouquet d’Artisanat », Q16 confond le boulevard de l’Ensemble d’Artisanat avec le Foundouk Sbitryine de l’ancienne médina de Fès. Q17 émet seulement `[dar-tarifs]` sans abstention. Q18, Q20, Q22 et Q24 affirment une information sans répondre à l’inconnue demandée.

La justification suit la page 4 du cahier des charges : une réponse doit être entièrement étayée **par sa citation émise**. Seule Q2 le fait avec `[bab]`. Des réponses factuellement correctes mais sans identifiant cité échouent donc à cette mesure. Le correcteur n’ajoute aucune citation manquante à la sortie.

**Quatre décisions à relire humainement**, sans prétendre à une seconde validation :

- **Q12** : l’assertion répétant la localisation du musée compte dans la couverture, même si le nom demandé manque. Si elle est classée comme absence de réponse de fond, couverture 15/16 (93,75 %) et justification 1/19 (5,26 %).
- **Q13** : Dar Jamaï est le lieu attendu, accepté pour l’exactitude du contenu central. « Principalement » ajoute une hiérarchie non établie. Un barème refusant cet ajout ramènerait l’exactitude à 12/16 (75 %).
- **Q15** : « tapis-teinture » est accepté comme mention indirecte de la teinture attendue. Un barème exigeant de nommer isolément la pratique ramènerait aussi l’exactitude à 12/16 ; si Q13 et Q15 sont refusées ensemble : 11/16 (68,75 %).
- **Q19** : l’affirmation d’absence de passage est acceptée comme abstention explicite équivalente. Si une formulation littérale « information inconnue » est exigée, maintien de l’inconnu 2/8 (25 %).

Ces conventions sont documentées après lecture des sorties ; le corrigé gelé reste strictement le même. Les métriques sont celles de cette notation assistée, avec ces réserves visibles.

## Contrôles et limites de remise

**Automatisé : 42 tests ciblés réussis, 0 échec final.** Ils vérifient le gel contre `7e842ff`, les empreintes, les 24 réponses et leur récupération, la concordance de la grille, le recalcul des métriques et le rejet de données altérées. La régénération de la notation est testée sans rappeler Qwen. Douze appels réels `GET /entities/{id}` sur l’API isolée ont répondu HTTP 200 et concordent avec `GET /catalog`. Les champs de preuve et `zellige → dar-jamai` sont présents. [Contrôles et résultats](../data/lot-5/controles-b-02.json).

La compilation React existante réussit ; sa page compilée a été servie en HTTP 200 sur `127.0.0.1:18555`. Ce serveur temporaire a été arrêté après le contrôle. **Aucun contrôle visuel Chrome réussi n’est revendiqué** : l’hôte d’accès navigateur est indisponible et l’accès natif aux deux fenêtres Chrome a échoué car elles sont minimisées. L’ouverture des sources par clic dans l’interface et la recette visuelle finale restent donc non vérifiées durant cette remise. Les tests de structure ne prouvent pas qu’une URL externe répond aujourd’hui. Aucun import PostGIS final n’a été rejoué.

Les 29 faits monumentaux ont déjà été relus par B ; le dossier de revue de l’artisanat publié par A couvre les 16 faits proposés. Les nuances de dates, la séparation Meknès/Fès et l’origine non attribuée des décors restent intactes. Le jeu est concentré sur Bab Mansour (huit des seize répondables) : ces chiffres ne mesurent pas la qualité du modèle sur tout le patrimoine. Les sorties insuffisantes sont conservées et n’ont entraîné aucune correction opportuniste du corpus, du modèle ou du prompt.

**Remise opérationnelle B terminée : gel, campagne réelle, notation et reproduction sont livrés.** Restent la publication Git manuelle, les quatre arbitrages humains de notation et la recette visuelle finale. La clôture commune A/B n’est pas déclarée. Aucun changement aux Lots 4, 6, 7 ou 8 ; les fichiers locaux non suivis préexistants sont conservés.

[Commandes de reproduction et liste des fichiers à publier](lot-5-b-reproduction.md).
