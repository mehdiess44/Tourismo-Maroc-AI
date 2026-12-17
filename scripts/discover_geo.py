from scripts.discover_images import *
def geo():
    out=D/'geo.json'
    rows={}
    points=read(Path('data/network.json'))['places']
    for name in ['qara','agdal','bab-el-khemis','dar-jamai','bou-inania','heri-es-souani']:
        coords=points[name]['position']
        try:
            data=api(generator='geosearch',ggscoord='|'.join(map(str,coords)),ggsradius=220 if name in ['agdal','heri-es-souani'] else 100,ggsnamespace=6,ggslimit=50,prop='imageinfo',iiprop='url|extmetadata|size|mime|sha1',iiextmetadatafilter='Artist|LicenseUrl|LicenseShortName|ImageDescription|DateTimeOriginal')
            for p in data.get('query',{}).get('pages',[]):
                if 'imageinfo' in p:
                    r=parse(p,name,'geo '+str(coords));rows.setdefault(r['id'],r)
            save(out,list(rows.values()));print(name,len(rows),flush=True)
        except Exception as e:print(str(e)[:90])
if __name__=='__main__':geo()
