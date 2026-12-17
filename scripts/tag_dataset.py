from scripts.discover_images import *
import datetime
from scripts import flickr_dataset as flickr
def run():
    found=read(D/'tagged-leads.json',{})
    for tag,urls in read(D/'tag-leads.json').items():
        for url in urls:
            url=url.rstrip('/')
            if found.get(url,{}).get('author'):continue
            try:
                time.sleep(1)
                v=http.get(url,timeout=12)
                if v.status_code==429:return
                v.raise_for_status()
                data=next(obj for block in re.findall(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>',v.text,re.S|re.I) for obj in json.loads(block).get('@graph',[]) if obj.get('@type')=='ImageObject')
                lic=data.get('license','')
                ok=re.fullmatch('https://creativecommons.org/(licenses/by(-sa)?/[234].0|publicdomain/zero/1.0)/?',lic or '')
                a=data.get('author') or data.get('creator') or {}
                if isinstance(a,list):a=a[0]
                src=data.get('contentUrl') or re.search(r'property="og:image" content="([^"]+)',v.text)[1]
                found[url]=dict(id='ft-'+url.split('/')[-1],kind='monument',label='bab-el-khemis' if tag=='khemis' else 'qara',query=tag,provider='flickr',host='live.staticflickr.com',source=url,author=a.get('name'),license=lic,license_name=(lic or '').split('/')[-3] if ok else '',title=data.get('name',''),description=data.get('description',''),date=data.get('datePublished'),direct_url=src,status='discovered' if ok and a.get('name') else 'excluded',retrieved_at=str(datetime.date.today()))
                print(found[url]['status'],lic,src,flush=True)
                save(D/'tagged-leads.json',found)
            except Exception as e:print(url,e,flush=True)
    flickr.run('tagged',list(found.values()))
if __name__=='__main__':run()
