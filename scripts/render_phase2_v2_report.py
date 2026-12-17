"""Render the V2 constrained-resource experiments into a French report."""
import json
from pathlib import Path
import numpy as np
from tourismo.store import ROOT


def matrix(labels, cm):
    names=[x or 'inconnu' for x in labels]
    out=['| réel  prédit | '+' | '.join(names)+' |','|'+'---|'*(len(names)+1)]
    out += ['| '+name+' | '+' | '.join(str(v) for v in row)+' |' for name,row in zip(names,cm)]
    return '\n'.join(out)


def precision_coverage_svg(frontier, selected, v1):
    width,height=720,430; left,right,top,bottom=78,30,30,70; pw,ph=width-left-right,height-top-bottom
    def xy(c,p): return left+c*pw,top+(1-p)*ph
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">','<rect width="100%" height="100%" fill="white"/>']
    for tick in range(0,11,2):
        frac=tick/10; x=left+frac*pw; y=top+(1-frac)*ph
        parts.append(f'<path d="M{x:.1f},{top} V{top+ph} M{left},{y:.1f} H{left+pw}" stroke="#d7dde5" stroke-width="1"/>')
        parts.append(f'<text x="{x:.1f}" y="{top+ph+22}" text-anchor="middle" font-size="12">{tick*10}%</text>')
        parts.append(f'<text x="{left-12}" y="{y+4:.1f}" text-anchor="end" font-size="12">{tick*10}%</text>')
    parts.append(f'<path d="M{left},{top} V{top+ph} H{left+pw}" fill="none" stroke="#263445" stroke-width="2"/>')
    points=sorted(frontier,key=lambda c:c['known_coverage'])
    if points:
        path=' '.join(('M' if i==0 else 'L')+f"{xy(c['known_coverage'],c['answered_precision'])[0]:.1f},{xy(c['known_coverage'],c['answered_precision'])[1]:.1f}" for i,c in enumerate(points))
        parts.append(f'<path d="{path}" fill="none" stroke="#1876d2" stroke-width="2"/>')
    for c in points:
        x,y=xy(c['known_coverage'],c['answered_precision']); color='#167d5a' if c['unknown_false_accepts']==0 else '#cc7a00'
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{color}" opacity=".8"><title>Couverture {c["known_coverage"]:.1%}, précision {c["answered_precision"]:.1%}, FA inconnues {c["unknown_false_accepts"]}</title></circle>')
    x,y=xy(selected['known_coverage'],selected['answered_precision']);parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="8" fill="#cf3131" stroke="white" stroke-width="2"><title>Candidat V2 retenu</title></circle>')
    x,y=xy(v1['known_coverage'],v1['answered_precision']);parts.append(f'<rect x="{x-5:.1f}" y="{y-5:.1f}" width="10" height="10" fill="#5f6874"><title>V1 Top-2</title></rect>')
    parts.extend([f'<text x="{left+pw/2}" y="{height-18}" text-anchor="middle" font-size="14">Couverture des monuments connus</text>',f'<text transform="translate(20 {top+ph/2}) rotate(-90)" text-anchor="middle" font-size="14">Précision parmi les réponses</text>','</svg>'])
    return '\n'.join(parts)


def precision_coverage_frontier(rows):
    import math
    from itertools import product
    score=np.array([r['score1'] for r in rows]); gap=np.array([r['margin'] for r in rows]); sim=np.array([r['clip_similarity'] for r in rows]); known=np.array([r['truth'] is not None for r in rows]); correct=np.array([r['truth'] is not None and r['truth']==r['pred1'] for r in rows]);
    thresholds=sorted(set(score.tolist())|{math.nextafter(float(score.max()),math.inf)}); margins=sorted(set(gap.tolist())|{math.nextafter(float(gap.max()),math.inf)}); sims=sorted(set(sim.tolist())|{math.nextafter(float(sim.max()),math.inf)}); points={}
    for t,m,c in product(thresholds,margins,sims):
        accepted=(score>=t)&(gap>=m)&(sim>=c); n=int(np.sum(accepted&known)); hits=int(np.sum(accepted&correct)); fp=int(np.sum(accepted&~known)); coverage=n/max(int(known.sum()),1); precision=hits/max(n,1); key=(coverage,precision,fp)
        points.setdefault(key,{'known_coverage':coverage,'answered_precision':precision,'unknown_false_accepts':fp})
    all_points=list(points.values()); frontier=[]
    for p in all_points:
        if not any(q['known_coverage']>=p['known_coverage'] and q['answered_precision']>=p['answered_precision'] and q['unknown_false_accepts']<=p['unknown_false_accepts'] and (q['known_coverage']>p['known_coverage'] or q['answered_precision']>p['answered_precision'] or q['unknown_false_accepts']<p['unknown_false_accepts']) for q in all_points): frontier.append(p)
    return frontier


def main():
    root=ROOT/'workspace-data/phase2/v2';ridge=json.loads((root/'ridge-results.json').read_text(encoding='utf-8'));aug=json.loads((root/'ridge-augment-results.json').read_text(encoding='utf-8'));contain=json.loads((root/'ridge-contain-results.json').read_text(encoding='utf-8'));fusion=json.loads((root/'ridge-fusion-results.json').read_text(encoding='utf-8'));v1=json.loads((ROOT/'workspace-data/phase2/diagnostics/diagnostics.json').read_text(encoding='utf-8'));latv1=json.loads((root/'http-top2.json').read_text(encoding='utf-8'));latv2=json.loads((root/'http-fusion.json').read_text(encoding='utf-8'));w=str(fusion['selected_weight']);f=fusion['weights'][w];s=f['selected'];labels=fusion['labels'];unknown=len([x for x in json.loads((ROOT/'data/vision-final/manifest.json').read_text(encoding='utf-8')) if x['partition']=='validation' and x['label'] is None]);
    known_truth=[x['truth'] for x in f['per_image']];raw_pred=[x['pred1'] for x in f['per_image']];idx={label:i for i,label in enumerate(labels)};rawcm=[[0]*9 for _ in range(9)]
    for truth,pred in zip(known_truth,raw_pred):rawcm[idx[truth] if truth else 8][idx[pred]]+=1
    sizes={}
    for p in ('configs/vision-meknes-candidate.json','configs/vision-meknes-ridge-v2.json'):sizes[p]=Path(ROOT/p).stat().st_size
    lines=['# Phase 2 CLIP V2 — Ridge et fusion sous contraintes', '',
      '## Résumé des résultats', '',
      'Les expériences utilisent les embeddings CLIP V1 compatibles (512 dimensions), les 123 exemples stricts train et les 70 validations (50 connues, 20 inconnues). Aucun poids ONNX n’a été modifié. Aucun nouvel entraînement de l’encodeur n’a été réalisé. Les 63 photos de test historiques ne sont ni relues ni scorées par cette mission.', '',
      '| Candidat | Top-1 brut validation | Couverture après abstention | Couverture min. classe | Précision réponses | FA inconnues | Erreurs connues acceptées | Macro-F1 | Latence HTTP médiane / p95 (ms) | Taille config |', '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    v1s=v1['method']['top2']['selected'];lines.append(f"| V1 Top-2 | {v1['method']['top2']['top1_before_abstention']['known_top1_accuracy']:.1%} | {v1s['known_coverage']:.1%} | {v1s['min_class_coverage']:.1%} | {v1s['answered_precision']:.1%} | {v1s['unknown_false_accepts']}/20 | {sum(c['errors'] for c in v1s['classes'].values())} | {v1s['macro_f1']:.3f} | {latv1['http_latency_median_ms']:.1f} / {latv1['http_latency_p95_ms']:.1f} | {sizes['configs/vision-meknes-candidate.json']/1e6:.2f} MB |")
    lines.append(f"| V2 Ridge strict | {ridge['validation_top1_accuracy']:.1%} | {ridge['selected']['known_coverage']:.1%} | {ridge['selected']['min_class_coverage']:.1%} | {ridge['selected']['answered_precision']:.1%} | {ridge['selected']['unknown_false_accepts']}/20 | {ridge['selected']['wrong_known_answers']} | {ridge['selected']['macro_f1']:.3f} | — | — |")
    lines.append(f"| V2 Ridge + augmentations | {aug['validation_top1_accuracy']:.1%} | {aug['selected']['known_coverage']:.1%} | {aug['selected']['min_class_coverage']:.1%} | {aug['selected']['answered_precision']:.1%} | {aug['selected']['unknown_false_accepts']}/20 | {aug['selected']['wrong_known_answers']} | {aug['selected']['macro_f1']:.3f} | — | — |")
    lines.append(f"| V2 Ridge + prétraitement contain | {contain['validation_top1_accuracy']:.1%} | {contain['selected']['known_coverage']:.1%} | {contain['selected']['min_class_coverage']:.1%} | {contain['selected']['answered_precision']:.1%} | {contain['selected']['unknown_false_accepts']}/20 | {contain['selected']['wrong_known_answers']} | {contain['selected']['macro_f1']:.3f} | — | — |")
    lines.append(f"| **V2 fusion Ridge/CLIP (w={w})** | {f['validation_top1_accuracy']:.1%} | **{s['known_coverage']:.1%}** | **{s['min_class_coverage']:.1%}** | {s['answered_precision']:.1%} | {s['unknown_false_accepts']}/20 | {s['wrong_known_answers']} | {s['macro_f1']:.3f} | {latv2['http_latency_median_ms']:.1f} / {latv2['http_latency_p95_ms']:.1f} | {sizes['configs/vision-meknes-ridge-v2.json']/1e6:.2f} MB |")
    curve=precision_coverage_frontier(f['per_image'])
    (ROOT/'docs/phase2-v2-precision-couverture.svg').write_text(precision_coverage_svg(curve,s,v1s)+'\n',encoding='utf-8')
    weakest=min(s['classes'],key=lambda label:s['classes'][label]['coverage'])
    correct_top1=int(round(f['validation_top1_accuracy']*50)); accepted_known=sum(c['answers'] for c in s['classes'].values())
    lines += ['', '### Courbe précision-couverture (validation)', '', '![Frontière précision-couverture V1/V2](phase2-v2-precision-couverture.svg)', '', f"Le candidat final est la fusion à poids fixe **{float(w):.0%} Ridge / {1-float(w):.0%} similarité CLIP**, scores standardisés par requête, puis trois gardes simples : seuil de score fusionné, marge et similarité maximale aux références V1 de la classe. Les scores ne sont pas des probabilités. Le Top-1 brut fusionné est {f['validation_top1_accuracy']:.0%} ({correct_top1}/50); les réponses acceptées couvrent {accepted_known}/50 connues, sans erreur connue ni acceptation inconnue sur cette validation.", '',
      f"**Les objectifs ne sont pas atteints** : couverture demandée ≥70 % par classe; le minimum mesuré est {s['min_class_coverage']:.1%} ({weakest}). La précision mesurée des réponses est {s['answered_precision']:.1%}, {s['unknown_false_accepts']}/20 inconnues acceptées. Ces proportions sont des résultats de validation et ne prouvent aucune généralisation. La petite taille des classes et les groupes limités rendent les estimations fragiles.", '',
      '## Sélection Ridge et validation croisée groupée', '',
      'Ridge multiclasse NumPy sur embeddings L2-normalisés, cibles one-hot, pondération équilibrée par classe, centrage non pénalisé pour le biais et régularisation L2. Résolution via `numpy.linalg.solve` (aucune inversion explicite). Graine fixe '+str(20261217)+', groupes complets assignés à 5 plis; augmentations dérivées gardent le groupe de l’original.', '',
      '| alpha | Strict CV macro-F1 | Strict CV exactitude | Augmenté CV macro-F1 | Augmenté CV exactitude |', '|---:|---:|---:|---:|---:|']
    for a,b in zip(ridge['cv'],aug['cv']):lines.append(f"| {a['alpha']} | {a['macro_f1']:.3f} | {a['accuracy']:.3f} | {b['macro_f1']:.3f} | {b['accuracy']:.3f} |")
    lines += ['', f"Alpha retenu: {ridge['selected_alpha']} pour Ridge strict et {aug['alpha']} pour Ridge augmenté (macro-F1 moyen CV maximal). La fusion n’a pas d’hyperparamètre appris; poids {w} sélectionné dans la petite grille fixe 0,25/0,50/0,75 sur validation. Seuils fusion: score {s['ridge_threshold']:.6f}, marge {s['margin_threshold']:.6f}, cosinus CLIP {s['clip_similarity_threshold']:.6f}. Balayage des seuils par chaque valeur observée score/marge/similarité : {f['grid_size']:,} combinaisons par poids; front de Pareto retenu: {f['frontier_count']} configurations.", '',
      '## Métriques par monument — V2 fusion après abstention', '', '| Monument | n | Groupes val. | Réponses | Erreurs | Abstentions | Précision | Rappel | F1 | Couverture |', '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    train_rows=[r for r in json.loads((ROOT/'data/vision-final/manifest.json').read_text(encoding='utf-8')) if r['partition']=='train']
    fold_sizes=[sum(r['group'] in ridge['cv_group_folds'][str(k)] for r in train_rows) for k in range(5)]
    fold_groups=[len(ridge['cv_group_folds'][str(k)]) for k in range(5)]
    lines.insert(lines.index('## Métriques par monument — V2 fusion après abstention'),f"Plis rééquilibrés et disjoints par auteur/groupe : {', '.join(f'{fold_groups[k]} groupes / {fold_sizes[k]} images' for k in range(5))}. Les images dérivées gardent le pli de leur source.")
    base=json.loads((ROOT/'workspace-data/phase2/diagnostics/diagnostics.json').read_text(encoding='utf-8'))
    for label,c in s['classes'].items():
        groups=base['training_references'][label]['validation_groups'];fmt=lambda x:'—' if x is None else f'{x:.1%}'
        lines.append(f"| {label} | {c['support']} | {groups} | {c['answers']} | {c['errors']} | {c['abstentions']} | {fmt(c['precision'])} | {fmt(c['recall'])} | {c['f1']:.3f} | {fmt(c['coverage'])} |")
    demo={}
    for row in f['per_image']:
        if row['truth'] is not None and row['decision']==row['truth'] and row['truth'] not in demo:demo[row['truth']]=row['id']
    lines += ['', '### Exemples de démonstration (validation seulement)', '', 'Chaque identifiant ci-dessous est une photo de validation reconnue correctement par le candidat, sans substitution manuelle. Les exemples sont des illustrations du jeu de validation, pas des données de test indépendant.', '', '| Monument | Identifiant de photo |', '|---|---|']
    for label in labels:lines.append(f"| {label} | {demo.get(label,'Aucune réponse correcte acceptée')} |")
    lines += ['', '## Matrices V2 fusion', '', '### Top-1 brut, sans abstention', '', matrix(labels+[None],rawcm), '', '### Après abstention', '', matrix(s['classes'] and labels+[None],s['confusion']), '',
       '## Données et besoins V2', '', '| Monument | Références train | Groupes train | Références validation | Groupes validation | Déficit vers 18 strictes |', '|---|---:|---:|---:|---:|---:|']
    for label,d in base['training_references'].items():lines.append(f"| {label} | {d['images']} | {d['groups']} | {d['validation_images']} | {d['validation_groups']} | {d['additional_references_to_18']} |")
    lines += ['', 'Déficits de références : Dar Jamaï +8, Qara +7, Bab El Khemis +6. Dar Jamaï n’a que 2 groupes d’entraînement et 1 groupe de validation. Les groupes faibles et la confusion brute entre Dar Jamaï, Bou Inania et Moulay Ismaïl justifient de collecter des vues multi-angles et intérieurs/extérieurs adaptés, dans de nouveaux groupes d’auteurs; ces types de vues sont une proposition, pas des annotations mesurées.', '',
       '### Réserve', '', 'L’audit confirme 93 entrées et catégories conformes au manifeste (Bab Mansour 13, Bou Inania 4, Moulay Ismaïl 5, Héri es-Souani 27, Agdal 6, inconnues 38). L’archive ZIP passe CRC et les 93 SHA-256 correspondent aux entrées du manifeste. Après contrôle des groupes, sources normalisées et empreintes exactes contre les partitions strictes, seules 2 images Bab Mansour et 3 inconnues semblent disjointes; les autres candidates recoupent les partitions strictes. Aucune autorisation du responsable du dataset n’est présente : **aucune image de réserve n’a été utilisée**, aucun manifeste V2 n’a été créé. Les 5 candidates apparentes nécessitent encore revue d’auteur, doublons perceptuels et approbation avant toute utilisation.', '',
       '## Latence, intégration et reproduction', '', f"Mesure HTTP après échauffement, 70 requêtes locales, une requête d’échauffement exclue, même PC et même endpoint : V1 médiane/p95 {latv1['http_latency_median_ms']:.2f}/{latv1['http_latency_p95_ms']:.2f} ms; V2 fusion {latv2['http_latency_median_ms']:.2f}/{latv2['http_latency_p95_ms']:.2f} ms. V2 reste proche en médiane, avec p95 plus élevée; CPU ONNX Runtime, 2 threads intra-op et 1 inter-op.", '',
       'Artefact V2 sérialisé JSON (pas de pickle) : `configs/vision-meknes-ridge-v2.json`; empreintes dans `configs/vision-meknes-ridge-v2.lock.json`. Activation : `$env:TOURISMO_VISION_CANDIDATE=''configs/vision-meknes-ridge-v2.json''; .\\.venv\\Scripts\\python.exe -m uvicorn tourismo.api:app`. Retour V1 : `Remove-Item Env:TOURISMO_VISION_CANDIDATE` et redémarrer.', '',
       'Reproduction locale : `.\\.venv\\Scripts\\python.exe -m scripts.ridge_clip_v2`; `.\\.venv\\Scripts\\python.exe -m scripts.ridge_clip_v2_augment`; `.\\.venv\\Scripts\\python.exe -m scripts.ridge_clip_v2_contain`; `.\\.venv\\Scripts\\python.exe -m scripts.ridge_clip_v2_fusion`; `.\\.venv\\Scripts\\python.exe -m scripts.build_ridge_v2_config`; puis `.\\.venv\\Scripts\\python.exe -m scripts.verify_candidate_parity --method fusion --candidate configs/vision-meknes-ridge-v2.json`. Après le commit du code final, recalculer le lock avec `.\\.venv\\Scripts\\python.exe -m scripts.freeze_ridge_v2`. Les artefacts intermédiaires, résultats par image et caches sont sous `workspace-data/phase2/v2/` et exclus de Git.', '',
       '## Test, limites et garde-fous', '',
       'Parité du chemin HTTP V2 : 70 validations, 0 divergence. Tests ciblés, dataset et API : 32 réussis; `pip check` propre. Environnement : Python 3.13.17, NumPy 2.5.5, Pillow 12.3.0, ONNX Runtime 1.32.0. La suite complète reste non collectable car `onnx` manque et PyPI est inaccessible; aucune dépendance n’est ajoutée et le blocage n’est pas contourné. Le test V1 historique a été exposé dans une passe antérieure au gel : il n’a pas été relu ni scoré ici. Aucun résultat indépendant n’est revendiqué. Un nouveau jeu de test par groupes/auteurs inédits, gelé avant toute évaluation, est requis.', '',
       'Poids ONNX livrés inchangés. Pas de nouveau modèle téléchargé, pas de fine-tuning d’encodeur, pas de dépendance ajoutée, pas de modification du manifeste/dataset ni du frontend. Le runtime historique reste le défaut; seule la variable candidate change la configuration.']
    (ROOT/'docs/phase2-vision-v2.md').write_text('\n'.join(lines)+'\n',encoding='utf-8');print('Wrote docs/phase2-vision-v2.md')

if __name__=='__main__':main()
