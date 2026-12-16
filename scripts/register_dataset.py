"""Consolidate discovery records and the deliverable inventories."""
from collections import Counter
from pathlib import Path
from scripts.discover_images import D,read,save
from scripts.package_dataset import table

def register():
    index={}
    for name in ['legacy-leads','candidates','categories','geo','more','extra','tagged-leads','pool']:
        batch=read(D/(name+'.json'))
        for row in batch.values() if isinstance(batch,dict) else batch:
            index[row['id']]=row.copy()
    for row in read(Path('data/lot-4/manifest.json')):
        index[row['id']]=dict(row,status='historical')
    frozen=read(D/'review-freeze.json')
    for key,item in frozen.items():
        index[key.split('/')[-1]].update(status=item['status'],reason=item['reason'],final_label=item['label'] or 'unknown')
    for item in read(D/'split-duplicates.json'):
        index[item['id']].update(status='duplicate',reason=item['reason'])
    for name in ['manifest','reserve','experimental-manifest']:
        for item in read(D/(name+'.json')):
            index[item['id']].update(status=name,final_label=item['label'] or 'unknown',partition=item['partition'],group=item['group'])
    rows=list(index.values())
    save(D/'registry.json',rows)
    (D/'sources.csv').write_bytes(table(rows,['id','status','label','final_label','partition','group','title','author','license','source','direct_url','retrieved_at','reason','sha256']))
    stats=dict(records=len(rows),status=Counter(x['status'] for x in rows),new_review=Counter(x['status'] for x in frozen.values()),licenses=Counter(x['license'] for x in rows if x['status'] in ['manifest','reserve','experimental-manifest']))
    save(D/'collection-summary.json',stats)
    print(stats)
if __name__=='__main__':register()
