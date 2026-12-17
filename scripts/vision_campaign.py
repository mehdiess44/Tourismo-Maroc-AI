"""Reproducible CPU CLIP campaign for the eight-site Meknes dataset."""
import argparse
import json
from itertools import product
from math import ceil
from pathlib import Path
from statistics import median
from time import perf_counter

import numpy as np

from scripts.compare_vision import digest, image, inspect, save, session
from tourismo.store import ARTIFACTS, DATA, ROOT, read_json
from tourismo.vision import distinct_scores, preprocess, rank


def gallery(rows, directory, runtime):
    cfg = {"method":"clip", "size":224, "mean":[.48145466,.4578275,.40821073],
           "std":[.26862954,.26130258,.27577711], "thresholds":{}, "labels":[],
           "reference_ids":[], "gallery":[]}
    for row in rows:
        vector=runtime.run(["image_embeds"], {runtime.get_inputs()[0].name:preprocess(image(directory,row),cfg)})[0].ravel()
        norm=np.linalg.norm(vector)
        if not np.isfinite(norm) or norm==0: raise ValueError(f"Vecteur invalide {row['id']}")
        cfg['labels'].append(row['label']); cfg['reference_ids'].append(row['id']); cfg['gallery'].append((vector/norm).tolist())
    return cfg


def observe(rows, directory, config, runtime, method):
    matrix=np.asarray(config['gallery'],dtype=np.float32); labels=config['labels']; by={x:[] for x in sorted(set(labels))}
    for label,v in zip(labels,matrix): by[label].append(v)
    prototypes={k:np.mean(v,axis=0)/np.linalg.norm(np.mean(v,axis=0)) for k,v in by.items()}
    result=[]
    for row in rows:
        photo=image(directory,row); start=perf_counter()
        v=runtime.run(['image_embeds'],{runtime.get_inputs()[0].name:preprocess(photo,config)})[0].ravel(); v=v/max(np.linalg.norm(v),1e-12)
        sims=matrix@v
        scores={k: (float(max(sims[i] for i,x in enumerate(labels) if x==k)) if method=='max' else
                    float(np.mean(sorted([sims[i] for i,x in enumerate(labels) if x==k],reverse=True)[:2])) if method=='top2' else
                    float(prototypes[k]@v)) for k in by}
        ranked=sorted(scores.items(),key=lambda x:(-x[1],x[0])); elapsed=(perf_counter()-start)*1000
        result.append((row['label'],ranked[0][0],ranked[0][1],ranked[0][1]-ranked[1][1],elapsed,row['group']))
    return result


def metrics(rows, labels, threshold, margin):
    keys=sorted(labels)+[None]; cm=[[0]*len(keys) for _ in keys]
    for truth,pred,score,gap,*_ in rows:
        choice=pred if score>=threshold and gap>=margin else None; cm[keys.index(truth)][keys.index(choice)]+=1
    cls={}
    for i,k in enumerate(keys[:-1]):
        tp=cm[i][i]; n=sum(cm[i]); p=sum(r[i] for r in cm); cls[k]={"n":n,"predicted":p,"response":1-cm[i][-1]/n if n else None,"precision":tp/p if p else None,"recall":tp/n if n else None,"f1":2*tp/(p+n) if p+n else 0,"coverage":1-cm[i][-1]/n if n else None}
    unknown=sum(cm[-1]); return {"labels":keys,"confusion":cm,"classes":cls,"n":len(rows),"abstention":sum(r[-1] for r in cm)/len(rows) if rows else 0,"response":sum(sum(r[:-1]) for r in cm)/len(rows) if rows else 0,"unknown_fp":(unknown-cm[-1][-1])/unknown if unknown else 0,"answered":sum(sum(r[:-1]) for r in cm)}


def calibrate(rows, labels):
    def quality(pair):
        m = metrics(rows, labels, *pair)
        classes = list(m["classes"].values())
        return (-m["unknown_fp"], -sum(c["predicted"] - round((c["recall"] or 0) * c["n"]) for c in classes),
                min(c["recall"] or 0 for c in classes), sum(c["f1"] for c in classes), *pair)
    thresholds = {round(row[2] - 0.000005, 5) for row in rows} | {1.01}
    margins = [n / 100 for n in range(1, 21)]
    return max(product(thresholds, margins), key=quality)


def choose(rows, labels):
    candidates=[]
    for threshold,margin in product(sorted({round(r[2]-1e-5,5) for r in rows}|{1.01}),[i/1000 for i in range(5,101,5)]):
        m=metrics(rows,labels,threshold,margin); good=[r for r in rows if r[0] is not None and r[2]>=threshold and r[3]>=margin]
        precision=sum(r[0]==r[1] for r in good)/len(good) if good else 0; coverage=len(good)/sum(r[0] is not None for r in rows)
        f1=sum(c['f1'] for c in m['classes'].values())/len(labels); minrec=min(c['recall'] or 0 for c in m['classes'].values())
        candidates.append(((m['unknown_fp']==0 and precision>=.95 and coverage>=.70, -m['unknown_fp'],-(1-precision),minrec,f1,-threshold,-margin),(threshold,margin,m,precision,coverage)))
    return max(candidates,key=lambda x:x[0])[1]


def main():
    p=argparse.ArgumentParser(); p.add_argument('stage',choices=['prepare','test']); p.add_argument('output',type=Path); p.add_argument('--manifest',type=Path,default=DATA/'vision-final/manifest.json'); p.add_argument('--images',type=Path,default=ROOT/'workspace-data/vision-final/images'); a=p.parse_args()
    rows,kinds=inspect(a.manifest); labels=kinds['monument']; model=ARTIFACTS/'vision.onnx'; rt=session(model); out=a.output; gal=out/'vision.json'; lock=out/'lock.json'
    hashes={'manifest':digest(a.manifest),'model':digest(model)}
    if a.stage=='prepare':
        out.mkdir(parents=True,exist_ok=False); train=[r for r in rows if r['partition']=='train']; cfg=gallery(train,a.images,rt); val=[r for r in rows if r['partition']=='validation']; variants={}
        for method in ('max','top2','prototype'):
            obs=observe(val,a.images,cfg,rt,method); t,m,met,prec,cov=choose(obs,labels); variants[method]={'threshold':t,'margin':m,'validation':metrics(obs,labels,t,m),'precision':prec,'coverage':cov,'passed':met['unknown_fp']==0 and prec>=.95 and cov>=.70}
        winner=max(variants,key=lambda k:(variants[k]['passed'],variants[k]['validation']['unknown_fp']==0,variants[k]['precision'],variants[k]['coverage']))
        cfg['ranking']=winner; cfg['thresholds']={'monument':variants[winner]['threshold']}; cfg['margins']={'monument':variants[winner]['margin']}; save(gal,cfg)
        lock_data=dict(hashes,gallery=digest(gal),ranking=winner,parameters=variants[winner],code='uncommitted-pre-freeze'); save(lock,lock_data); save(out/'validation.json',variants)
        print(json.dumps({'train':len(train),'validation':len(val),'labels':sorted(labels),'variants':variants,'winner':winner},indent=2)); return
    frozen=read_json(lock)
    if (out/'test.json').exists(): raise ValueError('Résultat test déjà présent; aucune seconde passe autorisée.')
    if frozen.get('test_started'): raise ValueError('Passe test déjà consommée.')
    if frozen.get('gallery')!=digest(gal) or any(frozen.get(key) != value for key, value in hashes.items()): raise ValueError('Gel invalide.')
    frozen['test_started']=True; save(lock,frozen)
    config=read_json(gal); test=[r for r in rows if r['partition']=='test']; obs=observe(test,a.images,config,rt,config['ranking'])
    t=config['thresholds']['monument']; m=config['margins']['monument']; report=metrics(obs,labels,t,m)
    times=sorted(r[4] for r in obs); report.update(groups=len({r['group'] for r in test}),median_ms=median(times),p95_ms=times[ceil(.95*len(times))-1],hashes=frozen)
    save(out/'test.json',report)

if __name__=='__main__': main()
