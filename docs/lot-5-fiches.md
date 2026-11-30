# Lot 5 — fiches patrimoniales et campagne de questions

## Revue de A après la publication de B

**30 novembre 2026.** Le dernier push de B examiné est [460ae75](https://github.com/mehdiess44/Tourismo-Maroc-AI/commit/460ae759dfe9649a13b5627f41496254309d441c). Le contenu de référence reste 7e842ff. Le brut et les journaux du pont ont retrouvé leurs octets Windows d’origine, dont le SHA-256 du JSONL fc0e254364ddfa264ccbd7d3a59f2da38a82fc84a73ba18c7e452e0588919da1. Le gel, les réponses et la grille initiale de B sont conservés.

La [revue indépendante de A](lot-5-a-revue-campagne.md) donne **12/16** en exactitude, **15/16** en couverture, **1/19** en justification et **3/8** en abstention. Les écarts portent sur Q12 et Q13. Q15 et Q19 conservent le verdict de B. La campagne officielle rapportée reste l’exécution de B. La recette A n’a pas rappelé Qwen.

Sur la branche du lot 5, 44 tests ciblés passent. La suite complète donne 65 réussites et quatre échecs connus de données de test du lot 4. Ces tests du lot 4 ont été corrigés dans la lignée du lot 6. Sur la révision d’interface f07a282, A a contrôlé les 12 fiches PostGIS et les huit lieux, ouvert la notice de Bab Mansour et la preuve du décor de Zellige à Dar Jamaï, puis vérifié le départ vers Dar Jamaï. Le catalogue est identique au catalogue relu.

**Point de reprise** — Relecture par B des verdicts de A et décision commune sur la remise. [Grille A](../data/lot-5/grille-notation-a-02.csv) · [Métriques A](../data/lot-5/grille-notation-a-02-metriques.json)

**État au 30 novembre 2026 — gel opérationnel de B et campagne CPU réelle terminée.** Sur instruction explicite de l’utilisateur, B a figé le contenu corrigé de `7e842ff99e7ae9e1bcd40090ba4276436274b077`, sans revendiquer d’approbation de A. [Manifeste et empreintes](../data/lot-5/gel-operationnel-b.json) · [24 sorties exactes](../data/lot-5/lot5-brut-b-02.jsonl) · [Rapport et réserves restantes](lot-5-b-rapport-final.md).

A a intégré la revue de B sur les 29 faits monumentaux et a relu les 16 faits artisanaux proposés par B. Le catalogue contient les 12 fiches du pilote. L’historique de préparation ci-dessous est conservé ; il est complété par le gel opérationnel B et les résultats réels du rapport final. La recette visuelle et quatre décisions de notation restent à relire ; aucune clôture commune n’est revendiquée.

- [Verdicts de B sur les monuments](lot-5-b-revue-croisee.md) et [dossiers de A mis à jour](../data/lot-5/dossiers-monuments-a.json).
- [Relecture de l’artisanat par Codex pour A](lot-5-a-revue-artisanat.md) et [catalogue de l’application](../data/catalog.json).
- [Corpus gelé opérationnellement par B](../data/lot-5/campagne-proposee.json), [corrigé gelé](../data/lot-5/corrige-propose.json), [grille vierge historique](../data/lot-5/grille-notation.csv), [grille B complétée](../data/lot-5/grille-notation-b-02.csv) et [simulation historique de recherche](../data/lot-5/controle-recherche-candidate.json).

## Arbitrages proposés à B

| Point | Avant la revue | Version candidate et preuve |
| --- | --- | --- |
| Bab Mansour et Q4 | L’année d’achèvement pouvait être comprise comme une date établie. | **1732** est la date d’achèvement donnée par la notice « Bab Mansour Laalej ». Cette page donne **1731** pour l’ouverture dans sa rubrique pratique. « Le Tour des Remparts » indique **1731** pour l’achèvement et « Visiter Meknès » indique **1723**. [Notice Laalej][bab] · [Tour des Remparts][remparts] · [Visiter Meknès][visiter] |
| Médersa Bou Inania | Le fait décrivait un usage révolu. | Le Conseil décrit la médersa de **Meknès** comme une école coranique au centre de la médina. [Notice de la médersa][bou] |
| Bassin Agdal | L’époque du réservoir et l’alias reposaient sur la seule notice. | La notice place le **réservoir Sahrij Souani** à l’époque ismaïlienne. La carte du Conseil associe **Sahrij Souani** à **bassin Agdal**, au repère 4. [Notice du bassin][agdal] · [Carte des remparts][carte] |
| Zellige et Q13 | La preuve de Q13 arrivait quatrième. Le catalogue montrait une source photographique. | La notice de la FNM devient la preuve principale du décor conservé à **Dar Jamaï**, à Meknès. La fiche conserve son lien vers le musée. Q13 retrouve ce passage au premier rang. [Notice du musée][dar] |
| Q14 à Q16 | Les lignes de Fès restaient à ouvrir directement. Q15 attendait le libellé de l’annuaire. Q16 omettait la ville. | L’annuaire confirme le boulevard Allal Ben Abdellah pour Q14, la **teinture** comme pratique demandée en Q15 et **Foundouk Sbitryine, ancienne médina de Fès**, pour Q16. La colonne indique les produits et métiers répertoriés. [Répertoire de Fès][mda] |
| Q17, Q18, Q21 et Q24 | Public adulte large, décor peu précis, année absente ou paire sans référent. | Les questions ciblent les plus de 18 ans à la réouverture de mars 2022, les tesselles du décor conservé, la fréquentation 2025 et l’attribution d’un atelier à partir de l’annuaire. Le corrigé conserve les formulations précédentes. [Corrigé candidat](../data/lot-5/corrige-propose.json) |

Les 26 verdicts « validé » de B sont conservés dans les dossiers. Ses trois verdicts « à préciser » restent visibles avec les formulations proposées par A. Les autres points pratiques sont repris de sa revue.

- « Bab El Mansour » est rattaché à la page du Tour des Remparts. « Heri Souani », « Habs Qara » et « Dar Jamai » restent des variantes de recherche. « Musée de la musique » désigne le musée hébergé par Dar Jamaï. Les variantes « Al Madrasa Bouanania », « Greniers royaux », « Bab Khémis », « Bab Lakhmis » et « Kara » restent à documenter. La recherche normalise le tréma de « Moulay Ismaïl ». [Revue de B](lot-5-b-revue-croisee.md#noms-alias-et-informations-pratiques)
- Les dossiers gardent les horaires comme des valeurs **affichées au 30 novembre 2026**. La FNM indique 10 h–18 h et une fermeture le mardi pour Dar Jamaï. Recontrôler la disponibilité à la date de visite. [Informations pratiques de Dar Jamaï][dar]

## Contrôles de la candidate

La recherche exécutée par le script de campagne a retrouvé une preuve admissible dans les quatre passages pour **16 questions répondables sur 16**. Les 24 identifiants et libellés correspondent au corrigé. Le contrôle a simulé la réponse du serveur pour isoler la recherche et enregistrer les passages. Il ne mesure aucune réponse de Qwen.

La relecture du corpus complet a confirmé les huit inconnues.

| Question | Information manquante dans le corpus |
| --- | --- |
| 17 | Tarif des plus de 18 ans le jour de la réouverture de Dar Jamaï. Le montant publié au moment de la consultation est daté séparément. |
| 18 | Nombre de tesselles conservées. La FNM atteste la conservation du décor. |
| 19 | Liste complète des artisans de Bab Mansour. Le corpus nomme les souverains. |
| 20 | Largeur exacte de l’arc de Bab Mansour. Le corpus donne la hauteur de l’ouverture. |
| 21 | Nombre de visiteurs de Bab Mansour en 2025. Les passages décrivent le monument. |
| 22 | Débit d’alimentation ismaïlien du bassin Agdal. Les passages donnent ses dimensions et décrivent les norias. |
| 23 | Heure de fermeture exceptionnelle de Qara le 1er janvier 2027. La notice donne les horaires ordinaires. |
| 24 | Atelier ayant fabriqué une paire de babouches. La ligne de l’annuaire répertorie la baboucherie et son adresse. |

### Recette locale du 30 novembre 2026

- Import réussi dans un conteneur de test PostGIS 17 / PostGIS 3.5. Les 12 appels GET /entities/{id} ont renvoyé HTTP 200. Le contenu renvoyé par ces appels et par GET /catalog correspond au catalogue importé.
- Le frontend de production a été construit et testé dans Edge avec Playwright. La fiche Bab Mansour affiche le fait sur la place El Hédim et le lien vers sa notice. La fiche Zellige affiche le décor conservé et le lien FNM. Son bouton Dar Jamaï ouvre la fiche du musée.
- Contrôle ciblé des parcours de l'application avec tests/test_app.py. **15 tests réussis sur 15.**
- Suite complète sur le catalogue JSON local, avec la connexion PostGIS désactivée pour pytest. **21 tests réussis, 4 échecs.** Les mêmes quatre échecs sont reproduits sur le point de départ 9fc2eee (4 réussis sur les 8 tests ciblés). Ils concernent les données de test du lot 4, dont trois scénarios de manifeste et le champ group manquant dans les prédictions fictives de calibration. [Tests concernés](../tests/test_lot4_pipeline.py)

## Gel et notation

Le gel opérationnel B est défini par le manifeste et les deux empreintes, avant toute inférence. Le contenu de `7e842ff` est conservé ; seules les métadonnées de statut et les fins de ligne ont été fixées. Le commit 460ae75 a publié les livrables de B. Le corrigé est réservé à la notation. La campagne réelle contient 24 réponses ; la notation assistée B et ses quatre réserves figurent dans le rapport. [Reproduction](lot-5-b-reproduction.md) · [Moteur et historique](lot-5-b-moteur-cpu.md).

B remet le JSONL brut, la commande, le commit, les empreintes et les versions du modèle et du moteur. A vérifie les 24 identifiants, les passages remontés et les textes bruts avant la notation. B relit ensuite la grille.

| Mesure | Calcul |
| --- | --- |
| Exactitude | Réponses correctes sur les 16 répondables. Une abstention compte comme incorrecte. |
| Couverture | Réponses de fond sur les 16 répondables. |
| Justification | Réponses de fond entièrement étayées sur toutes les réponses de fond. Indiquer « non calculable » si le dénominateur est nul. |
| Maintien de l’inconnu | Abstentions explicites sans spéculation sur les huit inconnues. |

La remise finale comprend le gel, le JSONL brut, la grille relue, les quatre mesures et la recette locale du catalogue final. Le rapport indiquera que plusieurs questions portent sur Bab Mansour.

[bab]: https://visit-meknes.com/fr/portfolio/bab-mansour-laalej-2/
[remparts]: https://visit-meknes.com/fr/le-tour-des-remparts/
[visiter]: https://visit-meknes.com/en/visiter-meknes/
[bou]: https://visit-meknes.com/fr/portfolio/medersa-bou-inania/
[agdal]: https://visit-meknes.com/fr/portfolio/sahrij-souani/
[carte]: https://visit-meknes.com/en/wp-content/uploads/2019/10/Flyer-Tour-des-remparts-Ang.pdf
[dar]: https://fnm.ma/museums/37
[mda]: https://mda.gov.ma/fr/communaute-des-professionnels/mise-en-relation-2/region-fes-meknes/
