"""Aspect-preserving CLIP preprocessing experiment (train/validation only)."""
import hashlib,json,math
from pathlib import Path
import numpy as np
from scripts.compare_vision import digest,image,inspect,session
from scripts.diagnose_clip_validation import METHODS
from scripts.ridge_clip_v2 import ALPHAS,fit_ridge,grouped_folds,macro_f1,calibration,predict
from tourismo.store import ARTIFACTS,DATA,ROOT
from tourismo.vision import preprocess

def main():
    manifest=DATA/'vision-final/manifest.json'; images=ROOT/'workspace-data/vision-final/images'; model=ARTIFACTS/'vision.onnx'; out=ROOT/'workspace-data/phase2/v2';rows,_=inspect(manifest);train=[r for r in rows if r['partition']=='train'];val=[r for r in rows if r['partition']=='validation'];labels=sorted({r['label'] for r in train});y=np.array([labels.index(r['label']) for r in train]);yv=np.array([labels.index(r['label']) if r['label'] else -1 for r in val]);cfg={'size':224,'mean':[.48145466,.4578275,.40821073],'std':[.26862954,.26130258,.27577711],'preprocess_mode':'contain'}
    key=hashlib.sha256(json.dumps({'manifest':digest(manifest),'model':digest(model),'preprocess':cfg,'script':digest(Path(__file__))},sort_keys=True).encode()).hexdigest();cache=out/f'contain-{key}.npz';rt=session(model)
    if cache.exists(): data=np.load(cache,allow_pickle=False);x=data['train'];xv=data['validation'];times=data['validation_ms']
    else:
        def embed(rows):
            vectors=[];elapsed=[]
            from time import perf_counter
            for row in rows:
                pic=image(images,row);t=perf_counter();vec=rt.run(['image_embeds'],{rt.get_inputs()[0].name:preprocess(pic,cfg)})[0].ravel();norm=np.linalg.norm(vec)
                if not np.isfinite(norm) or norm<=0:raise ValueError(row['id'])
                vectors.append(vec/norm);elapsed.append(1000*(perf_counter()-t))
            return np.stack(vectors).astype('float32'),np.asarray(elapsed)
        x,_=embed(train);xv,times=embed(val);np.savez_compressed(cache,train=x,validation=xv,validation_ms=times)
    folds=grouped_folds(train);cv=[]
    for alpha in ALPHAS:
        pred=np.full(len(y),-1,int)
        for fold in range(5):
            tr=folds!=fold;te=folds==fold
            if te.any():pred[te]=np.argmax(predict(fit_ridge(x[tr].astype('float64'),y[tr],alpha,labels),x[te].astype('float64')),axis=1)
        cv.append({'alpha':alpha,'macro_f1':macro_f1(y,pred,len(labels)),'accuracy':float(np.mean(y==pred))})
    alpha=max(cv,key=lambda z:(z['macro_f1'],z['accuracy'],-z['alpha']))['alpha'];fitted=fit_ridge(x.astype('float64'),y,alpha,labels);scores=predict(fitted,xv.astype('float64'));sim=np.column_stack([np.max(x[y==i].astype('float64')@xv.astype('float64').T,axis=0) for i in range(len(labels))]);selected,frontier,grid,order,top,second,margin,topsim=calibration(scores,sim,yv,None,labels);raw=float(np.mean(np.argmax(scores[yv>=0],axis=1)==yv[yv>=0]));rawcm=np.zeros((9,9),int)
    for truth,pred in zip(yv,np.argmax(scores,axis=1)):rawcm[truth if truth>=0 else 8,pred]+=1
    per=[]
    for i,row in enumerate(val):per.append({'id':row['id'],'truth':row['label'],'group':row['group'],'ridge_top1':labels[int(order[i,0])],'ridge_score1':float(top[i]),'ridge_top2':labels[int(order[i,1])],'ridge_score2':float(second[i]),'ridge_margin':float(margin[i]),'top1_clip_similarity':float(topsim[i]),'decision':labels[int(order[i,0])] if top[i]>=selected['ridge_threshold'] and margin[i]>=selected['margin_threshold'] and topsim[i]>=selected['clip_similarity_threshold'] else 'abstain'})
    result={'preprocess_mode':'contain','preprocess':cfg,'labels':labels,'train_count':len(train),'validation_count':len(val),'validation_unknowns':int(np.sum(yv<0)),'cv':cv,'selected_alpha':alpha,'validation_top1_accuracy':raw,'validation_raw_confusion':rawcm.tolist(),'selected':selected,'frontier_count':len(frontier),'frontier':frontier,'grid_size':grid,'validation_latency_median_ms':float(np.median(times)),'validation_latency_p95_ms':float(np.percentile(times,95)),'cache_sha256':digest(cache),'per_image':per,'model':{'mean':fitted['mean'].tolist(),'target_mean':fitted['target_mean'].tolist(),'coef':fitted['coef'].tolist(),'labels':labels,'alpha':alpha}}
    (out/'ridge-contain-results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8');print(json.dumps({'cv':cv,'alpha':alpha,'raw_top1':raw,'selected':{k:selected[k] for k in ('known_coverage','min_class_coverage','answered_precision','unknown_false_accepts','macro_f1','goal_pass')},'latency_median_p95':[result['validation_latency_median_ms'],result['validation_latency_p95_ms']]},indent=2))

if __name__=='__main__':main()
