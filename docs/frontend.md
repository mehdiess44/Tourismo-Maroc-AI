# Frontend React et parcours utilisateur

## Organisation et navigation

[`frontend/src/main.tsx`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/frontend/src/main.tsx) monte `App` et conserve une pile de vues (`home`, `photo`, `catalog`, `detail`, `trip`, `route`) synchronisée avec l'historique du navigateur. Cette pile permet le retour à la fiche ou au parcours sans perdre immédiatement le formulaire. [`Home.tsx`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/frontend/src/Home.tsx) affiche l'entrée et les cartes ; [`Heritage.tsx`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/frontend/src/Heritage.tsx) gère catalogue et fiches ; [`TripPlanner.tsx`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/frontend/src/TripPlanner.tsx) gère les préférences et la réponse ; [`Itinerary.tsx`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/frontend/src/Itinerary.tsx) affiche les étapes ; [`MapView.tsx`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/frontend/src/MapView.tsx) dessine le tracé avec Leaflet.

```mermaid
flowchart LR
  A[Accueil] --> B[Photo]
  A --> C[Catalogue]
  B -- candidat unique --> D[Fiche]
  B -- abstention --> B
  B -- accès manuel --> C
  C --> D
  D --> E[Préférences]
  E -- POST /itineraries --> F[Promenade et carte]
  F -- modifier --> E
  F --> D
```

## De l'image à la fiche

[`Photo.tsx`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/frontend/src/Photo.tsx) accepte un fichier JPEG, PNG ou WebP ; un type MIME vide est accepté si l'extension est reconnue et si le décodage réussit. Le composant refuse les fichiers vides, ceux de plus de 5 Mio et les images dépassant 16 millions de pixels. Il crée une URL objet pour l'aperçu et la révoque lors du remplacement. La caméra utilise `getUserMedia`, demande de préférence la caméra arrière, capture une image sur un canvas puis l'encode en JPEG. Les pistes vidéo sont arrêtées à l'annulation ou au démontage du composant. La caméra sur smartphone réel via HTTPS reste à tester.

L'utilisateur déclenche lui-même l'analyse. Le client envoie `FormData(kind=monument, photo=fichier)` ; [`recognizedId()`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/frontend/src/api.ts) n'ouvre la fiche que si `status=candidate` et si la réponse contient un seul candidat de rang 1. `uncertain` invite à reprendre une photo ; `unavailable` affiche une erreur et maintient l'accès manuel au catalogue. La fiche charge son document par `GET /entities/{id}` ; les liens vers les faits et les sources sont présentés dans un volet dédié.

## Préférences, carte et erreurs

Le formulaire de [`TripPlanner.tsx`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/frontend/src/TripPlanner.tsx) prépare le JSON de la promenade. Il peut reprendre un brouillon conservé par identifiant de départ, propose 1 à 6 heures, les quatre intérêts, les étapes requises et trois vitesses. Pour « maintenant », il calcule la date et l'heure dans `Africa/Casablanca` ; pour une autre date, il utilise les champs saisis. Une arrivée vide est omise du JSON, ce qui demande le retour au départ. Après un succès, le bouton « Modifier ma promenade » ramène au formulaire ; un nouvel envoi remplace le résultat affiché.

[`api.ts`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/frontend/src/api.ts) centralise `fetch`, la sérialisation JSON, les erreurs HTTP et une limite de 30 secondes. [`useTask()`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/frontend/src/ui.tsx) annule la tâche précédente ; `useResource()` annule aussi les lectures devenues obsolètes lors d'un changement de fiche. Une réponse tardive annulée ne doit pas écraser l'écran courant. Les échecs métier HTTP 200 d'itinéraire sont traduits en messages sans ouvrir la carte. Si `/map` échoue, la liste des étapes et ses temps restent consultables.

Les feuilles [`design.css`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/frontend/src/design.css) et [`screens.css`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/frontend/src/screens.css) définissent les vues adaptatives. Les composants utilisent des libellés, `role="status"` ou `role="alert"`, des boutons accessibles au clavier et la remise du focus sur le titre. La [recette de Phase 4](historique.md) a contrôlé des tailles d'écran et des scénarios simulés ; elle ne vaut pas essai avec lecteur d'écran vocal ni caméra sur téléphone réel.
