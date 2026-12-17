"""Use Commons category membership to find photographs absent from the search index."""
from scripts.discover_images import api, read, save, D, parse
from collections import Counter


def paginate(**params):
    cursor = {}
    while True:
        response = api(**params, **cursor)
        yield from response.get('query', {}).get('pages', [])
        cursor = response.get('continue')
        if not cursor:
            break


def inspect():
    rows = read(D/'candidates.json')
    pages = [row['id'].split('-')[-1] for label in dict.fromkeys(r['label'] for r in rows)
             for row in [r for r in rows if r['label'] == label][:5]]
    cats = Counter()
    for page in paginate(pageids='|'.join(pages), prop='categories', clshow='!hidden', cllimit='max'):
        cats.update(c['title'] for c in page.get('categories', []))
    print(cats)
def collect():
    rows={r['id']:r for r in read(D/'categories.json',[])}
    groups={'qara':'Qara Prison','agdal':'Agdal Basin','dar-jamai':'Dar Jamai, Meknes|Zellij in Dar Jamai, Meknes','bab-el-khemis':'Bab El Khemis, Meknes','heri-es-souani':'Heri es-Souani','unknown':'Bab Agnaou|Menara Gardens|Volubilis|Chefchaouen|Bab Oudaia|Bou Inania Madrasa, Fez|Cats in Morocco|Medina of Fez|Hassan Tower|Koutoubia Mosque|Majorelle Garden','bou-inania':'Bou Inania Madrasa, Meknes','moulay-ismail':'Mausoleum of Moulay Ismail','bab-mansour':'Bab Mansour in Meknes'}
    for label,names in groups.items():
        for name in names.split('|'):
            try:
                n=0
                for page in paginate(generator='categorymembers',gcmtitle='Category:'+name,gcmtype='file',gcmlimit=12 if label=='unknown' else 50,prop='imageinfo',iiprop='url|extmetadata|size|mime|sha1',iiextmetadatafilter='Artist|LicenseUrl|LicenseShortName|ImageDescription|DateTimeOriginal'):
                    if page.get('imageinfo'):
                        r=parse(page,label,'Category:'+name); rows[r['id']]=r;n+=1
                    if n>=(12 if label=='unknown' else 150):break
                print(name,n,flush=True);save(D/'categories.json',list(rows.values()))
            except Exception as e: print(str(e)[:130])
if __name__=='__main__':collect()
