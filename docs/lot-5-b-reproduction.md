# Lot 5 — reproduction de la remise opérationnelle B

Exécuter depuis `C:\Projet_init_TourismoAi\Tourismo-Maroc-AI`, branche `lot-5`. Référence du contenu : `7e842ff99e7ae9e1bcd40090ba4276436274b077` ; le manifeste et les sorties sont pour l’instant des modifications locales non commitées. Utiliser les fichiers du même futur commit de publication. Aucune fusion automatique de `main` n’est nécessaire.

## Vérifier sans relancer le modèle

```powershell
git status --short --branch
Get-FileHash -Algorithm SHA256 data/lot-5/campagne-proposee.json,data/lot-5/corrige-propose.json
& '.\.venv\Scripts\python.exe' -m pytest -q tests/test_lot5_b_delivery.py
```

Les empreintes doivent correspondre à `data/lot-5/gel-operationnel-b.json`. Le lanceur refuse une entrée modifiée. Les tests ne lancent pas de nouvelle inférence.

## Refaire une campagne réelle sur CPU

Ollama doit être démarré (`ollama list` ; lancer `ollama serve` dans une autre console uniquement si le service est absent). Le modèle local doit porter le nom et le digest du manifeste. Les scripts utilisent la bibliothèque standard et psutil déjà installé dans le venv du projet. Le port 8080 doit être libre.

Une seule commande PowerShell lance le préchargement CPU, le pont existant et `scripts.history`, puis enregistre les requêtes reproductibles, sorties exactes, erreurs et mesures :

```powershell
& '.\.venv\Scripts\python.exe' -m scripts.lot5_b_campaign --manifest data/lot-5/gel-operationnel-b.json --output-prefix data/lot-5/lot5-brut-b-03 --port 8080
```

Choisir un préfixe neuf à chaque relance ; le lanceur refuse d’écraser les fichiers précédents. Il vérifie le digest, charge avec `num_gpu: 0` et `num_ctx: 4096`, confirme `size_vram: 0`, démarre et arrête son propre pont, puis contrôle les 24 identifiants et les empreintes. En cas d’interruption, conserver le JSONL partiel et ses journaux. Le numéro 02 désigne la campagne complète archivée ; le numéro 01 a échoué avant toute question.

Pour un lancement manuel dans deux consoles, après vérification des mêmes entrées et de l’exécution CPU :

```powershell
& '.\.venv\Scripts\python.exe' -m scripts.lot5_ollama_bridge --port 8080
```

```powershell
& '.\.venv\Scripts\python.exe' -m scripts.history data/lot-5/campagne-proposee.json data/lot-5/lot5-brut-b-manuel-01.jsonl --port 8080
```

Le script `history` seul écrase une sortie existante : vérifier d’abord son absence. Le corrigé n’est pas un argument de la commande. Arrêter le pont manuel par Ctrl+C ; `ollama stop qwen2.5:1.5b` libère le modèle. Le lanceur automatique ne ferme pas le service Ollama partagé.

## Régénérer la notation déjà décidée, sans inférence

```powershell
& '.\.venv\Scripts\python.exe' -m scripts.lot5_b_score --output-prefix data/lot-5/grille-notation-b-02-reproduction
```

Le script utilise la sortie 02 et ses décisions individuelles, vérifie leur empreinte et produit une nouvelle copie CSV/JSON. Il ne décide pas automatiquement de la vérité historique et n’ouvre aucune connexion au modèle. Les décisions 02 ne doivent pas être appliquées à un nouveau brut 03 : une nouvelle lecture sémantique est nécessaire. Ne jamais modifier le corrigé en fonction des réponses observées.

## Publication manuelle suggérée, non exécutée

```powershell
git add -- data/lot-5 scripts/lot5_b_campaign.py scripts/lot5_b_score.py tests/test_lot5_b_delivery.py docs/lot-5-fiches.md docs/lot-5-b-verdict-gel.md docs/lot-5-b-moteur-cpu.md docs/lot-5-b-rapport-final.md docs/lot-5-b-reproduction.md
git diff --cached --stat
git commit -m "Geler le lot 5 pour B et archiver la campagne Qwen CPU"
git push origin lot-5
```

Cette sélection inclut le manifeste, les deux métadonnées de gel, les réponses 02, les journaux 01/02, les décisions, la grille, les métriques et les contrôles. Elle exclut les fichiers préexistants non suivis du Lot 4 et `docs/lot-5-b-checklist-execution.md`, qui reste un historique local antérieur au gel.

Le SHA du futur commit sera relevé après ton commit manuel : ne pas le remplacer rétroactivement par la référence `7e842ff`, qui désigne le contenu de départ. Le manifeste indique expressément l’absence d’approbation de A. La publication de cette remise n’affirme pas une recette visuelle ni une clôture commune.
