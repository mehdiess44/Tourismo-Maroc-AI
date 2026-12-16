"""Follow additional synonyms. Recheck metadata by page ID."""
from scripts.discover_images import *
from scripts.download_images import fetch
def more():
    labels={'qara':['"سجن قارا"','"Kara" "Meknès"','"Habs" "Meknes"','"prison" "Meknès"','"Kara" "Meknes"','"Qara" "Meknès"','"Souterrain" Meknes','"حبس قارا"','"Prison" "Meknès" Morocco'],'bab-el-khemis':['"باب الخميس" "مكناس"','"Khemis" "Meknès"','"Khmisse" Meknes','"Kemis" Meknes','"Khmis" Meknes','"Khemis" "Meknès" gate'],'agdal':['"Souani" "Meknès" bassin','"Sahrīj" Meknes','"Swani" Meknes','"صهريج السواني"','"lake" Meknes','"Bassin" "Meknès"'],'dar-jamai':['"متحف دار الجامعي"','"Dar Jamaï" "Meknès"','"Musée" "Meknès" Jamai']}
    more=D/'more.json'
    out=D/'complement.json'
    rows=read(more,[])
    taken={r['id'] for f in ['downloaded','complement','../lot-4/manifest'] for r in read(D/(f+'.json'),[])}
    ids={r['id'] for r in rows}
    for r in read(D/'geo.json'):
        if r['label'] in ('agdal','bab-el-khemis') and r['id'] not in taken|ids:
            rows.append(r);ids.add(r['id'])
    def download():
        result=read(out,[])
        for r in rows:
            if r['id'] in taken or r['status']!='metadata_verified':continue
            taken.add(r['id'])
            try:
                result.append(fetch(r));save(out,result);print(r['id'],r['title'][:50],flush=True)
            except Exception as e: print(str(e)[:60])
    download()
    for i in range(9):
        for label,qs in labels.items():
            if i>=len(qs):continue
            q=qs[i]
            try:
                res=api(list='search',srnamespace=6,srsearch=q,srlimit=50)
                keys=[str(p['pageid']) for p in res['query']['search'] if 'commons-'+str(p['pageid']) not in taken|ids]
                print(q,len(keys),flush=True)
                if not keys:continue
                data=api(pageids='|'.join(keys),prop='imageinfo',iiprop='url|extmetadata|size|mime|sha1',iiextmetadatafilter='Artist|LicenseUrl|LicenseShortName|ImageDescription|DateTimeOriginal')
                for p in data['query']['pages']:
                    if p.get('imageinfo'):
                        r=parse(p,label,q);rows.append(r);ids.add(r['id'])
                save(more,rows);download()
            except Exception as e:print(str(e)[:100])
    save(more,rows)
if __name__=='__main__':more()
