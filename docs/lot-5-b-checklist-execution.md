# Lot 5 — checklist B avant l'extraction officielle

État vérifié le **2026-11-30**, branche locale et distante `lot-5` au commit `9fc2eee`. **Ne pas lancer la campagne à cet état.** Le dernier commit distant publie les fiches artisanales et la revue croisée ; il ne gèle ni le corpus ni le corrigé.

## Chemins et configuration vérifiés

- `scripts/history.py` et `scripts/lot5_ollama_bridge.py` existent. Le script d'extraction appelle `http://127.0.0.1:8080/v1/chat/completions` quand `--port 8080` est passé. Il envoie `messages`, `temperature: 0`, `max_tokens: 160`, sans nom de modèle ; le pont ajoute ce dernier et relaie vers Ollama sur `127.0.0.1:11434`.
- Python 3.11.0 et `.venv/Scripts/python.exe` sont présents. Ollama 0.40.19 répond localement. Modèle installé : `qwen2.5:1.5b` (Qwen2.5-1.5B-Instruct, GGUF `Q4_K_M`), empreinte complète `65ec06548149b04c096a120e4a6da9d4017ea809c91734ea5631e89f96ddc57b`. Le pont vérifie cette empreinte au démarrage.
- `data/history-evaluation.json` contient **5 passages et 24 questions**. `data/lot-5/campagne-proposee.json` contient **15 passages et 24 questions** ; `data/lot-5/corrige-propose.json` contient 24 réponses proposées. Les deux fichiers du Lot 5 portent encore le statut `propose_en_attente_revue_b` dans leur contenu. Aucun `data/lot-5/lot5-brut-01.jsonl` ni `lot5-brut-01.jsonl` n'existe à cette date.
- **Écart à résoudre :** `docs/lot-5-fiches.md` donne une commande utilisant `data/history-evaluation.json` (5 passages), alors que la campagne proposée en fournit 15. Il faut que Mehdi désigne explicitement le **chemin du corpus gelé** et celui du corrigé gelé ; ne pas déduire que l'ancien fichier doit être utilisé.

## À obtenir avant de démarrer

- [ ] Commit de gel publié sur `origin/lot-5`, avec identifiant à relever et décision commune A/B sur les corrections de la revue croisée.
- [ ] Chemin exact du JSON de campagne **gelé** et chemin exact du corrigé **gelé**, contenant les 24 libellés et les passages convenus ; empreintes SHA-256 à relever pour ces deux fichiers.
- [ ] Confirmation que les 16 cas répondables et 8 inconnues ont été relus après enrichissement, et que les passages attendus figurent parmi les quatre retrouvés.
- [ ] Accord de Mehdi pour lancer la campagne et nom de sortie **neuf**. `scripts.history` ouvre la sortie en écriture et effacerait une sortie existante.

## Commandes à utiliser après le gel uniquement

Dans un premier terminal PowerShell, depuis la racine du dépôt :

```powershell
ollama list
# Si Ollama n'est pas déjà actif, démarrer "ollama serve" dans ce terminal.
```

Dans un deuxième terminal, depuis la même racine :

```powershell
.\.venv\Scripts\python.exe -m scripts.lot5_ollama_bridge --port 8080
```

Le pont doit annoncer le modèle et l'empreinte attendus. La commande d'extraction a la forme **exacte attendue par l'interface du script**, avec deux chemins positionnels et `--port` :

```powershell
.\.venv\Scripts\python.exe -m scripts.history <CHEMIN_DU_CORPUS_GELÉ>.json data/lot-5/lot5-brut-01.jsonl --port 8080
```

Remplacer le seul marqueur `<CHEMIN_DU_CORPUS_GELÉ>.json` par le chemin **désigné dans le commit de gel** ; vérifier que la sortie n'existe pas avant de lancer. La commande actuellement imprimée dans `docs/lot-5-fiches.md` est :

```powershell
.\.venv\Scripts\python.exe -m scripts.history data/history-evaluation.json data/lot-5/lot5-brut-01.jsonl --port 8080
```

Elle viserait **les 5 passages historiques**, donc ne doit être utilisée que si le gel désigne explicitement ce fichier. Si le gel désigne `data/lot-5/campagne-proposee.json` ou son successeur, employer **ce** chemin. Le corrigé n'est pas un argument de `scripts.history` ; il sert à la notation après la sortie brute.

Après exécution : conserver la commande, le commit, les empreintes, la version d'Ollama, le modèle et son empreinte, la quantification, le port et le JSONL brut. Vérifier 24 lignes, 24 identifiants distincts, quatre identifiants `retrieved` et un texte `raw` par ligne. En cas d'interruption, conserver le fichier partiel et choisir un autre nom pour la relance. Arrêter le pont par **Ctrl+C**, puis `ollama stop qwen2.5:1.5b` pour libérer la RAM.

**Aucune des commandes d'extraction de cette page n'a été exécutée lors de sa rédaction.**
