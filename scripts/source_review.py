"""Record original-page checks. Treat absent or generic licences as insufficient."""
from scripts.discover_images import *
def run():
    leads=read(D/'leads.json')+[dict(url=r['source'],label=r['label']) for r in read(D/'parallel.json') if 'flickr.com/photos' in r['source']]
    old=[r for r in read(Path('data/lot-4/audit-candidates.json')) if r['label'] in ('qara','agdal','bab-el-khemis','dar-jamai','bou-inania','moulay-ismail')]
    checks={}
    for url in dict.fromkeys([r['url'] for r in leads]+[r['source'] for r in old]):
        try:
            time.sleep(1)
            a=http.get(url,timeout=15)
            m=re.findall(r'https?://creativecommons.org/(?:publicdomain|licenses)/[\w./-]+',a.text)
            checks[url]=dict(http=a.status_code,licenses=sorted(set(m)),title=clean(' '.join(re.findall('<title>(.*?)</title>',a.text,re.S)))[:140])
        except Exception as e:checks[url]=dict(error=str(e)[:140])
        print(url,str(checks[url])[:200],flush=True)
        save(D/'source-checks.json',checks)
    save(D/'legacy-leads.json',[dict(id=r['id'],source=r['source'],label=r['label'],reason='No confirmed photo-specific licence',status='quarantine') for r in old])
if __name__=='__main__':run()
