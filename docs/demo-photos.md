# Photos de démonstration

Le [guide d'architecture](architecture.md) explique le trajet HTTP de ces photos et la [page de reconnaissance](reconnaissance.md) détaille les seuils V3. Le parcours ci-dessous montre l'interface réelle ; ses deux photos font partie de la validation et ne mesurent pas un test indépendant.

Suivre la [restauration du README](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/README.md). Les photos restaurées sont dans `workspace-data/vision-final/images/`. Les auteurs, licences, sources et modifications sont répertoriés par identifiant dans le [fichier d’attribution](https://github.com/mehdiess44/Tourismo-Maroc-AI/blob/main/data/vision-final/attribution.csv).

| Photo restaurée | Décision V3 attendue |
| --- | --- |
| `commons-111476823.jpg` | Bab Mansour. Depuis la fiche, préparer une promenade de 2 h, choisir « Histoire » et le 23 décembre 2026 à 10 h. Modifier les préférences, puis recalculer. |
| `commons-103327010.jpg` | Hors catalogue. L’application s’abstient et propose de reprendre une photo. |

Les exemples font partie de la validation.

## Parcours dans l'interface

Ouvrir l'application locale indiquée dans le [guide de démarrage](demarrage.md). Envoyer `commons-111476823.jpg` depuis la page photo. V3 doit proposer **Bab Mansour comme unique candidat**. Ouvrir sa fiche historique et consulter les faits attribués à leurs sources. Choisir ensuite une promenade de **deux heures**, l'intérêt « Histoire », puis le **23 décembre 2026 à 10 h**. Demander le calcul, modifier un choix de préférence et recalculer : le nouvel itinéraire doit refléter ce choix. Les durées affichées sont des estimations.

Revenir à la page photo et envoyer `commons-103327010.jpg`. Cette photographie est hors catalogue : la décision attendue est `uncertain`, sans candidat. L'interface invite à reprendre une photo ; le catalogue manuel reste disponible. Ces deux exemples appartiennent à la validation et ne constituent pas un test indépendant.

## Revenir en V2

Dans la **même console PowerShell** que celle du démarrage, conserver le projet Compose, ses secrets et sa base :

```powershell
$env:TOURISMO_VISION_CANDIDATE = '/app/configs/vision-meknes-ridge-v2.json'
docker compose @compose up -d app
Invoke-RestMethod http://127.0.0.1:18960/health
```

La réponse de santé doit présenter une empreinte candidate commençant par `sha256:b2b69018`. Pour réactiver V3, redéfinir `TOURISMO_VISION_CANDIDATE` avec `/app/configs/vision-meknes-final.json`, puis relancer `docker compose @compose up -d app`.
