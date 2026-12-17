"""Compare recorded validation decisions with FastAPI's actual candidate runtime."""
import argparse, csv, json, os
from math import ceil
from pathlib import Path
from statistics import median
from time import perf_counter

from scripts.compare_vision import inspect
from tourismo.store import DATA, ROOT
from tourismo.api import app
from tourismo.vision import load_model
from fastapi.testclient import TestClient


def main():
    p=argparse.ArgumentParser(); p.add_argument('--manifest',type=Path,default=DATA/'vision-final/manifest.json'); p.add_argument('--images',type=Path,default=ROOT/'workspace-data/vision-final/images'); p.add_argument('--candidate',type=Path,default=ROOT/'configs/vision-meknes-candidate.json'); p.add_argument('--diagnostics',type=Path,default=ROOT/'workspace-data/phase2/diagnostics/per-image.csv'); p.add_argument('--method',choices=['top2','ridge','fusion'],default='top2'); a=p.parse_args()
    if a.method=='ridge':
        ridge=json.loads((ROOT/'workspace-data/phase2/v2/ridge-results.json').read_text(encoding='utf-8'))
        expected={r['id']:r for r in ridge['per_image']}
    elif a.method=='fusion':
        fused=json.loads((ROOT/'workspace-data/phase2/v2/ridge-fusion-results.json').read_text(encoding='utf-8'))
        expected={r['id']:r for r in fused['weights'][str(fused['selected_weight'])]['per_image']}
    else:
        with a.diagnostics.open(encoding='utf-8-sig',newline='') as f: expected={r['id']:r for r in csv.DictReader(f) if r['method']=='top2'}
    rows,_=inspect(a.manifest); val=[r for r in rows if r['partition']=='validation']
    os.environ['TOURISMO_VISION_CANDIDATE']=str(a.candidate.resolve()); load_model.cache_clear()
    client=TestClient(app)
    if val:
        first=a.images/(val[0]['id']+'.jpg')
        client.post('/recognitions',data={'kind':'monument'},files={'photo':(first.name,first.read_bytes(),'image/jpeg')})
    mismatch=[]
    timings=[]
    try:
        for row in val:
            photo=a.images/(row['id']+'.jpg')
            tic=perf_counter(); response=client.post('/recognitions',data={'kind':'monument'},files={'photo':(photo.name,photo.read_bytes(),'image/jpeg')}); elapsed=1000*(perf_counter()-tic)
            timings.append(elapsed)
            if response.status_code!=200: mismatch.append({'id':row['id'],'http_status':response.status_code}); continue
            result=response.json(); got=result['candidates'][0]['id'] if result['status']=='candidate' else 'abstain'
            if result['status'] not in {'candidate','uncertain'}: mismatch.append({'id':row['id'],'status':result['status']})
            if got!=expected[row['id']]['decision']: mismatch.append({'id':row['id'],'expected':expected[row['id']]['decision'],'got':got,'status':result['status']})
            if len(result.get('candidates',[]))>1: mismatch.append({'id':row['id'],'reason':'multiple candidates'})
    finally:
        os.environ.pop('TOURISMO_VISION_CANDIDATE',None); load_model.cache_clear()
    ordered=sorted(timings); summary={'candidate':a.method,'validation_images':len(val),'checked_rows':len(expected),'mismatches':len(mismatch),'examples':mismatch[:5],'http_latency_median_ms':median(ordered) if ordered else None,'http_latency_p95_ms':ordered[ceil(.95*len(ordered))-1] if ordered else None,'warmup_requests_excluded':1}
    summary_path=ROOT/f'workspace-data/phase2/v2/http-{a.method}.json'; summary_path.parent.mkdir(parents=True,exist_ok=True); summary_path.write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    print(summary)
    if mismatch: raise SystemExit(1)

if __name__=='__main__': main()
