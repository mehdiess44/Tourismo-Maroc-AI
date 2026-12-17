"""Conditional train-only augmentation experiment for CLIP embedding Ridge."""
import hashlib,json
from pathlib import Path
import numpy as np
from PIL import Image, ImageEnhance
import onnxruntime

from scripts.compare_vision import digest,image,session
from scripts.ridge_clip_v2 import ALPHAS,SEED,calibration,fit_ridge,grouped_folds,macro_f1,predict
from scripts.diagnose_clip_validation import cache_key, read_vectors
from tourismo.store import ARTIFACTS,DATA,ROOT
from tourismo.vision import preprocess

VARIANTS=('brightness_090','contrast_110','rotate_3deg','crop_6pct')

def augment(im,kind):
    if kind=='brightness_090': return ImageEnhance.Brightness(im).enhance(.9)
    if kind=='contrast_110': return ImageEnhance.Contrast(im).enhance(1.1)
    if kind=='rotate_3deg': return im.rotate(3,resample=Image.Resampling.BICUBIC,fillcolor=(123,117,104))
    w,h=im.size; cropped=im.crop((round(.03*w),round(.03*h),round(.97*w),round(.97*h)))
    return cropped.resize((w,h),Image.Resampling.BICUBIC)

def main():
    root=ROOT/'workspace-data/phase2/v2'; manifest=DATA/'vision-final/manifest.json'; images=ROOT/'workspace-data/vision-final/images'; model=ARTIFACTS/'vision.onnx'
    rows=json.loads(manifest.read_text(encoding='utf-8')); train=[r for r in rows if r['partition']=='train']; val=[r for r in rows if r['partition']=='validation']; labels=sorted({r['label'] for r in train}); y=np.array([labels.index(r['label']) for r in train]); yv=np.array([labels.index(r['label']) if r['label'] else -1 for r in val])
    key,_=cache_key(manifest,model); original_vectors,validation=read_vectors(ROOT/f'workspace-data/phase2/diagnostics/embeddings-{key}.npz',train,val); cfg={'size':224,'mean':[.48145466,.4578275,.40821073],'std':[.26862954,.26130258,.27577711]}; rt=session(model)
    aug_key=hashlib.sha256(json.dumps({'parent':key,'variants':VARIANTS,'code':digest(Path(__file__))},sort_keys=True).encode()).hexdigest(); cache=root/f'augment-{aug_key}.npz'
    if cache.exists(): data=np.load(cache,allow_pickle=False); augment_vecs=data['train']; xval=data['validation']; aug_groups=data['groups']; aug_y=data['y']
    else:
        vectors=[]; groups=[]; labels_aug=[]
        for row in train:
            original=image(images,row)
            for kind in VARIANTS:
                vec=rt.run(['image_embeds'],{rt.get_inputs()[0].name:preprocess(augment(original,kind),cfg)})[0].ravel(); norm=np.linalg.norm(vec)
                if not np.isfinite(norm) or norm<=0: raise ValueError(f'Invalid augmented embedding {row["id"]} {kind}')
                vectors.append(vec/norm); groups.append(row['group']); labels_aug.append(labels.index(row['label']))
        augment_vecs=np.stack(vectors).astype('float32'); aug_groups=np.array(groups); aug_y=np.array(labels_aug)
        xval=validation; np.savez_compressed(cache,train=augment_vecs,groups=aug_groups,y=aug_y,validation=xval)
    # Keep original examples and all four deterministic views in training.
    xa=np.concatenate([original_vectors,augment_vecs]).astype('float32')
    groups=np.concatenate([[row['group'] for row in train],aug_groups])
    y_aug=np.concatenate([y,aug_y])
    fake_rows=[{'group':str(g),'label':labels[int(t)]} for g,t in zip(groups,y_aug)]; folds=grouped_folds(fake_rows); cv=[]
    for alpha in ALPHAS:
        pred=np.full(len(y_aug),-1,int)
        for fold in range(5):
            tr=folds!=fold;te=folds==fold
            if te.any(): pred[te]=np.argmax(predict(fit_ridge(xa[tr].astype('float64'),y_aug[tr],alpha,labels),xa[te].astype('float64')),axis=1)
        cv.append({'alpha':alpha,'macro_f1':macro_f1(y_aug,pred,len(labels)),'accuracy':float(np.mean(pred==y_aug))})
    alpha=max(cv,key=lambda z:(z['macro_f1'],z['accuracy'],-z['alpha']))['alpha']; xf=fit_ridge(xa.astype('float64'),y_aug,alpha,labels); scores=predict(xf,xval.astype('float64'))
    sim=np.column_stack([np.max(xa[y_aug==i].astype('float64')@xval.astype('float64').T,axis=0) for i in range(len(labels))]); selected,frontier,grid,order,top,second,gap,top_sim=calibration(scores,sim,yv,None,labels)
    raw=float(np.mean(np.argmax(scores[yv>=0],axis=1)==yv[yv>=0]))
    out={'variants':VARIANTS,'images_train':len(train),'augmented_train':len(xa),'originals_included':True,'groups':len(set(groups)),'cv':cv,'alpha':alpha,'validation_top1_accuracy':raw,'selected':selected,'frontier_count':len(frontier),'grid_size':grid,'cache_sha256':digest(cache),'parent_embedding_key':key,'model':{'mean':xf['mean'].tolist(),'target_mean':xf['target_mean'].tolist(),'coef':xf['coef'].tolist(),'labels':labels,'alpha':alpha}}
    (root/'ridge-augment-results.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({'cv':cv,'alpha':alpha,'raw_validation_top1':raw,'selected':{k:selected[k] for k in ('known_coverage','min_class_coverage','answered_precision','unknown_false_accepts','macro_f1','goal_pass')},'frontier':len(frontier),'cache':cache.name},indent=2))

if __name__=='__main__':main()
