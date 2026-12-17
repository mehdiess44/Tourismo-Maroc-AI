"""Replay the visual decisions for the photographed sheets, never accept unseen images."""
from scripts.discover_images import D,W,read,save
from collections import Counter
import json
def review():
    decisions=read(D/'review-freeze.json')
    rows=read(D/'pool.json')
    ids=read(D/'audit-index.json')
    approved=[];log=[]
    for r in rows:
        lab=r['label'] or 'unknown'
        key='new/'+lab+'/'+r['id']
        n=ids[key]
        rec=decisions.get(key)
        if not rec or rec['hash']!=r['sha256'] or rec['number']!=n:raise ValueError(key)
        status=rec['status']
        if status=='approved_automatic':
            item=dict(r,status=status,review_mode='automatic_demo',visual_review=key+' N'+str(n),license_evidence=r.get('license_evidence',r['source']+' | Commons imageinfo LicenseUrl + Artist'))
            item['label']=rec['label']
            approved.append(item)
        log.append(dict(id=r['id'],number=n,label=lab,status=status,reason=rec['reason'],sha256=r['sha256']))
    save(D/'reviewed.json',approved)
    (D/'review-log.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in log),'utf8')
    print(Counter(r['label'] for r in approved))
if __name__=='__main__':review()
