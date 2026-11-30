# Lot 5 — remise B à A et lacunes

## Relecture courte pour Mehdi (membre A)

1. **Premier échange :** ouvrir [la fiche zellige](lot-5-b-zellige.md), puis la [notice FNM Dar Jamaï](https://www.fnm.ma/museums/37). Vérifier que la notice établit la présence du zellige à **Meknès**, sans désigner son atelier de fabrication. Consigner la phrase de justification dans la revue.
2. Pour chaque ligne Z, P, T et B, ouvrir le passage identifié dans le [registre](lot-5-b-preuves.md), contrôler l'affirmation entière, le lieu et la ville. **Priorité aux trois repères de l'annuaire MDA**, dont l'ouverture directe a expiré lors de la préparation. Si la source n'étaye qu'une partie, préciser ou retirer le fait.
3. Inscrire pour **chaque fait** date de revue, décision (`validé`, `à préciser`, `retiré`) et motif. Les faits restent **en attente de relecture** jusque-là. Une correction de fond revient à A.
4. Après accord, intégrer seulement les faits validés au catalogue et aux passages applicatifs ; vérifier leurs liens dans l'interface avec B. Ne pas modifier les 24 questions pendant cette phase.

## Relevé des affirmations à confirmer

| Famille | Affirmation non publiée faute de preuve suffisante |
| --- | --- |
| Poterie | Atelier et provenance d'une pièce ; méthode de tournage/cuisson d'une pièce ; exposition actuelle de poterie à Dar Jamaï. |
| Tapis | Provenance et technique d'une pièce particulière ; exposition de tapis à Meknès. |
| Babouches | Matière et méthode d'une paire ; atelier d'origine ; vente/fabrication actuelle au Foundouk ; lieu de visite à Meknès. |
| Zellige | Atelier et date du décor de Dar Jamaï ; nombre de tesselles ; fabrication actuelle à l'Ensemble de Fès. |

## Synthèse de préparation

Le dépôt est sur `main`, synchronisé au commit `3c90839` de `origin/main` le 2026-11-30. Aucun élément du Lot 5 n'était publié sur cette branche au moment de la vérification. Quatre fichiers locaux non suivis du Lot 4 ont été conservés. Les douze identifiants du catalogue, les cinq passages et les 24 questions ont été examinés. Les quatre fiches ci-dessus sont des **propositions de revue** ; `data/catalog.json`, `data/history-evaluation.json`, les huit monuments, PostGIS et la configuration de production restent inchangés. Aucune extraction CPU, aucun commit et aucun push n'ont été faits.

Les faits déjà sourcés du catalogue sont repris sans réécriture dans celui-ci. Les nouveaux passages ont des identifiants de travail `B-*` et une date réelle de consultation. Ils ne sont pas encore des passages du corpus gelé. Les lignes d'annuaire MDA attestent un référencement et une adresse, mais leur intitulé ne suffit pas à distinguer exposition, vente et fabrication. Cette limite doit être levée par des notices complémentaires si l'application veut annoncer l'une de ces activités.
