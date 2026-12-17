"""Render the validation-only CLIP diagnostics into a French technical report."""
import json
from pathlib import Path

from tourismo.store import ROOT


def table(labels, matrix):
    headers=[str(x or 'inconnu') for x in labels]
    lines=['| réel  prédit | '+' | '.join(headers)+' |','|'+'---|'*(len(headers)+1)]
    for label,line in zip(headers,matrix): lines.append('| '+label+' | '+' | '.join(map(str,line))+' |')
    return '\n'.join(lines)


def main():
    base=ROOT/'workspace-data/phase2/diagnostics'; data=json.loads((base/'diagnostics.json').read_text(encoding='utf-8'))
    lines=['# Diagnostic CLIP huit monuments — validation seulement','',
           '**Aucune image ni aucun score de test n’est lu par ce rapport.** Calcul sur les 123 références train et les 70 validations (50 connues, 20 inconnues). Les vecteurs réutilisés sont en cache hors Git; l’empreinte de ses entrées est dans diagnostics.json. Prétraitement 224×224, normalisation CLIP, cosine; latence embedding sur CPU, ONNX Runtime 2 threads intra-op / 1 inter-op.','',
           '## Comparaison et calibration exhaustive','',
           '| Méthode | Top-1 brut connu | Couverture globale | Couverture minimale classe | Précision des réponses | FA inconnues | Macro-F1 | Seuil | Marge | Latence médiane/p95 ms | Configurations Pareto |','|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    for m,v in data['method'].items():
        s=v['selected']; lines.append(f"| {m} | {v['top1_before_abstention']['known_top1_accuracy']:.1%} | {s['known_coverage']:.1%} | {s['min_class_coverage']:.1%} | {s['answered_precision']:.1%} | {s['unknown_false_accepts']}/20 | {s['macro_f1']:.3f} | {s['threshold']:.6f} | {s['margin']:.6f} | {v['validation_embedding_median_ms']:.1f}/{v['validation_embedding_p95_ms']:.1f} | {v['pareto_count']} |")
    lines += ['', 'Objectifs : **couverture ≥70 % pour chacune des huit classes**, précision réponses ≥95 % par classe, fausses acceptations inconnues ≤2 %. Aucun candidat ne passe. La couverture minimale par classe est limitée par Bab El Khemis (4 validations) et les classements/marges propres à chaque classe; l’optimisation globale ne peut donc pas être interprétée comme succès 8/8. Le candidat Top-2 reste le meilleur compromis expérimental selon le macro-F1 sous zéro FA, mais ne couvre que 34 % globalement et 16,7 % pour sa classe la moins couverte.', '',
           '## Métriques par classe — candidat Top-2', '', '| Monument | n validation | groupes validation | réponses | erreurs | abstentions | précision | rappel | F1 | couverture |', '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    top=data['method']['top2']['selected']
    for label,st in top['classes'].items():
        refs=data['training_references'][label]
        fmt=lambda x: '—' if x is None else f'{x:.1%}'
        lines.append(f"| {label} | {st['support']} | {refs['validation_groups']} | {st['answered']} | {st['errors']} | {st['abstentions']} | {fmt(st['precision'])} | {fmt(st['recall'])} | {st['f1']:.3f} | {fmt(st['coverage'])} |")
    lines += ['', 'Latence mesurée sur validation : prétraitement et appel ONNX après vérification et décodage local de la photo; CPUExecutionProvider, 2 threads intra-op et 1 inter-op. Décodage réseau et upload exclus.', '', '## Top-1 sans abstention — matrice du candidat Top-2', '', table(top['labels'],data['method']['top2']['top1_before_abstention']['confusion']), '',
              '## Après abstention — matrice du candidat Top-2', '', table(top['labels'],top['confusion']), '',
              'Les exports complets pour chaque méthode, seuil et marge sont dans `workspace-data/phase2/diagnostics/diagnostics.json`; le détail par image (label réel, top-1/top-2 et scores, marge, décision et motif, classements corrects rejetés) est dans `per-image.csv`. La grille a évalué toutes les paires distinctes score/marge observées (5 041 par méthode); le front non dominé est conservé dans le JSON.']
    lines += ['', '## Besoins pour une galerie V2', '', '| Monument | Références train | Groupes train | Validation | Groupes validation | Références additionnelles pour 18 |', '|---|---:|---:|---:|---:|---:|']
    for label,x in data['training_references'].items(): lines.append(f"| {label} | {x['images']} | {x['groups']} | {x['validation_images']} | {x['validation_groups']} | {x['additional_references_to_18']} |")
    lines += ['', 'Priorité quantitative : Dar Jamaï (+8 références, seulement 2 groupes train et 1 groupe validation), Qara (+7, 6 groupes train et 2 validation), Bab El Khemis (+6, 9 groupes train). Pour réduire la fuite entre vues, collecter des groupes/auteurs réellement nouveaux et garder chaque série dans une seule partition. Varier vues frontales/obliques, proches/éloignées, intérieurs/extérieurs lorsque pertinents, éclairage et obstructions. Ces catégories sont des recommandations de collecte, pas une annotation déjà mesurée. Dataset figé inchangé; toute collecte V2 séparée devra avoir provenance, licence, empreinte et contrôle de doublons puis accord du responsable dataset.', '',
              '## Limites et reproductibilité', '',
              'Le test historique de 63 images a été observé avant gel complet. Il est exploratoire, compromis et exclu de tout choix ou calibration de ce diagnostic. Ne pas le relancer; obtenir un nouveau test tenu à l’écart pour toute évaluation indépendante. Cela ne transforme pas les groupes de validation en échantillon représentatif du terrain.', '',
              'Parité du endpoint HTTP FastAPI `POST /recognitions` sur les 70 validations : 0 divergence pour Top-2; commande `.\\.venv\\Scripts\\python.exe -m scripts.verify_candidate_parity`. Suite ciblée: 29 tests API, dataset et classement candidat; `pip check` est propre. La suite complète échoue à la collecte de Lot 4 car le paquet Python `onnx` manque; PyPI est inaccessible dans cet environnement. Exécution ciblée : `.\\.venv\\Scripts\\python.exe -m pytest -q tests/test_vision_candidate.py tests/test_app.py tests/test_vision_dataset.py`.', '',
              'L’empreinte des poids, manifeste, prétraitement, galerie candidate, runtime et scripts ainsi que le commit de gel sont dans `configs/vision-meknes-candidate.lock.json`. La calibration sélectionnée est Top-2; les scores exportés et le cache d’embeddings restent locaux sous `workspace-data/phase2/diagnostics/`.', '',
              'Commandes : `.\\.venv\\Scripts\\python.exe -m scripts.diagnose_clip_validation` puis `.\\.venv\\Scripts\\python.exe -m scripts.render_phase2_report`. L’analyse ne sélectionne que les lignes train et validation et confirme les effectifs attendus avant calcul. `TOURISMO_VISION_CANDIDATE` active le runtime candidat; supprimer cette variable et redémarrer FastAPI pour retour au mode historique.']
    (ROOT/'docs/phase2-vision.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print('Wrote docs/phase2-vision.md')

if __name__=='__main__': main()
