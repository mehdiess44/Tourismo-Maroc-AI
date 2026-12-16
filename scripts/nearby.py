from scripts.discover_categories import paginate
from scripts.discover_images import *
from scripts.download_images import fetch
def run():
    rows=read(D/'square.json')
    seen={r['id'] for r in rows+read(D/'pool.json')+read(Path('data/lot-4/manifest.json'))}
    for name in ('Qubba al-Khayyatin','Koubat Al Khayatine','Place Lalla Aouda','Bab er-Rih, Meknes','Kasbah of Moulay Ismail'):
        for p in paginate(generator='categorymembers',gcmtitle='Category:'+name,gcmtype='file',gcmlimit=50,prop='imageinfo',iiprop='url|extmetadata|size|mime|sha1',iiextmetadatafilter='Artist|LicenseUrl|LicenseShortName|ImageDescription|DateTimeOriginal'):
            if not p.get('imageinfo'):continue
            r=parse(p,'qara','Category:'+name)
            if r['id'] in seen or r['status']!='metadata_verified':continue
            seen.add(r['id'])
            if not re.search('Qubba|khay|khayatin|prison|qara|kara|square|place|sil[o]|قارا|الخياطين',name[:5]+r['title']+r['description'],re.I):continue
            try:
                rows.append(fetch(r));save(D/'square.json',rows);print(len(rows),r['title'][:60])
            except Exception as e:print(str(e)[:60])
if __name__=='__main__':run()
