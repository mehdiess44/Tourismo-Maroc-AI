# Meknès · Rapport photographique du 16 décembre 2026

**READY_FOR_PHASE_2_WITH_GAPS — 8/8 classes au seuil minimal.** La livraison à huit classes remplace le lot expérimental. Aucune évaluation du modèle n’a été effectuée.

## Bilan des lots

| Lieu | Photos retenues | Groupes disponibles | Entraînement | Validation | Test | Réserve | Expérimental |
|---|---:|---:|---:|---:|---:|---:|---:|
| Bab Mansour |43|32|18|6|6|13|0|
| Bou Inania |34|15|18|6|6|4|0|
| Moulay Ismaïl |35|19|18|6|6|5|0|
| Héri es-Souani |57|29|18|6|6|27|0|
| Dar Jamaï |26|6|10|11|5|0|0|
| Bab El Khemis |20|17|12|4|4|0|0|
| Bassin Agdal |36|18|18|6|6|6|0|
| Habs Qara |20|12|11|5|4|0|0|
| Hors catalogue |78|45|0|20|20|38|0|
| **Total** |**349**| |**123**|**70**|**63**|**93**|**0**|

Le lot strict compte 216 vues de huit sites et 40 témoins. Le minimum par site est de 20 images et six groupes, dont au moins deux groupes de test. La cible supérieure est de 30 images et dix groupes. Dar Jamaï reste fragile avec six groupes et une répartition déséquilibrée. Les groupes représentent des auteurs rapprochés par métadonnées. Une même personne peut utiliser plusieurs pseudonymes.

## Contrôles

Sur 507 fichiers examinés, 45 proviennent du lot historique et 462 sont nouveaux. La revue automatique a isolé 135 cas incertains et 20 répétitions. Le rapprochement historique a exclu une image supplémentaire. Les deux anciens témoins ont été écartés. Au total, 43 anciennes photos et 306 nouvelles sont livrées. Aucun fichier illisible. Aucun couple signalé par le contrôle de similarité du backend dans le lot strict.

Les groupes identifiés ne traversent pas les partitions strictes. Les groupes historiques sont exclus du nouveau test. Les candidats de réserve restent non affectés. Les planches de test ne doivent pas servir au choix des paramètres ou à une démonstration répétée. Pour la soutenance, utiliser des photos d’entraînement pour illustrer le catalogue.

## Habs Qara

Deux prises de vue de la place, présentes en quarantaine, ont été réexaminées en pleine résolution. Elles montrent sur la droite l’entrée de la prison, reconnaissable à son arc en brique, à la galerie ajourée et aux évents. La comparaison avec la vue de face de Charchay (commons-82675913) a permis d’isoler ce détail et d’écarter le pavillon voisin. Il s’agit d’une attribution visuelle automatique, sans confirmation humaine.

- Robert Prazeres, 2010, [original](https://commons.wikimedia.org/wiki/File:Qubba_khayyatin_IMG_1342.jpg), détail de 288 × 288 px en validation.
- Cool Chaine, 2020, [original](https://commons.wikimedia.org/wiki/File:Place_Habss_kara.jpg), détail de 512 × 512 px en entraînement.

Chaque original est compté une seule fois. Les deux adaptations restent sous [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Les cadrages sont reproductibles avec scripts/qara_entrance.py et les originaux. La première vue est de résolution limitée et la seconde est partiellement ombragée. Les 236 affectations initiales restent inchangées.

## Décision

Les huit classes permettent de commencer les expériences. Qara, Bab El Khemis et Dar Jamaï restent sous la cible de 30 images. Les quatre photos de test de Qara sont issues du lot expérimental déjà diffusé. Si elles ont servi à régler un modèle, renouveler le test avant toute conclusion statistique. Les données et résultats restent distincts du modèle de production.

Voir dataset-sources.md et dataset-reproduction.md dans l’archive d’audit.
