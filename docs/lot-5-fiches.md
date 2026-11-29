# Lot 5 — Fiches patrimoniales et évaluation documentaire

Préparation de A, effectuée par Codex le 29 novembre 2026 sur la base du commit `3c90839`. La branche `lot-5` contient les propositions pour la revue croisée. B doit encore donner ses verdicts et remettre ses quatre dossiers artisanaux.

## Premier échange A/B

**Fait proposé par A** — La porte de Bab Mansour se trouve devant la place El Hédim. Passage `bab`, Conseil préfectoral du tourisme de Meknès, rubrique « Bab Mansour Laalej », premier paragraphe de la notice. B ouvre la page et résume en une phrase ce qu’elle permet d’affirmer. [Notice de Bab Mansour](https://visit-meknes.com/fr/portfolio/bab-mansour-laalej-2/)

**Preuve déjà repérée pour l’échange avec B** — La Fondation nationale des musées indique que la restauration a conservé le zellige de Dar Jamaï. La fiche de Robert Prazeres situe la photographie `Dar jamai DSCF5529.jpg` dans le musée à Meknès. Ces références étayent un décor visible sur place. La provenance de sa fabrication reste à documenter. B transmet sa proposition de fait et de preuve pour la revue de A. [À propos du musée, paragraphe sur la restauration](https://fnm.ma/museums/37) · [Photographie de Robert Prazeres](https://commons.wikimedia.org/wiki/File:Dar_jamai_DSCF5529.jpg)

## Dossiers et relecture

- [Dossiers des huit monuments](../data/lot-5/dossiers-monuments-a.json) — 29 faits proposés, repères, alias et lacunes. Chaque fiche, fait et proposition d’horaires attend un verdict de B. Les alias signalés sont à vérifier avant la publication.
- [Corpus et questions proposés](../data/lot-5/campagne-proposee.json) — 15 passages reformulés avec leur organisme, leur titre, leur URL, leur repère et leur date de consultation.
- [Corrigé proposé](../data/lot-5/corrige-propose.json) — 24 libellés de référence, réponses et passages admissibles. Les reformulations gardent l’ancien libellé et un motif.
- [Grille de notation prête à remplir](../data/lot-5/grille-notation.csv) — une ligne par question. Les cellules d’évaluation seront renseignées après réception du JSONL officiel.

**B** relit d’abord le fait Bab Mansour, puis les huit dossiers. Pour chaque élément, ouvrir le passage, identifier le relecteur et la date, et consigner `validé`, `à préciser` ou `retiré` avec un motif. Retourner chaque correction de fond à la personne qui relit. Transmettre à A les dossiers poterie, tapis, babouches et zellige avec source, lieu, ville et nature du lien.

**Codex pour A** relira les quatre dossiers reçus, contrôlera le lien Zellige → Dar Jamaï et reportera les faits validés dans le catalogue existant. Les mentions de Fès et de Meknès restent rattachées à leur ville. Les horaires proposent les valeurs affichées par les sources à la date de consultation.

## Corpus et corrigé à arbitrer avant le gel

- **Q1** précise la relation avec la place El Hédim. **Q5** garde son libellé, puisque le Conseil préfectoral précise que les huit mètres mesurent la hauteur de l’ouverture. **Q7 et Q8** pointent sur le passage consacré au décor et aux colonnes. [Notice de Bab Mansour](https://visit-meknes.com/fr/portfolio/bab-mansour-laalej-2/)
- **Q14** précise le boulevard Allal Ben Abdellah et vise la ligne « Ensemble d’Artisanat de Fès » du répertoire. Plusieurs établissements de Fès répertorient la poterie et le zellige. [Répertoire de la Maison de l’Artisan](https://mda.gov.ma/fr/communaute-des-professionnels/mise-en-relation-2/region-fes-meknes/)
- **Q17, Q22 et Q23** deviennent des questions sur le tarif adulte le jour de la réouverture de Dar Jamaï en mars 2022, le débit d’eau historique du bassin Agdal et une fermeture exceptionnelle de Qara à date fixe. Les nouveaux passages documentent un tarif publié, les dimensions du bassin et les horaires ordinaires. Le corrigé précise la preuve supplémentaire qui manque dans chaque cas. [Dar Jamaï](https://fnm.ma/museums/37) · [Bassin Agdal](https://visit-meknes.com/fr/portfolio/sahrij-souani/) · [Habs Qara](https://visit-meknes.com/fr/portfolio/habs-qara/)

Le jeu proposé conserve **16 répondables et 8 inconnues**. Les seize preuves attendues figurent parmi les quatre passages remontés par le moteur de recherche actuel. Après les retours de B, relire à nouveau les huit inconnues. Le commit de gel et les empreintes du corpus et du corrigé seront inscrits ensemble avant l’exécution officielle.

## Campagne, notation et remise

B peut préparer son moteur CPU et vérifier la connexion au serveur local. Après le gel, exécuter la campagne depuis la racine du dépôt avec un chemin de sortie neuf. Le port `8080` correspond à l’exemple du script. Adapter la valeur au serveur effectivement utilisé.

```powershell
.\.venv\Scripts\python.exe -m scripts.history data/history-evaluation.json data/lot-5/lot5-brut-01.jsonl --port 8080
```

B joint les 24 réponses exactes, la commande, le modèle, sa révision, sa quantification, le moteur, le port et les versions. Garder un éventuel essai partiel sous son nom d’origine. A vérifie les 24 identifiants et les passages remontés avant de noter. B contrôle la grille et les désaccords sont consignés.

| Mesure | Calcul |
|---|---|
| Exactitude | Réponses correctes sur les 16 répondables. |
| Couverture | Réponses de fond sur les 16 répondables, quelle que soit leur exactitude. |
| Justification | Réponses de fond entièrement étayées sur toutes les réponses de fond. Indiquer « non calculable » si le dénominateur est nul. |
| Maintien de l’inconnu | Abstentions explicites sans spéculation sur les huit inconnues. |

Après relecture, importer le catalogue dans PostGIS et vérifier les douze fiches dans l’API. Dans l’interface, ouvrir Bab Mansour et Zellige, suivre une preuve, ouvrir Dar Jamaï depuis Zellige et vérifier le traitement d’une inconnue. La pull request de remise réunira le catalogue relu, le gel, le JSONL brut, la grille, les quatre mesures, les limites et les deux validations. Plusieurs questions portent sur Bab Mansour. La synthèse signalera cette concentration.

**État actuel** — Dossiers et campagne proposés. Relecture croisée, gel, campagne officielle, notation et recette finale à réaliser au retour de B.
