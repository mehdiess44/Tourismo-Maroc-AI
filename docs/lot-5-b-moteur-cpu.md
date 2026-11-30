# Lot 5 — moteur documentaire CPU (préparation B)

**Suite de la préparation :** le 30 novembre 2026, après gel opérationnel autorisé par l’utilisateur, les **24 questions ont réellement été exécutées** sur le corpus `data/lot-5/campagne-proposee.json` (15 passages). [Manifeste](../data/lot-5/gel-operationnel-b.json) · [Mesures et versions réelles](../data/lot-5/lot5-brut-b-02-execution.json) · [Rapport](lot-5-b-rapport-final.md) · [Commandes actuelles](lot-5-b-reproduction.md). Les commandes historiques ci-dessous utilisant les cinq passages de `data/history-evaluation.json` sont remplacées, pour cette remise, par le chemin du corpus gelé.

La préparation du 30 novembre 2026 a porté sur un **essai fictif de développement** avant le gel et la campagne. Les quatre dossiers artisanaux, `data/history-evaluation.json` et `scripts/history.py` restent inchangés.

## Contrat du script existant

`scripts.history` lit le JSON, normalise les mots de chaque question et de chaque passage via `tourismo.store.normalize`, puis trie les passages par nombre de mots communs, dans l'ordre décroissant. Il garde les **quatre premiers** parmi les cinq passages existants. Il envoie un seul message utilisateur contenant les quatre textes préfixés par `[id]`, puis la question. Il fait un POST sur `http://127.0.0.1:<port>/v1/chat/completions` avec `messages`, `temperature: 0`, `max_tokens: 160`, sans champ `model`. La réponse attendue est `choices[0].message.content`. Le fichier de sortie JSONL contient `id`, `retrieved` (quatre identifiants) et `raw`. Le script ouvre ce fichier en écriture et l'écrase s'il existe.

## Moteur retenu

| Paramètre | Valeur constatée |
| --- | --- |
| Système | Windows 11 Pro, AMD Ryzen 7 PRO 5850U, 8 cœurs / 16 processeurs logiques, 15,31 Gio de RAM utilisable (16 057 412 Kio indiqués par Windows) |
| Moteur | Ollama 0.40.19, exécution `llamacpp` |
| Modèle installé | `qwen2.5:1.5b`, Qwen2.5-1.5B-Instruct, GGUF `Q4_K_M` |
| Empreinte de révision Ollama | `65ec06548149b04c096a120e4a6da9d4017ea809c91734ea5631e89f96ddc57b` |
| Taille sur disque annoncée | 986 061 892 octets |
| Service Ollama | `127.0.0.1:11434` |
| Pont du Lot 5 | `127.0.0.1:8080`, [script](../scripts/lot5_ollama_bridge.py) |
| Utilisation vérifiée | `ollama ps` : `100% CPU`, contexte 4096, environ 1,2 Go chargés ; processus `llama-server` observé à environ 1 131 Mio de mémoire résidente après le test. Ces valeurs sont ponctuelles, pas un benchmark. |

Le pont refuse de démarrer si le nom et l'empreinte du modèle local ne correspondent pas aux valeurs ci-dessus. Il ajoute le champ `model` et `stream: false` au corps envoyé par `scripts.history`, puis transmet la requête à l'API OpenAI compatible d'Ollama. Il écoute uniquement sur l'interface locale. Aucun téléchargement n'a été nécessaire : le modèle était déjà présent.

## Démarrer et arrêter

Depuis la racine du dépôt, dans PowerShell, vérifier qu'Ollama répond avec `ollama list`. L'application Ollama était déjà lancée pendant le test. Si elle ne tourne pas, lancer `ollama serve` dans un terminal distinct. Dans un autre terminal :

```powershell
python -m scripts.lot5_ollama_bridge --port 8080
```

Arrêter le pont par **Ctrl+C** dans son terminal. Décharger le modèle de la mémoire, si souhaité :

```powershell
ollama stop qwen2.5:1.5b
```

L'arrêt de l'application Ollama elle-même n'est pas nécessaire. Le port 8080 doit être libre ; le pont émet une erreur d'écoute s'il est occupé.

## Résultat du test technique

Un jeu temporaire, créé hors dépôt puis supprimé, comportait cinq passages **fictifs** (`dev-a` à `dev-e`) et une question `dev-1` sur la couleur d'un banc fictif. Il a été envoyé par `python -m scripts.history <jeu-temporaire> <sortie-temporaire> --port 8080`. La sortie comportait une ligne JSONL avec `retrieved: ["dev-a", "dev-d", "dev-b", "dev-c"]` et un champ `raw` non vide : `Le passage utilisé est [dev-a].` La recherche a donc fourni quatre passages et la chaîne HTTP/JSON a fonctionné. La réponse n'indiquait pas la couleur demandée ; cet essai ne valide **pas** la fidélité documentaire du modèle. Aucun fait historique ni passage officiel n'a été envoyé au modèle.

Sous Windows PowerShell, `Set-Content -Encoding utf8` a d'abord créé un BOM dans le jeu de développement et `read_json` l'a rejeté. Le jeu a été réécrit en UTF-8 **sans BOM** et le test a réussi. Le corpus officiel existant n'a pas ce problème ; aucun changement du lecteur JSON n'a été nécessaire.

## Rejouer la campagne gelée

Le contenu gelé provient de 7e842ff et la remise de B a été publiée à [460ae75](https://github.com/mehdiess44/Tourismo-Maroc-AI/commit/460ae759dfe9649a13b5627f41496254309d441c). Utiliser le [corpus gelé de 15 passages](../data/lot-5/campagne-proposee.json) et vérifier ses empreintes avec le [manifeste](../data/lot-5/gel-operationnel-b.json). Le petit jeu à cinq passages de data/history-evaluation.json reste le jeu historique du prototype.

Après démarrage d’Ollama et contrôle du digest, le lanceur prépare le pont, confirme le mode CPU et refuse d’écraser une sortie existante. Choisir un préfixe neuf :

```powershell
New-Item -ItemType Directory -Force output/lot-5 | Out-Null
python -m scripts.lot5_b_campaign --manifest data/lot-5/gel-operationnel-b.json --output-prefix output/lot-5/lot5-brut-rejeu-01 --port 8080
```

La campagne manuelle utilise deux consoles. Après avoir lancé le pont avec python -m scripts.lot5_ollama_bridge --port 8080, exécuter la commande suivante avec un fichier de sortie qui n’existe pas :

```powershell
python -m scripts.history data/lot-5/campagne-proposee.json output/lot-5/lot5-brut-manuel-01.jsonl --port 8080
```

Le corrigé reste réservé à la notation. Conserver les sorties partielles en cas d’arrêt et reprendre sous un autre préfixe. [Contrôles et notation déjà réalisés](lot-5-a-revue-campagne.md) · [Preuves historiques de B](lot-5-b-rapport-final.md).
