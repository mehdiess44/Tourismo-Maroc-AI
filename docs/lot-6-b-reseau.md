# Lot 6 — Revue indépendante B du réseau piéton pilote

**Date du contrôle :** 30 novembre 2026. **Branche :** `lot-6`, révision examinée `653e489a49956044cae2430b2f395676c5ce335e` ; les données de réseau sont identiques à la révision de référence `7a310235579797eecffcb0a2bdd44948b391133f`. **Portée :** contrôle documentaire, géométrique et comparaison cartographique indicative ; aucune visite sur le terrain. Aucun parcours n'est déclaré accessible sur la seule foi d'un nœud OSM.

## Sources et méthode

- Cahier des charges `C:\Users\hp\Downloads\Tourismo_AI_Lot_6_Promenades.pdf`, p. 1–4, et [guide commun](lot-6-promenades.md).
- [Catalogue](../data/catalog.json), [points pilotes](../data/poi.json), [réseau et chemins](../data/network.json), [rues GeoJSON](../data/streets.geojson), [registre des lieux](../data/lot-6/lieux.json), [préparation du réseau](../scripts/prepare_network.py), [moteur de planification](../tourismo/planning.py) et [interface Leaflet](../frontend/src/main.tsx). Fichiers lus localement le 30 novembre 2026.
- Nœuds OSM actuels interrogés le 30 novembre 2026 par l'[API OSM, lecture groupée des huit nœuds](https://api.openstreetmap.org/api/0.6/nodes.json?nodes=1544541381,622292210,622292186,6312779485,622292198,4841630278,6376600300,3339448849). Les voies et murs actuels des tracés ciblés ont été consultés par l'[API OSM, extrait cartographique](https://api.openstreetmap.org/api/0.6/map?bbox=-5.569,33.879,-5.554,33.897), le même jour. Cette réponse actuelle ne constitue pas l'extrait historique ayant produit le réseau pilote.
- [Attribution et licence OpenStreetMap](https://www.openstreetmap.org/copyright), consultées le 30 novembre 2026 : **© OpenStreetMap contributors**, ODbL 1.0. La mention est présente dans l'interface et doit accompagner tout rendu cartographique dérivé.
- Calcul indépendant en lecture seule : `python -m scripts.lot6_b_audit_network`. La [superposition indicative](lot-6-b-reseau-overlay.png) juxtapose les trois tracés pilotes, les voies et les murs OSM actuels ; elle ne prouve aucun droit de passage. La date `2026-11-21T18:44:27Z` inscrite dans `network.json` est celle du **dernier élément** de l'extrait, pas une version complète ou une date de visite des entrées. L'extrait OSM XML d'origine et sa méthode d'acquisition ne figurent pas dans le dépôt.

## Huit entrées

Les huit identifiants coïncident exactement entre le catalogue des monuments, `poi.json` et `network.json`. Les coordonnées de **réseau** ci-dessous sont des nœuds de voie utilisés par le calcul, pas des entrées attestées. Les coordonnées **OSM actuel** proviennent des huit nœuds interrogés à la date du contrôle. L'écart est le `snap_meters` enregistré par le réseau pilote ; le programme projette le point sur le nœud de voie le plus proche à 120 m au plus et ne compte pas le raccordement dans la distance du parcours. Les huit horaires de la campagne restent `unknown` dans le registre.

| Lieu / identifiant | Nœud OSM | Point réseau (lat., lon.) | Nœud OSM actuel (lat., lon.) | Écart pilote | Constat d'accès |
|---|---:|---|---|---:|---|
| Bab Mansour `bab-mansour` | 1544541381 | 33.8928645, -5.5646070 | 33.8925842, -5.5646391 | 31 m | Porte cartographiée ; côté accessible et raccordement du point à la voie à contrôler. |
| Médersa Bou Inania `bou-inania` | 622292210 | 33.8950318, -5.5653307 | 33.8951536, -5.5652704 | 15 m | Nœud `tourism=museum` ; entrée et ouverture à confirmer. |
| Mausolée Moulay Ismaïl `moulay-ismail` | 622292186 | 33.8911710, -5.5628790 | 33.8910585, -5.5627076 | 20 m | Nœud `tourism=museum` ; entrée et ouverture à confirmer. |
| Héri es-Souani `heri-es-souani` | 6312779485 | 33.8807973, -5.5572796 | 33.8807597, -5.5573327 | 6 m | Nœud `historic=monument` ; accès au site et point d'entrée à confirmer. |
| Dar Jamaï `dar-jamai` | 622292198 | 33.8936211, -5.5666012 | 33.8936583, -5.5665757 | 5 m | Nœud `tourism=museum` ; entrée et ouverture à confirmer. |
| Bassin Agdal `agdal` | 4841630278 | 33.8817728, -5.5593170 | 33.8816454, -5.5601835 | **81 m** | Nœud `natural=water`, `water=reservoir` : il désigne le bassin et **ne documente aucune entrée** ; rive et accès piéton à identifier. |
| Prison Qara `qara` | 6376600300 | 33.8910170, -5.5654262 | 33.8908922, -5.5650002 | **42 m** | Nœud `historic=monument` ; côté de rue, entrée et accès à confirmer. |
| Bab El Khemis `bab-el-khemis` | 3339448849 | 33.8912766, -5.5723665 | 33.8912211, -5.5723941 | 7 m | Porte cartographiée ; côté et passage effectif à confirmer. |

**Méthode et décision communes aux huit lignes :** concordance automatique des identifiants et des positions, comparaison des tags et coordonnées de l'API OSM au 30 novembre 2026, lecture du registre local ; **accès réel non vérifié**. Aucun de ces huit nœuds n'a de tag `entrance`, `access` ou `foot` établissant l'accès public. Les valeurs de `snap_meters` sont celles du pilote et ne remplacent pas un relevé de terrain. Les fiches du registre distinguent l'observation extérieure et la visite intérieure ; elles ne localisent pas une entrée praticable.

## Segments orientés, distances et géométries

L'audit indépendant relit les fichiers, recalcule chaque longueur à partir des points de la polyligne par la formule de Haversine, contrôle les extrémités, et vérifie que chaque segment figure dans la couche GeoJSON. Il trouve **8 lieux, 64 chemins orientés dont 56 entre lieux distincts**, 9 427 segments de rues GeoJSON, **aucun segment de parcours absent**, aucune erreur de point initial/final et un écart maximal de **0,0048 m** avec les mètres arrondis enregistrés. Chaque chemin inverse possède la même distance et la géométrie inversée. Cette cohérence interne ne certifie ni la continuité physique, ni l'autorisation de marcher sur toutes les voies, ni la direction réglementaire des voies : les objets GeoJSON du pilote ne gardent ni ID de voie OSM, ni tags d'accès/barrière, ni sens piéton.

Matrice des distances **en mètres**, ligne = départ et colonne = arrivée. Elle couvre les 56 chemins dirigés ; les zéros sont les huit chemins de soi à soi.

| Départ ↓ / arrivée → | BM | BI | MI | HE | DJ | AG | PQ | BK |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **BM** | 0 | 321,25 | 415,51 | 2 130,84 | **374,78** | 1 854,85 | 326,59 | 889,72 |
| **BI** | 321,25 | 0 | 636,34 | **2 351,66** | 242,37 | 2 075,67 | 647,85 | 904,46 |
| **MI** | 415,51 | 636,34 | 0 | 1 916,23 | 770,74 | 1 640,25 | 742,10 | 1 298,28 |
| **HE** | 2 130,84 | **2 351,66** | 1 916,23 | 0 | 2 314,82 | **275,99** | 1 993,71 | 2 147,25 |
| **DJ** | **374,78** | 242,37 | 770,74 | 2 314,82 | 0 | 2 116,24 | 447,56 | 777,06 |
| **AG** | 1 854,85 | 2 075,67 | 1 640,25 | **275,99** | 2 116,24 | 0 | 1 795,13 | 1 948,67 |
| **PQ** | 326,59 | 647,85 | 742,10 | 1 993,71 | 447,56 | 1 795,13 | 0 | 826,94 |
| **BK** | 889,72 | 904,46 | 1 298,28 | 2 147,25 | 777,06 | 1 948,67 | 826,94 | 0 |

BM = Bab Mansour ; BI = Bou Inania ; MI = Moulay Ismaïl ; HE = Héri es-Souani ; DJ = Dar Jamaï ; AG = Agdal ; PQ = Prison Qara ; BK = Bab El Khemis. Les distances sont celles **du réseau pilote**, contrôlées mathématiquement ; elles omettent les raccordements des huit points OSM aux voies. Tous les parcours étant symétriques dans cette extraction, leur orientation de géométrie est cohérente, mais l'autorisation des deux sens doit encore être établie par la donnée de voie ou sur place.

Le contrôle ponctuel contre les **voies OSM actuelles** retrouve exactement les arêtes des trois tracés ciblés : BM→DJ **27/27** (5 segments `secondary`, 8 `footway`, 2 `steps`, 9 `residential`, 3 `pedestrian`), HE→AG **5/5** (`footway`), HE→BI **85/85** (6 `footway`, 61 `residential`, 2 `secondary`, 16 `pedestrian`). Aucun de ces segments appariés ne porte, dans la réponse OSM actuelle, les tags `access`/`foot` valant `private`, `no` ou `customers`. **Absence de restriction cartographiée ne vaut pas confirmation d'accès public.** La comparaison est limitée à ces trois itinéraires ; elle ne remplace pas l'analyse des 56 parcours ni un constat sur place.

Les coordonnées de `streets.geojson` suivent GeoJSON **[longitude, latitude]** ; celles de `network.json` et des réponses de planification suivent **[latitude, longitude]** et sont transmises dans cet ordre à `L.polyline` de Leaflet. Les bornes numériques et les 64 géométries ont été vérifiées. L'interface porte la mention **© OpenStreetMap contributors**.

## Points à corriger ou à confirmer avec A

1. **Priorité haute — Agdal :** le nœud OSM vise l'eau ; le point de départ/arrivée du calcul est déplacé de 81 m. Identifier une rive accessible, un point d'entrée public documenté et un raccordement praticable. Recontrôler tous les parcours vers/depuis AG, notamment HE↔AG à 275,99 m. Le plan seul ne démontre pas qu'on peut entrer dans le périmètre ou longer le bassin.
2. **Priorité haute — Héri es-Souani :** l'écart de 6 m est faible mais le nœud est un repère de monument, pas une entrée attestée. Vérifier portails, horaires, murs et parcours menant au site. Le trajet HE→BI traverse plusieurs quartiers sur 2 351,66 m ; l'[overlay](lot-6-b-reseau-overlay.png) montre des voies proches de murs cartographiés. Vérifier physiquement les passages et leur côté, puis les segments adjacents ; aucune traversée de mur illégale n'est affirmée ici.
3. **Bab Mansour → Dar Jamaï :** les 27 segments correspondent aux voies OSM actuelles, dont deux segments `steps` et cinq `secondary`. Vérifier la sortie de Bab Mansour, l'entrée de Dar Jamaï et les conditions réelles de marche. Le raccordement de Bab Mansour (31 m) est absent de la distance affichée. Le tracé est donc un candidat cartographique, pas un itinéraire d'accès confirmé.
4. **Prison Qara et autres entrées :** le raccordement de Qara est de 42 m, celui de Moulay Ismaïl de 20 m et celui de Bou Inania de 15 m. Vérifier le bon côté de la rue, les portails et les accès avant d'utiliser ces points comme origine/destination. Le plus fort détour géométrique du réseau est Qara↔Moulay Ismaïl : 742,10 m de réseau pour environ 235,74 m à vol d'oiseau (rapport 3,15). Examiner s'il reflète des murs/accès réels ou un passage manquant.
5. **Traçabilité des segments :** conserver dans une prochaine extraction l'ID de voie OSM, les tags `highway`, `foot`, `access`, `oneway:foot`, `barrier` et la provenance de la décision d'orientation ; produire une liste explicite des liaisons exclues ou incertaines. L'extrait XML d'origine, sa boîte et son horodatage global restent à fournir. La date du dernier élément ne permet pas de reconstruire à elle seule la même extraction.
6. **Accès privé / passages manquants :** aucun accès privé n'a été démontré sur les trois tracés appariés, mais les tags OSM et le calcul ne prouvent pas la praticabilité. Les éventuels murs continus, accès réservés ou coupures de quartier exigent l'inspection des lieux ou une source municipale. Toute modification de géométrie ou de distance doit attendre cette preuve et un nouveau contrôle partagé.

## Recalcul manuel du trajet témoin direct

Demande du cahier des charges : Bab Mansour → Dar Jamaï, départ **10 h 00**, budget **3 h** (fin limite **13 h 00**), vitesse **4 km/h**. Le chemin direct du pilote contient **374,78 m** : `374,78 × 60 / 4 000 = 5,6217 min`, arrondi par la règle du solveur à **6 min**. Une arrivée simple se ferait à **10 h 06**, soit 2 h 54 de marge. Si la visite de Dar Jamaï est obligatoire et dure 40 min, la fin du **trajet direct** serait à **10 h 46**, soit 2 h 14 de marge, **sous réserve d'une ouverture et d'un accès effectifs**. Ce calcul ne couvre pas une promenade optimisée ajoutant des visites intermédiaires ; il ne comprend pas les raccordements entre nœuds OSM et réseau. Les horaires d'ouverture du 22 novembre 2026 n'étant pas établis, aucune ouverture n'est certifiée.

## Suite pour le validateur indépendant

Créer ensuite un validateur distinct de `tourismo/planning.py` qui relise la demande, la réponse et le réseau figé ; recalcule les minutes de chaque tronçon à partir des mètres et de la vitesse ; contrôle la chronologie, les visites et attentes, les étapes obligatoires, les ouvertures connues ou inconnues, le budget, la géométrie et les avertissements. Le démontrer sur une réponse à durée minorée et une visite obligatoire manquante. **Ne pas lancer les 48 essais comparatifs avant correction et gel commun du réseau.**
