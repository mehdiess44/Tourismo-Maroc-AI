"""Cache original Commons files and prepare RGB JPEGs for review."""
from scripts.discover_images import D,W,read,save,http
from PIL import Image,ImageOps
import time,hashlib,io,random,sys,collections,re
def sha(b):return hashlib.sha256(b).hexdigest()
def fetch(r):
    url=r['direct_url']
    assert url.startswith('https://upload.wikimedia.org/') and r['size']<=32000000
    path=W/'originals'/(r['id']+'.jpg')
    if not path.exists():
        for attempt in range(3):
            time.sleep(1)
            try:
                resp=http.get(url,timeout=28,allow_redirects=False)
                if resp.status_code==429:
                    time.sleep(int(resp.headers.get('Retry-After',60)));continue
                resp.raise_for_status()
                b=resp.content
                if hashlib.sha1(b).hexdigest()!=r['original_sha1']:raise ValueError('source hash')
                path.write_bytes(b);break
            except Exception as e:
                if attempt==2:raise
                time.sleep(3**attempt)
    b=path.read_bytes()
    if hashlib.sha1(b).hexdigest()!=r['original_sha1']:raise ValueError('cache hash')
    im=Image.open(io.BytesIO(b))
    if im.format not in ('JPEG','MPO') or im.width*im.height>60000000:raise ValueError('format')
    w,h=im.size
    im=ImageOps.exif_transpose(im).convert('RGB')
    im.thumbnail((2048,2048),Image.Resampling.LANCZOS)
    dst=W/'images'/path.name
    im.save(dst,quality=92,optimize=True)
    author=r['author'].casefold().strip()
    return dict(r,group='author-'+sha(author.encode())[:16],original_sha256=sha(b),sha256=sha(dst.read_bytes()),original_width=w,original_height=h,prepared_width=im.width,prepared_height=im.height,transformations='EXIF transpose; RGB; fit within 2048; strip metadata; JPEG Q92',status='downloaded')
def main():
    out=D/'downloaded.json'
    results=read(out,[])
    errors=read(D/'errors.json',{})
    old=read(D.parent/'lot-4/manifest.json')
    seen={r['id'] for r in results+old}
    counts=collections.Counter((r['label'],r['author']) for r in results)
    labels=collections.Counter(r['label'] for r in results)
    for _ in range(3):
        rows=read(D/'candidates.json')+read(D/'categories.json',[])
        buckets=collections.defaultdict(list)
        for r in rows:
            if r['id'] in seen or r['status']!='metadata_verified' or r['size']>32000000:continue
            buckets[r['label']].append(r)
        for arr in buckets.values():
            arr.sort(key=lambda r:r['size'])
            cnt=collections.Counter()
            for r in arr:
                cnt[r['author']]+=1;r['order']=cnt[r['author']]+counts[r['label'],r['author']]
            arr.sort(key=lambda r:r['order'])
        for i in range(max(map(len,buckets.values()),default=0)):
            for lab,arr in buckets.items():
                if i>=len(arr) or arr[i]['id'] in seen or labels[lab]>=({None:58,'bab-mansour':19,'heri-es-souani':24}.get(lab,46)):continue
                r=arr[i];key=(lab,r['author'])
                if counts[key]>=14:continue
                try:
                    item=fetch(r);results.append(item);save(out,results)
                    labels[lab]+=1;counts[key]+=1
                    print(len(results),lab,r['id'],flush=True)
                except Exception as e:
                    errors[r['id']]=str(e);save(D/'errors.json',errors);print(str(e)[:110],flush=True)
                seen.add(r['id'])
if __name__=='__main__':main()
