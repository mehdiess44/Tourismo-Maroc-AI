"""Check explicit photo-page licence before retrieving a Flickr asset."""
from scripts.discover_images import *
from scripts.download_images import sha
from PIL import Image,ImageOps
import io,collections
out=D/'flickr.json'
def run(name='flickr',rows=None):
    out=D/(name+'.json')
    results=read(out,[])
    errors=read(D/'flickr-errors.json',{})
    done={r['id'] for r in results}
    counts=collections.Counter(r['label'] for r in results)
    for r in rows if rows is not None else read(D/'extra.json'):
        k=r['id'];lab=r['label']
        if k in done or k in errors or counts[lab]>=({'bab-mansour':10,'moulay-ismail':0,'bou-inania':5}.get(lab,32)):continue
        if not (r['status']=='discovered' and re.fullmatch(r'https://www.flickr.com/photos/[^/]+/\d+/?',r['source']) and r['direct_url'].startswith('https://live.staticflickr.com/')):continue
        try:
            time.sleep(1.3)
            v=http.get(r['source'],timeout=15)
            if v.status_code==429:break
            v.raise_for_status()
            if not re.search(r'"license"\s*:\s*"'+re.escape(r['license'].rstrip('/'))+r'/?"',v.text):raise ValueError('licence non confirmée')
            if r['source'].split('/')[-1] not in r['direct_url']:raise ValueError('photo ID')
            path=W/'originals'/(k+'.jpg')
            if not path.exists():
                a=http.get(r['direct_url'],timeout=20,allow_redirects=False)
                if a.status_code==429:break
                a.raise_for_status()
                if not a.content.startswith(b'\xff\xd8'):raise ValueError('not JPEG')
                path.write_bytes(a.content)
            b=path.read_bytes()
            im=Image.open(io.BytesIO(b));w,h=im.size
            im=ImageOps.exif_transpose(im).convert('RGB')
            im.thumbnail((2048,2048),Image.Resampling.LANCZOS)
            dst=W/'images'/path.name
            im.save(dst,quality=92,optimize=True)
            results.append(dict(r,group='author-'+sha(r['author'].casefold().strip().encode())[:16],original_sha256=sha(b),sha256=sha(dst.read_bytes()),original_width=w,original_height=h,prepared_width=im.width,prepared_height=im.height,transformations='EXIF transpose; RGB; fit within 2048; strip metadata; JPEG Q92',status='downloaded',license_evidence=r['source']+' JSON-LD license'))
            counts[lab]+=1;save(out,results);print(len(results),lab,r['title'][:60],flush=True)
        except Exception as e:
            errors[k]=str(e);save(D/'flickr-errors.json',errors);print(str(e)[:80],flush=True)
if __name__=='__main__':run()
