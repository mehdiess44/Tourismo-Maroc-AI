"""Group-aware Ridge classifier on cached CLIP embeddings; validation only."""
import hashlib, json, math
from collections import defaultdict
from itertools import product
from pathlib import Path

import numpy as np

from scripts.diagnose_clip_validation import METHODS, cache_key, exhaustive, score_rows, summarize
from scripts.compare_vision import digest, inspect
from tourismo.store import ARTIFACTS, DATA, ROOT
from tourismo.vision import preprocess

SEED=20261217
ALPHAS=(0.01,0.1,1.0,10.0,100.0)


def grouped_folds(rows,k=5):
    grouped=defaultdict(list)
    for i,row in enumerate(rows): grouped[row['group']].append(i)
    labels=sorted({r['label'] for r in rows}); target={l:sum(r['label']==l for r in rows)/k for l in labels}
    fold_counts=[defaultdict(int) for _ in range(k)]; fold_sizes=[0]*k
    groups=sorted(grouped,key=lambda g:(-len(grouped[g]),hashlib.sha256(f'{SEED}:{g}'.encode()).hexdigest()))
    result={}
    target_size=len(rows)/k
    for group in groups:
        counts=defaultdict(int)
        for idx in grouped[group]: counts[rows[idx]['label']]+=1
        def cost(f):
            class_cost=0.0
            for fold in range(k):
                for label in labels:
                    value=fold_counts[fold][label]+(counts[label] if fold==f else 0)
                    class_cost+=((value-target[label])/max(target[label],1))**2
            size_cost=sum(((fold_sizes[fold]+(len(grouped[group]) if fold==f else 0)-target_size)/max(target_size,1))**2 for fold in range(k))
            return (class_cost+0.2*size_cost,fold_sizes[f],f)
        f=min(range(k),key=cost); result[group]=f; fold_sizes[f]+=len(grouped[group])
        for label,n in counts.items(): fold_counts[f][label]+=n
    return np.array([result[r['group']] for r in rows])


def fit_ridge(x,y,alpha,labels):
    # Class-balanced sample weights; center X/Y so the intercept is not penalized.
    n=len(y); counts=np.bincount(y,minlength=len(labels)); w=(1/counts[y]).astype(np.float64)
    w*=n/w.sum(); mu=np.average(x,axis=0,weights=w); ym=np.average(np.eye(len(labels))[y],axis=0,weights=w)
    xc=(x-mu).astype(np.float64); yc=(np.eye(len(labels))[y]-ym).astype(np.float64)
    gram=xc@xc.T + alpha*np.diag(1/w)
    dual=np.linalg.solve(gram,yc)
    coef=xc.T@dual
    return {'mean':mu,'target_mean':ym,'coef':coef,'labels':labels}


def predict(model,x): return (x-model['mean'])@model['coef']+model['target_mean']


def macro_f1(y_true,y_pred,nclasses):
    vals=[]
    for c in range(nclasses):
        tp=np.sum((y_true==c)&(y_pred==c)); fp=np.sum((y_true!=c)&(y_pred==c)); fn=np.sum((y_true==c)&(y_pred!=c))
        vals.append(2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0)
    return float(np.mean(vals))


def class_similarity(train_y,train_x,x,labels):
    return np.column_stack([np.max(train_x[train_y==i]@x.T,axis=0) for i in range(len(labels))]).T


def calibration(scores,sim,y,groups,labels):
    order=np.argsort(-scores,axis=1,kind='stable'); top=scores[np.arange(len(y)),order[:,0]]
    second=scores[np.arange(len(y)),order[:,1]]; margin=top-second
    top_sim=sim[np.arange(len(y)),order[:,0]]
    thresholds=sorted(set(top.tolist())|{math.nextafter(float(max(top)),math.inf)})
    margins=sorted(set(margin.tolist())|{math.nextafter(float(max(margin)),math.inf)})
    simcuts=sorted(set(top_sim.tolist())|{math.nextafter(float(max(top_sim)),math.inf)})
    unknown=y<0; known=~unknown; truth=y.copy(); truth[unknown]=len(labels)
    candidates=[]
    for st,mg,ss in product(thresholds,margins,simcuts):
        accepted=(top>=st)&(margin>=mg)&(top_sim>=ss)
        pred=np.where(accepted,order[:,0],len(labels))
        cm=np.zeros((len(labels)+1,len(labels)+1),int)
        np.add.at(cm,(truth,pred),1)
        per=[]
        for c in range(len(labels)):
            tp=cm[c,c]; support=cm[c].sum(); predicted=cm[:,c].sum()
            per.append({'support':int(support),'answers':int(support-cm[c,-1]),'errors':int(support-cm[c,-1]-tp),'abstentions':int(cm[c,-1]),'precision':float(tp/predicted) if predicted else None,'recall':float(tp/support) if support else None,'coverage':float((support-cm[c,-1])/support) if support else 0,'f1':float(2*tp/(support+predicted)) if support+predicted else 0})
        fa=int(np.sum(accepted&unknown)); coverage=float(np.sum(accepted&known)/max(np.sum(known),1)); precision=float(np.sum((pred==y)&accepted&known)/max(np.sum(accepted&known),1)); mincov=min(p['coverage'] for p in per); minprec=min(p['precision'] or 0 for p in per)
        f1=sum(p['f1'] for p in per)/len(per); errors=sum(p['errors'] for p in per)
        candidates.append({'ridge_threshold':float(st),'margin_threshold':float(mg),'clip_similarity_threshold':float(ss),'confusion':cm.tolist(),'classes':{label:per[i] for i,label in enumerate(labels)},'unknown_false_accepts':fa,'known_coverage':coverage,'answered_precision':precision,'min_class_coverage':mincov,'min_class_precision':minprec,'macro_f1':f1,'wrong_known_answers':errors,'answered':int(np.sum(accepted)),'goal_pass':mincov>=.70 and minprec>=.95 and fa<=0})
    viable=[c for c in candidates if c['goal_pass']]
    pool=viable or candidates
    selected=max(pool,key=lambda c:(-c['unknown_false_accepts'],-c['wrong_known_answers'],c['min_class_coverage'],c['macro_f1'],c['known_coverage'],-c['ridge_threshold'],-c['margin_threshold'],-c['clip_similarity_threshold']))
    # Non-dominated precision/coverage/FAR frontier (the grid itself is retained in JSON).
    # Deduplicate configurations with identical objective values, then sweep
    # coverage levels. Keep a single best-macro-F1 representative per point.
    points={}
    for c in candidates:
        key=(c['known_coverage'],c['answered_precision'],c['unknown_false_accepts'])
        if key not in points or c['macro_f1']>points[key]['macro_f1']: points[key]=c
    frontier=[]; best_by_fp={}
    coverages=sorted({k[0] for k in points},reverse=True)
    for coverage in coverages:
        band=sorted(((k,c) for k,c in points.items() if k[0]==coverage),key=lambda item:(item[0][2],-item[0][1]))
        local={}
        for key,c in band:
            fp=c['unknown_false_accepts']; prec=c['answered_precision']
            higher=max((v for f,v in best_by_fp.items() if f<=fp),default=-1)
            same=max((v for f,v in local.items() if f<=fp),default=-1)
            if higher<prec and same<prec: frontier.append(c)
            local[fp]=max(local.get(fp,-1),prec)
        for fp,prec in local.items(): best_by_fp[fp]=max(best_by_fp.get(fp,-1),prec)
    return selected,frontier,len(candidates),order,top,second,margin,top_sim


def main():
    root=ROOT/'workspace-data/phase2/v2'; root.mkdir(parents=True,exist_ok=True)
    manifest=DATA/'vision-final/manifest.json'; image_dir=ROOT/'workspace-data/vision-final/images'; modelpath=ARTIFACTS/'vision.onnx'
    rows,_=inspect(manifest); train=[r for r in rows if r['partition']=='train']; val=[r for r in rows if r['partition']=='validation']; labels=sorted({r['label'] for r in train})
    key,fingerprint=cache_key(manifest,modelpath); cache=ROOT/f'workspace-data/phase2/diagnostics/embeddings-{key}.npz'
    if not cache.exists(): raise FileNotFoundError(f'Compatible V1 embedding cache not found: {cache}')
    loaded=np.load(cache,allow_pickle=False); x=loaded['train'].astype(np.float64); xv=loaded['validation'].astype(np.float64)
    if x.shape!=(len(train),512) or xv.shape!=(len(val),512): raise ValueError('Unexpected embedding shape')
    y=np.array([labels.index(r['label']) for r in train]); yv=np.array([labels.index(r['label']) if r['label'] else -1 for r in val]); folds=grouped_folds(train)
    cv=[]
    for alpha in ALPHAS:
        pred=np.full(len(y),-1,int)
        for fold in range(5):
            tr=folds!=fold; te=folds==fold
            if not np.any(te): continue
            fitted=fit_ridge(x[tr],y[tr],alpha,labels); pred[te]=np.argmax(predict(fitted,x[te]),axis=1)
        cv.append({'alpha':alpha,'group_folds':5,'macro_f1':macro_f1(y,pred,len(labels)),'accuracy':float(np.mean(pred==y)),'fold_groups':{str(k):sorted({r['group'] for i,r in enumerate(train) if folds[i]==k}) for k in range(5)}})
    alpha=max(cv,key=lambda r:(r['macro_f1'],r['accuracy'],-r['alpha']))['alpha']; fitted=fit_ridge(x,y,alpha,labels); sv=predict(fitted,xv)
    train_sim=np.column_stack([np.max(x[y==i]@xv.T,axis=0) for i in range(len(labels))])
    # Base metric and calibration only touch validation rows.
    selected,frontier,grid,order,top,second,margin,top_sim=calibration(sv,train_sim,yv,None,labels)
    raw_cm=np.zeros((len(labels)+1,len(labels)+1),int)
    raw_pred=np.argmax(sv,axis=1)
    for truth,pred in zip(yv,raw_pred): raw_cm[truth if truth>=0 else len(labels),pred]+=1
    per_image=[]
    for i,row in enumerate(val):
        per_image.append({'id':row['id'],'truth':row['label'],'group':row['group'],'ridge_top1':labels[int(order[i,0])],'ridge_score1':float(top[i]),'ridge_top2':labels[int(order[i,1])],'ridge_score2':float(second[i]),'ridge_margin':float(margin[i]),'top1_clip_similarity':float(top_sim[i]),'decision':labels[int(order[i,0])] if top[i]>=selected['ridge_threshold'] and margin[i]>=selected['margin_threshold'] and top_sim[i]>=selected['clip_similarity_threshold'] else 'abstain'})
    out={'protocol':'train-only group CV; final scoring on validation only; historic test not scored','manifest_sha256':digest(manifest),'model_sha256':digest(modelpath),'embedding_cache_sha256':digest(cache),'embedding_cache_key':fingerprint,'labels':labels,'train_count':len(train),'validation_count':len(val),'validation_unknowns':int(np.sum(yv<0)),'alpha_grid':list(ALPHAS),'cv':cv,'selected_alpha':alpha,'cv_group_folds':{str(k):sorted({r['group'] for i,r in enumerate(train) if folds[i]==k}) for k in range(5)},'validation_top1_accuracy':float(np.mean(np.argmax(sv[yv>=0],axis=1)==yv[yv>=0])),'validation_raw_confusion':raw_cm.tolist(),'selected':selected,'frontier_count':len(frontier),'frontier':frontier,'grid_size':grid,'per_image':per_image,'model':{'mean':fitted['mean'].tolist(),'target_mean':fitted['target_mean'].tolist(),'coef':fitted['coef'].tolist(),'labels':labels,'alpha':alpha}}
    (root/'ridge-results.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({'alpha_grid':out['alpha_grid'],'cv':[{k:r[k] for k in ('alpha','macro_f1','accuracy')} for r in cv],
                      'selected_alpha':alpha,'validation_top1_accuracy':out['validation_top1_accuracy'],
                      'selected':{k:selected[k] for k in ('ridge_threshold','margin_threshold','clip_similarity_threshold','known_coverage','min_class_coverage','answered_precision','unknown_false_accepts','macro_f1','goal_pass')},
                      'frontier_count':len(frontier),'grid_size':grid},indent=2))

if __name__=='__main__': main()
