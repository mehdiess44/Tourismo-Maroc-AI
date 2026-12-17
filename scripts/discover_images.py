"""Discover reusable Commons photographs. Run as module from project root."""
from pathlib import Path
import requests, time, re, json, html, hashlib, sys, datetime
D=Path('data/vision-final')
W=Path('workspace-data/vision-final')
for f in [D,W/'images',W/'originals',W/'cache']:f.mkdir(parents=True,exist_ok=True)
http=requests.Session()
http.headers['User-Agent']='MeknesDataset/1.0 (https://github.com/mehdiess44/Tourismo-Maroc-AI)'
def save(p,data):
    t=p.with_suffix('.tmp')
    t.write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')
    t.replace(p)
def read(p,default=None):
    return json.loads(p.read_text('utf8')) if p.exists() else default
def api(**kw):
    key=hashlib.sha256(json.dumps(kw,sort_keys=True).encode()).hexdigest()
    p=W/'cache'/(key+'.json')
    if p.exists():return read(p)
    for i in range(4):
        try:
            time.sleep(.65)
            r=http.get('https://commons.wikimedia.org/w/api.php',params=dict(action='query',format='json',formatversion=2,**kw),timeout=30)
            if r.status_code==429:time.sleep(int(r.headers.get('Retry-After',30)));continue
            r.raise_for_status()
            j=r.json()
            if 'error' in j:raise ValueError(j['error'])
            save(p,j);return j
        except Exception as e:print(str(e)[:140],flush=True);time.sleep(2**i)
    raise RuntimeError(str(kw)[:100])
queries={
'qara':['"Qara" Meknes','"Kara" Meknes','"prison" Meknes','سجن قارا','"Cara" Meknes'],
'dar-jamai':['"Jamai" Meknes','"Jamaï" Meknes','"جامعي" مكناس'],
'bab-el-khemis':['Khemis Meknes','Khmiss Meknes','الخميس مكناس'],
'agdal':['Agdal Meknes','Sahrij Meknes','bassin Meknes','reservoir Meknes'],
'bou-inania':['Inania Meknes','Bouanania Meknes','Medersa Meknes'],
'moulay-ismail':['Mausoleum Moulay Ismail Meknes','Mausolée Meknes'],
'heri-es-souani':['Heri Meknes','Granaries Meknes'],
'bab-mansour':['Bab Mansour Meknes'],
'unknown':['Bab Bou Jeloud Fez','Bou Inania Fez','Menara Marrakech','Volubilis arches','Rabat medina street','Moroccan oranges market','Chefchaouen cat','Bab Oudaia Rabat']}
def clean(v):return ' '.join(html.unescape(re.sub('<[^>]+>',' ',v)).split())
def parse(page,label,q):
    v=page['imageinfo'][0];m=v['extmetadata']
    get=lambda k:clean(m.get(k,{}).get('value',''))
    author=get('Artist')
    lic=get('LicenseUrl').replace('http:','https:')
    ok=bool(author and len(author)<240 and re.match(r'https://creativecommons.org/(licenses/by(-sa)?/|publicdomain/zero/)',lic) and v['mime']=='image/jpeg')
    return dict(id='commons-'+str(page['pageid']),label=None if label=='unknown' else label,kind='monument',title=page['title'],author=author,license=lic,license_name=get('LicenseShortName'),source=v['descriptionurl'],direct_url=v['url'],original_sha1=v['sha1'],size=v['size'],description=get('ImageDescription')[:650],date=get('DateTimeOriginal'),query=q,status='metadata_verified' if ok else 'quarantine',retrieved_at=str(datetime.date.today()))
def discover():
    out=D/'candidates.json'
    rows={r['id']:r for r in read(out,[])}
    for k in range(8):
        for label,qs in queries.items():
            if k>=len(qs):continue
            q=qs[k]
            try:
                data=api(generator='search',gsrnamespace=6,gsrsearch=q+' filetype:bitmap',gsrlimit=50 if label!='unknown' else 12,prop='imageinfo',iiprop='url|extmetadata|size|mime|sha1',iiextmetadatafilter='Artist|LicenseUrl|LicenseShortName|ImageDescription|DateTimeOriginal')
                pages=data.get('query',{}).get('pages',[])
                for page in pages:
                    if page.get('imageinfo'):
                        r=parse(page,label,q);rows.setdefault(r['id'],r)
                save(out,list(rows.values()))
                print(label,q,len(pages),sum(r['status']=='metadata_verified' and (r['label'] or 'unknown')==label for r in rows.values()),flush=True)
            except Exception as e:print(repr(e)[:130],flush=True)
if __name__=='__main__':discover()
