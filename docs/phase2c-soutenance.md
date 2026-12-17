# Tourismo-Maroc AI · Démonstration de Meknès

Le visiteur photographie un monument. CLIP extrait les caractéristiques de l’image. Un classificateur Ridge, entraîné sur les monuments de Meknès, combine ses scores avec ceux de CLIP. L’application propose une seule fiche quand les critères d’acceptation sont satisfaits. En cas de doute, elle propose de reprendre la photo.

## Démonstration en cinq minutes

1. Présenter les huit monuments couverts et expliquer le rôle de CLIP et de Ridge.
2. Importer une vue de Bab Mansour depuis le dossier de démonstration. Confirmer le résultat et ouvrir sa fiche.
3. Montrer les informations historiques, leurs sources et les métiers d’art liés. Ouvrir un second monument, par exemple Bou Inania.
4. Importer un JPEG du dossier `hors-catalogue`. Montrer la demande de nouvelle photo.
5. Revenir à Bab Mansour, choisir « Partir de ce lieu », sélectionner une promenade de deux heures et un centre d’intérêt. Montrer les visites et la carte.

## Résultats à annoncer

| Mesure sur validation | V2 | V3 |
|---|---:|---:|
| Monuments connus correctement reconnus | 31/50 | 35/50 |
| Mauvaises réponses acceptées | 0 | 0 |
| Images hors catalogue rejetées | 20/20 | 20/20 |
| Monuments reconnus au moins une fois | 8/8 | 8/8 |

Le seuil de 70 % par monument reste à atteindre pour cinq des huit classes. Héri es-Souani est à 50 %. Les exemples montrés sont des photos de validation déjà utilisées pendant la campagne. Un nouveau test indépendant est nécessaire pour estimer les performances sur les photos de touristes.

Les crédits des images sont dans `credits.csv`. Le guide technique explique la procédure de lancement et de retour à V2.
