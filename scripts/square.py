from scripts.discover_images import *
from scripts.download_images import fetch
def run():
    have={r['id'] for r in read(D/'pool.json')+read(Path('data/lot-4/manifest.json'))}
    photos=read(D/'square.json',[])
    have.update(r['id'] for r in photos)
    queries=['Khayyatin','Khayatin','Koubbat Meknes','Koubba Meknès','Koubat Meknes','Ambassadors Meknes','Meknes silos','سجن قارة','حبس قارة','Kara Meknès prison','Prisonniers Meknes','Meknes subterranean','Meknes ventilations','Meknes vaults','Kara Mequinez','Kara Meknàs','Meknes granaries underground','الخياطين مكناس']
    for q in queries:
        try:
            data=api(generator='search',gsrnamespace=6,gsrsearch=q+' filetype:bitmap',gsrlimit=32,prop='imageinfo',iiprop='url|extmetadata|size|mime|sha1',iiextmetadatafilter='Artist|LicenseUrl|LicenseShortName|ImageDescription|DateTimeOriginal')
            for p in data.get('query',{}).get('pages',[]):
                if not p.get('imageinfo'):continue
                r=parse(p,'qara',q)
                if r['id'] in have or r['status']!='metadata_verified':continue
                if not re.search('mekn|mequ|مكناس|قارة|qara',r['title']+r['description'],re.I):continue
                have.add(r['id'])
                try:
                    photos.append(fetch(r));save(D/'square.json',photos)
                    print(len(photos),r['title'][:70],flush=True)
                except Exception as e:print(str(e)[:90])
            print(q,'done',flush=True)
        except Exception as e:print(str(e)[:70])
if __name__=='__main__':run()
