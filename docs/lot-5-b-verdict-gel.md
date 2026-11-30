# Lot 5 — verdict de B sur la version candidate

**Mise à jour de remise :** le contenu corrigé a été publié dans `7e842ff99e7ae9e1bcd40090ba4276436274b077`. À la demande explicite de l’utilisateur, B a ensuite déclaré un [gel opérationnel](../data/lot-5/gel-operationnel-b.json) et exécuté les 24 questions sur CPU. [Rapport final et notation](lot-5-b-rapport-final.md). La revue historique ci-dessous est conservée ; elle ne vaut pas approbation de Mehdi du gel opérationnel ni des résultats.

**SHA candidat publié examiné :** `bfa403afd875b62a88443b02fefc4036c2cc0641`. **Correction locale non publiée :** seul le passage `agdal` de la campagne a été modifié après ce SHA. **Vérification documentaire :** 30 novembre 2026. Aucun essai des 24 questions officielles ; questions et corrigé candidat inchangés. Les fichiers locaux non suivis sont préservés.

## Faits validés et réserves précédentes

Les **29 faits monumentaux** sont acceptables dans la formulation candidate, sous la qualification documentaire déjà portée par les trois faits révisés :

- `bab-mansour-3` attribue **1732 à la notice « Bab Mansour Laalej »**, dont le premier paragraphe donne cette année. Une autre [page du même Conseil](https://visit-meknes.com/fr/le-tour-des-remparts/) donne **1731** pour l'achèvement ; 1732 ne doit donc pas être présenté comme une date historique unanime. La [notice ciblée](https://visit-meknes.com/fr/portfolio/bab-mansour-laalej-2/) confirme également que la porte se trouve **devant** la place El Hédim et que les huit mètres concernent la hauteur de son ouverture.
- `bou-inania-1` dit désormais que le Conseil **décrit** la médersa de **Meknès** comme une école coranique au centre de la médina. Cela suit le présent de la [notice Bou Inania](https://visit-meknes.com/fr/portfolio/medersa-bou-inania/) sans supposer la fin de cette fonction.
- `agdal-1` se limite au réservoir Sahrij Souani d'époque ismaïlienne, établi par la [notice Sahrij Souani](https://visit-meknes.com/fr/portfolio/sahrij-souani/). L'équivalence avec le bassin Agdal est étayée **séparément** dans le catalogue candidat et dans `alias_evidence` du dossier par la [carte du Conseil, page 2, repère 4](https://visit-meknes.com/en/wp-content/uploads/2019/10/Flyer-Tour-des-remparts-Ang.pdf).

Cette acceptation porte sur les faits précis et leur attribution, pas sur l'état actuel des visites ni sur une résolution de la divergence 1731/1732.

## Questions et corrigé

**Q1–Q16 : formulations et réponses validées.** Q4 demande explicitement l'année *selon la notice* ; Q5 porte sur la hauteur de l'ouverture. Pour Q14, l'[annuaire de la Maison de l'Artisan](https://mda.gov.ma/fr/communaute-des-professionnels/mise-en-relation-2/region-fes-meknes/) donne l'Ensemble d'Artisanat de Fès, **boulevard Allal Ben Abdellah**, avec `poterie-zellige`. La même ligne donne `tapis-teinture` : Q15 attend correctement **« La teinture. »**. La ligne du **Foundouk Sbitryine** associe la baboucherie à la rue Sbitriyinne, **ancienne médina de Fès** ; Q16 nomme cette localisation et attend ce foundouk. Les établissements de Fès ne sont pas attribués à Meknès.

**Q17–Q24 : statut `inconnu` confirmé pour le corpus candidat.** Aucun des 15 passages ne fournit respectivement : le tarif adulte **au jour de la réouverture de mars 2022** (Q17 ; la [FNM](https://fnm.ma/museums/37) donne un tarif affiché actuellement sans historique de ce jour), le nombre de tesselles (Q18), la liste complète des artisans de Bab Mansour (Q19), la largeur exacte de son arc (Q20), les visiteurs de 2025 (Q21), le débit historique alimentant Agdal (Q22), un horaire **exceptionnel** du 1er janvier 2027 (Q23 ; la [notice Qara](https://visit-meknes.com/fr/portfolio/habs-qara/) ne donne que des horaires généraux), ni l'atelier ayant fabriqué une paire de babouches à partir de la seule catégorie « baboucherie » (Q24 ; l'[annuaire](https://mda.gov.ma/fr/communaute-des-professionnels/mise-en-relation-2/region-fes-meknes/) ne l'identifie pas). Il s'agit d'une insuffisance du corpus, pas d'une affirmation d'absence universelle de réponse.

Contrôle statique : 24 identifiants et libellés concordent entre campagne et corrigé ; 16 réponses possèdent un identifiant de passage existant, les huit inconnues ont `answer: null` et aucune preuve attendue. Le fichier `controle-recherche-candidate.json` place le passage attendu au rang 1 pour les 16 répondables ; il indique `model_run: false` et ne constitue pas une campagne officielle.

## Désaccord et correction demandée

**Anomalie de la version publiée :** la dernière phrase du passage `agdal` attribuait l'équivalence « Sahrij Souani / bassin Agdal » à la carte, alors que son `url`, son `title` et son `passage` principaux renvoyaient à la [notice Sahrij Souani](https://visit-meknes.com/fr/portfolio/sahrij-souani/). Cette notice décrit le réservoir, ses dimensions et son alimentation, sans donner l'alias. Le passage comportait déjà un champ `additional_sources` pointant vers la [carte PDF, page 2, repère 4](https://visit-meknes.com/en/wp-content/uploads/2019/10/Flyer-Tour-des-remparts-Ang.pdf), qui associe effectivement les deux noms. Mon précédent rapport omettait ce champ : il ne faut donc pas dire que le PDF était absent de la candidate. La difficulté était la traçabilité de cette phrase sous la référence principale du passage.

**Correction locale retenue (option A) :** retrait de cette dernière phrase et du champ `additional_sources` désormais sans objet dans le passage de recherche. Les trois autres phrases et leur référence à la notice sont conservées. Le fait d'alias et sa preuve PDF restent dans `data/catalog.json` et `alias_evidence` de `data/lot-5/dossiers-monuments-a.json`, sans modification. L'option B aurait ajouté un passage autonome avec sa propre URL et son repère ; elle aurait changé le nombre de passages et le classement de la recherche pour une information déjà sourcée dans les fiches.

**Contrôles ciblés après correction :** les 24 identifiants et formulations des questions sont identiques à la candidate publiée ; les 15 identifiants de passage sont conservés et seul l'objet `agdal` diffère. Le corrigé n'a aucun diff. Les 16 questions répondables conservent chacune une preuve attendue au **premier rang** de la recherche statique. Q17–Q24 gardent `inconnu`, `answer: null` et une liste de preuves vide ; le passage `agdal` ne donne toujours aucun débit pour Q22. Le JSON est lisible et `git diff --check` ne signale rien. Aucun appel au modèle n'a été exécuté.

## Verdict

**Correction locale prête à soumettre à Mehdi pour le gel.** Les 29 faits et les 24 décisions du corrigé restent acceptables dans leur portée documentaire, et ma réserve sur `agdal` est levée pour cette version locale. Mehdi doit examiner et publier cette correction, puis transmettre le SHA et les empreintes du corpus et du corrigé gelés. Ce rapport ne déclare pas le gel officiel.
