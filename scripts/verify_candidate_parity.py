"""Compare recorded validation decisions with FastAPI's actual candidate runtime."""
import argparse, csv, os
from pathlib import Path

from scripts.compare_vision import inspect
from tourismo.store import DATA, ROOT
from tourismo.api import app
from tourismo.vision import load_model
from fastapi.testclient import TestClient


def main():
    p=argparse.ArgumentParser(); p.add_argument('--manifest',type=Path,default=DATA/'vision-final/manifest.json'); p.add_argument('--images',type=Path,default=ROOT/'workspace-data/vision-final/images'); p.add_argument('--candidate',type=Path,default=ROOT/'configs/vision-meknes-candidate.json'); p.add_argument('--diagnostics',type=Path,default=ROOT/'workspace-data/phase2/diagnostics/per-image.csv'); a=p.parse_args()
    with a.diagnostics.open(encoding='utf-8-sig',newline='') as f: expected={r['id']:r for r in csv.DictReader(f) if r['method']=='top2'}
    rows,_=inspect(a.manifest); val=[r for r in rows if r['partition']=='validation']
    os.environ['TOURISMO_VISION_CANDIDATE']=str(a.candidate.resolve()); load_model.cache_clear()
    client=TestClient(app)
    mismatch=[]
    try:
        for row in val:
            photo=a.images/(row['id']+'.jpg')
            response=client.post('/recognitions',data={'kind':'monument'},files={'photo':(photo.name,photo.read_bytes(),'image/jpeg')})
            if response.status_code!=200: mismatch.append({'id':row['id'],'http_status':response.status_code}); continue
            result=response.json(); got=result['candidates'][0]['id'] if result['status']=='candidate' else 'abstain'
            if result['status'] not in {'candidate','uncertain'}: mismatch.append({'id':row['id'],'status':result['status']})
            if got!=expected[row['id']]['decision']: mismatch.append({'id':row['id'],'expected':expected[row['id']]['decision'],'got':got,'status':result['status']})
            if len(result.get('candidates',[]))>1: mismatch.append({'id':row['id'],'reason':'multiple candidates'})
    finally:
        os.environ.pop('TOURISMO_VISION_CANDIDATE',None); load_model.cache_clear()
    print({'validation_images':len(val),'checked_top2_rows':len(expected),'mismatches':len(mismatch),'examples':mismatch[:5]})
    if mismatch: raise SystemExit(1)

if __name__=='__main__': main()
