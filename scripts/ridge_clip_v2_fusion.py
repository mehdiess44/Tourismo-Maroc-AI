"""Validation-only fixed-weight fusion of augmented Ridge and CLIP prototype scores."""
import json
from pathlib import Path
import numpy as np
from scripts.ridge_clip_v2 import calibration
from scripts.compare_vision import digest
from tourismo.store import ROOT

WEIGHTS=(0.25,0.5,0.75)

def main():
    root=ROOT/'workspace-data/phase2/v2';r=json.loads((root/'ridge-augment-results.json').read_text(encoding='utf-8'));cache=np.load(next(root.glob('augment-*.npz')),allow_pickle=False);base=np.load(next((ROOT/'workspace-data/phase2/diagnostics').glob('embeddings-*.npz')),allow_pickle=False);model=r['model'];labels=model['labels'];manifest=json.loads((ROOT/'data/vision-final/manifest.json').read_text(encoding='utf-8'));train=[q for q in manifest if q['partition']=='train'];clip_x=base['train'].astype('float64');clip_y=np.array([labels.index(q['label']) for q in train]);xv=base['validation'].astype('float64');rows=[q for q in manifest if q['partition']=='validation']; y=np.array([labels.index(q['label']) if q['label'] else -1 for q in rows]);ridge=(xv-np.asarray(model['mean']))@np.asarray(model['coef'])+np.asarray(model['target_mean']);clip=np.column_stack([np.max(clip_x[clip_y==i]@xv.T,axis=0) for i in range(len(labels))]);
    # Normalize each score family within each image, then blend fixed weights.
    rz=(ridge-ridge.mean(axis=1,keepdims=True))/(ridge.std(axis=1,keepdims=True)+1e-9);cz=(clip-clip.mean(axis=1,keepdims=True))/(clip.std(axis=1,keepdims=True)+1e-9);out={'protocol':'augmentation-trained Ridge; fit on train variants; fusion uses original CLIP train gallery; fusion weights and rejection calibrated only on validation','weights':{},'test_scored':False,'labels':labels,'clip_reference_labels':[q['label'] for q in train],'model':model}
    for weight in WEIGHTS:
        fused=weight*rz+(1-weight)*cz;selected,frontier,grid,order,top,second,margin,topsim=calibration(fused,clip,y,None,labels);raw=float(np.mean(np.argmax(fused[y>=0],axis=1)==y[y>=0]));per=[]
        for i,row in enumerate(rows):per.append({'id':row['id'],'truth':row['label'],'group':row['group'],'pred1':labels[int(order[i,0])],'score1':float(top[i]),'pred2':labels[int(order[i,1])],'score2':float(second[i]),'margin':float(margin[i]),'clip_similarity':float(topsim[i]),'decision':labels[int(order[i,0])] if top[i]>=selected['ridge_threshold'] and margin[i]>=selected['margin_threshold'] and topsim[i]>=selected['clip_similarity_threshold'] else 'abstain'})
        out['weights'][str(weight)]={'validation_top1_accuracy':raw,'selected':selected,'frontier_count':len(frontier),'grid_size':grid,'per_image':per}
    out['selected_weight']=max(WEIGHTS,key=lambda w:(out['weights'][str(w)]['selected']['goal_pass'],out['weights'][str(w)]['selected']['unknown_false_accepts']==0,-out['weights'][str(w)]['selected']['wrong_known_answers'],out['weights'][str(w)]['selected']['min_class_coverage'],out['weights'][str(w)]['selected']['macro_f1'],out['weights'][str(w)]['selected']['known_coverage']))
    (root/'ridge-fusion-results.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n',encoding='utf-8');s=out['weights'][str(out['selected_weight'])];print(json.dumps({'raw_top1':s['validation_top1_accuracy'],'selected_weight':out['selected_weight'],'selected':{k:s['selected'][k] for k in ('known_coverage','min_class_coverage','answered_precision','unknown_false_accepts','macro_f1','wrong_known_answers','goal_pass')},'frontier':s['frontier_count']},indent=2))

if __name__=='__main__':main()
