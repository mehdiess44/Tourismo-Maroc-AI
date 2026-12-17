# Architecture de l'application

## Deux composants exécutés, plusieurs modules internes

Le client est une application React et TypeScript sous [`frontend/src`](https://github.com/mehdiess44/Tourismo-Maroc-AI/tree/main/frontend/src). Vite la compile en fichiers statiques dans `frontend/dist`. FastAPI, défini dans [`tourismo/api.py`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/tourismo/api.py), sert ces fichiers et expose sept routes JSON ou multipart sous la **même origine** dans l'image de démonstration. En développement, [`frontend/vite.config.ts`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/frontend/vite.config.ts) relaie ces routes vers FastAPI. Le client emploie des URL relatives.

Le backend est un **seul processus Uvicorn** dans le conteneur `app`, avec des modules Python internes : [`store.py`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/tourismo/store.py) lit les fiches, [`vision.py`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/tourismo/vision.py) classe les photos et [`planning.py`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/tourismo/planning.py) calcule les promenades. Ils ne sont pas des services déployés séparément. Le second conteneur, `db`, exécute PostgreSQL avec l'extension PostGIS. Dans la configuration de livraison, `store.catalog()` lit les documents JSONB de cette base ; les fichiers du réseau piéton et les poids ONNX restent dans l'image applicative.

```mermaid
flowchart LR
  U[Visiteur] --> R[React et TypeScript]
  R -- HTTP JSON ou multipart --> A[FastAPI : tourismo.api]
  A --> S[store : catalogue]
  S --> DB[(PostgreSQL et PostGIS)]
  A --> V[vision : CLIP ONNX et fusion V3]
  V --> M[(vision.onnx et configuration)]
  A --> P[planning : promenades]
  P --> N[(network.json et streets.geojson)]
  A -- fichiers statiques --> R
```

La [procédure de démarrage](demarrage.md) détaille le clone, Git LFS, la construction et le chargement. [`Dockerfile`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/Dockerfile) compile d'abord React avec Node 22, installe ensuite les dépendances Python verrouillées, copie le modèle et le catalogue, vérifie les artefacts, puis sert l'application avec Python 3.13. [`compose.delivery.yaml`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/compose.delivery.yaml) lie `app` à `db`, aux deux secrets locaux et au volume persistant.

## Parcours d'une requête

Pour une photo, [`Photo.tsx`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/frontend/src/Photo.tsx) valide le fichier, affiche son aperçu et forme un `FormData` avec `kind=monument` et `photo`. [`api.ts`](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/frontend/src/api.ts) envoie `POST /recognitions`. FastAPI contrôle la taille du formulaire ; `vision.decode()` décode l'image, `vision.recognize()` appelle ONNX puis applique la décision V3. Le client ouvre `GET /entities/{identifier}` uniquement pour un candidat unique valide. La fiche peut ensuite ouvrir le formulaire de promenade ; `POST /itineraries` renvoie des étapes ou un échec métier. Voir le [pipeline de reconnaissance](reconnaissance.md) et le [calcul des itinéraires](planification.md).

```mermaid
sequenceDiagram
  participant UI as React
  participant API as FastAPI
  participant IA as vision.py
  participant DB as PostgreSQL
  UI->>API: POST /recognitions (photo)
  API->>IA: decode, embedding, classement
  IA-->>API: candidate ou uncertain
  API-->>UI: HTTP 200 et décision
  opt candidat unique
    UI->>API: GET /entities/id
    API->>DB: SELECT document
    DB-->>API: fiche JSONB
    API-->>UI: fiche
  end
```

Une photo n'est pas enregistrée par l'API entre les requêtes. Le [rapport de recette historique](historique.md) précise le périmètre du contrôle de confidentialité réalisé sur PC B ; il ne prouve pas l'absence de toute copie dans les journaux du système hôte.
