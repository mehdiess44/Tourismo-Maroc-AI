"""Check the frozen strict and experimental sets against the shipped verifier."""
from scripts.discover_images import D,W,read,save
from scripts.build_dataset import digest,source_key,signature,author_groups
from scripts.compare_vision import inspect
from pathlib import Path
from collections import Counter
def check(ok,description):
    if not ok:raise ValueError(description)
def validate():
    strict=read(D/'manifest.json');exp=read(D/'experimental-manifest.json')
    reserve=read(D/'reserve.json'); allrows=strict+exp+reserve
    old=read(Path('data/lot-4/manifest.json'))+read(Path('data/pilot-manifest.json'))
    groups=author_groups(old+allrows)
    locked={groups[r['group']] for r in old}
    parts={};signs=[]
    check(digest(D/'manifest.json')==(D/'manifest.sha256').read_text().split()[0],'manifest')
    if strict:inspect(D/'manifest.json')
    for k in ['id','sha256','source']:
        check(len(set(r[k] for r in allrows))==len(allrows),k)
    review={r['id']:r for r in read(D/'reviewed.json')}
    for r in allrows:
        f=W/'images'/(r['id']+'.jpg')
        check(digest(f)==r['sha256'],str(f))
        s=signature(f);check(all((s^v).bit_count()>5 for v in signs),'dHash');signs.append(s)
        check(r['license'] and r['author'] and r['status']=='approved',r['id'])
        if r['review_mode']=='automatic_demo':
            check(r['id'] in review and r['license_evidence'] and review[r['id']]['sha256']==r['sha256'],'review')
        else:check(any(v['sha256']==r['sha256'] for v in old),'historical')
        if r['partition']:
            g=groups[r['group']]
            check(parts.setdefault(g,r['partition'])==r['partition'],'group leakage')
            if r['partition']=='test':check(g not in locked and all(r['sha256']!=v['sha256'] and source_key(r['source'])!=source_key(v['source']) for v in old),'test leakage')
    counts=Counter(r['label'] or 'unknown' for r in strict)
    ready=len(counts)==9 and counts['unknown']>=40
    verdict='PARTIAL_DATASET'
    if ready:
        verdict='READY_FOR_PHASE_2' if all(r['groups']>=10 and r['strict']>=30 for r in read(D/'split-report.json')) else 'READY_FOR_PHASE_2_WITH_GAPS'
    result=dict(verdict=verdict,strict=len(strict),classes=counts,experimental=len(exp),reserve=len(reserve),checked=len(allrows),sha256=digest(D/'manifest.json'))
    save(D/'validation-report.json',result);print(result)
if __name__=='__main__':validate()
