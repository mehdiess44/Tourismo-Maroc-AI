# Tourismo-Maroc AI · Guide de conception

## Parcours

L’accueil ouvre sur Bab Mansour. Le bouton « Identifier un monument » conduit à la prise de vue, sans déclencher la caméra. La galerie propose trois exemples issus du catalogue courant. Son filtre s’applique aussi au catalogue ouvert par « Voir tout le catalogue ». La recherche accepte les noms et les alias, sans distinction de casse ou d’accent.

Une fiche lie les sources disponibles aux informations historiques. Un lien documentaire vers un métier n’atteste pas la présence d’un atelier. Seuls les monuments présents dans les lieux disponibles permettent de démarrer une promenade. Le sélecteur de départ de l’accueil suit la même règle.

## Identité

Le symbole reprend la porte de Bab Mansour et une étoile de zellige. Le dessin courant hérite de la couleur du texte. Le favicon utilise une variante sur fond vert. Le titre associe Manrope ExtraBold à DM Serif Display Italic. DM Sans sert au texte courant et aux interactions. Les trois polices sont livrées par Fontsource et hébergées par Vite.

| Variable | Valeur | Usage |
| --- | --- | --- |
| --green | #244D32 | Fond forêt, actions |
| --ink | #173B29 | Titres et texte |
| --sage | #E2ECCD | Promenade et sélection |
| --paper | #FAF7EA | Fond ivoire |
| --cream | #FFFDF5 | Surfaces et texte sur photographie |
| --bronze | #935328 | Focus et repères |

Les règles de base sont dans style.css, la marque et l’accueil dans design.css, les écrans métier et leurs variantes mobiles dans screens.css. Le catalogue passe à deux colonnes à 58 rem, puis une à 34 rem. À 46 rem et moins, les blocs éditoriaux s’empilent et la liste des étapes devient repliable. Le choix d’un marqueur la rouvre. Le tracé, les rues et les étapes proviennent de l’API du projet.

## Photographies

Le registre media.tsx associe chaque identifiant à sa légende, à son auteur et à sa page Wikimedia Commons. Le pied de page contient les liens vers les originaux et les licences. Les variantes WebP sont redimensionnées, recadrées et harmonisées. Le format court utilise le suffixe -small et une largeur de 560 px. Pour remplacer une image, mettre à jour les deux tailles, le registre et la largeur intrinsèque. Le panorama a une troisième variante verticale -mobile, préchargée par la page.

Les huit monuments et le zellige sont photographiés à Meknès. Les illustrations de tapis et de babouches proviennent respectivement d’Ouarzazate et de Marrakech. Pour la poterie, la source indique le Maroc. Les légendes distinguent ces exemples des lieux de visite. Les photos des visiteurs restent séparées des médias éditoriaux.

## Contrôles

Depuis frontend, exécuter `npm test` puis `npm run build`. Avec FastAPI démarré à la racine du dépôt par `.venv\Scripts\python.exe -m uvicorn tourismo.api:app --host 127.0.0.1 --port 8000`, lancer dans PowerShell depuis frontend.

```powershell
$env:BASE_URL = 'http://127.0.0.1:8000'
npm.cmd run test:browser
```

Le contrôle navigateur utilise Chrome et enregistre les captures dans screenshots. Le scénario initial utilise les données locales. La fin du scénario simule la caméra, un candidat unique et une indisponibilité de la carte. Les contrôles de format couvrent 320 à 1 920 px, avec texte à 100 et 200 %.

Au clavier, vérifier le focus du titre, le retour au menu avec Échap, l’état des filtres, les accordéons et la sélection des marqueurs. Sur appareil tactile, vérifier le défilement autour de la carte et le passage de la carte aux étapes. Le panorama peut être suspendu et le mode de réduction des animations du système est respecté.

