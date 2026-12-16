# Livraison frontend · Meknès

Révision de départ et HEAD inchangé `950838c2e2462cf2200310de410a0443c5e12531`. Branche locale `feat/meknes-ui` créée dans Tourismo-Maroc-AI-PR9-B après vérification de la référence distante finalisation-locale-20261207. Le commit évoqué séparément, 928a0a9, était absent du clone après récupération des références. Aucun commit, push ou merge.

## Parcours livré

| Fichiers dans src | Responsabilité |
| --- | --- |
| main.tsx, ui.tsx, style.css | Navigation, focus, identité visuelle, photos créditées et cycle de vie des requêtes |
| Photo.tsx | Caméra sur action, aperçu, changement, décodage, limites, annulation, doute et reprise |
| Heritage.tsx | Recherche par nom ou alias, fiches, sources, liens documentés, nouvelle tentative |
| TripPlanner.tsx | Préférences, départ et arrivée, dates à Meknès, durées, lieux obligatoires et erreurs |
| Itinerary.tsx, MapView.tsx | Synthèse, étapes, réserves, sélection réciproque, redimensionnement et mode sans carte |
| api.ts, vite-env.d.ts | Contrat typé, requêtes centralisées, temporisation et déclarations Vite |
| main.test.tsx, test/fixtures/index.ts | Tests de composant et données simulées, hors production |

Les écrans restent dans une seule application React. Le retour dans la session conserve les choix et les fiches. La photo reste en mémoire et son URL est révoquée au remplacement ou au démontage. Un rechargement complet repart de l’accueil. Le formulaire utilise Africa/Casablanca à la soumission pour « Maintenant ». Le temps restant est la différence entre le budget en minutes et la durée renvoyée. Marche, visite et attente sont des sommes des étapes. La géométrie utilise latitude puis longitude. Leaflet interprète directement le GeoJSON de /map.

Le client de production appelle les routes relatives du service. Vite transmet les appels de développement à 127.0.0.1 sur le port 8000. La caméra nécessite un contexte sécurisé ou localhost. Les seules dépendances ajoutées, playwright-core et prettier, servent au développement.

## Reproduire les contrôles

Depuis la racine du clone sous PowerShell, exécuter les commandes suivantes.

```powershell
npm --prefix frontend ci
npm --prefix frontend test
npm --prefix frontend run build
```

Pour la recette intégrée, lancer le service **après** le build afin que FastAPI monte dist. Les commandes supposent l’environnement Python existant du pilote et Chrome installé.

```powershell
.venv/Scripts/python.exe -B -m uvicorn tourismo.api:app --host 127.0.0.1 --port 8317 --no-access-log
```

Dans un second terminal depuis la racine du clone, lancer la recette ci-dessous. BASE_URL permet de viser un autre serveur du pilote. Le script envoie la photo de démonstration et des demandes de calcul à ce serveur. Les assertions de la première partie concernent le catalogue de Meknès de la base validée.

```powershell
Set-Location frontend
node tests/browser.mjs
```

## Recette du 16 décembre 2026

- Installation propre réussie, 109 paquets installés. npm signale un avertissement sur les scripts d’installation d’esbuild. La compilation TypeScript et Vite réussit. Leaflet est chargé sur demande.
- 24 tests Vitest et React Testing Library réussis. Les scénarios de l’ancienne interface ont été adaptés au parcours photo en premier et à l’absence de confirmation de candidat. Les tests couvrent notamment les retours clavier, le focus, les réponses tardives, les refus, les champs facultatifs et deux budgets distincts.
- Chrome automatisé, 4 vues × 10 formats × 2 tailles de texte. Formats 320 × 568, 375 × 667, 390 × 844, 430 × 932, 768 × 1024, 844 × 390, 1024 × 768, 1280 × 720, 1440 × 900 et 1920 × 1080. Le script règle la police racine à 100 % puis 200 %. Il contrôle les débordements, les images, les principales cibles tactiles, les collisions de repères, les erreurs console, les titres et boutons de l’arbre d’accessibilité.
- Captures locales dans screenshots, dossier ignoré par Git. Douze JPEG associent photo, fiche, preferences et carte aux largeurs 390, 768 et 1440. Revue visuelle manuelle des trois formats d’accueil, de la fiche tablette, des préférences mobiles et des cartes mobile et PC. Le script vérifie les autres combinaisons automatiquement.
- [Système de design et contrastes](design-system.md) et [points d’intégration](backend-requests.md).

### Service réel

Les sept routes ont été exercées sur FastAPI local. /health indiquait un modèle configuré et un réseau disponible. Pour Bab Mansour, le modèle a renvoyé deux candidats. Le client a donc affiché le doute. Le visiteur a poursuivi par le catalogue, la fiche et les préférences. La boucle du 23 décembre 2026 à 10 h, rythme normal, histoire, budget de 2 h, a donné 119 min, cinq étapes retour compris, 49 min de marche et 70 min de visite. Heure de fin 11 h 59. Aucune distance reçue. Le fond de carte, le tracé, les avertissements et les sélections ont été vérifiés.

Des requêtes directes supplémentaires pour le thème architecture ont donné 35 min pour un budget de 1 h et 161 min pour 3 h. Le service a également renvoyé 404 pour une fiche absente, 422 pour des données illisibles, et 422 ou 413 selon la taille de l’envoi excessif.

### Simulations et limites

Le second parcours Chrome utilise une caméra virtuelle, une réponse unique interceptée et un fond GeoJSON vide. La fiche et le calcul restent réels. Les tests Vitest simulent notamment une fiche enrichie, les distances, les justifications, les erreurs métier, les pannes, les réponses tardives et le refus de permission. Aucune fixture n’est importée par le client livré.

Les mesures de fenêtre ne remplacent pas des essais physiques sur iOS et Android. Le lecteur d’écran vocal, le clavier virtuel, la rotation par capteur, les conditions extérieures, PostGIS, Docker et la recette avec cinq visiteurs restent à valider. La précision de la reconnaissance ne fait pas partie de cette recette frontend.

