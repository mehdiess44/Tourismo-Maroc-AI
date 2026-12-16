"""One entrance view per independent original, approved after visual inspection."""
from hashlib import sha256
from PIL import Image
from scripts.discover_images import D, W, read, save

BOXES = {
    'commons-92850395': ('ccc1455e8c66bbe078939320daaccea0a00f167bc315cb9bb7b6a0d912bea300', (991,300,1279,588)),
    'commons-97128508': ('25050f573f208bc3266ba12f60894743866a8192b7c8cc07bb91fa712841c4ec', (2560,972,3072,1484)),
}

def prepare():
    pool = read(D/'pool.json')
    review = read(D/'review-freeze.json')
    for ident, (expected, box) in BOXES.items():
        r = next(row for row in pool if row['id'] == ident)
        source = next(x for x in read(D/'qara-sources.json') if x['id'] == ident)
        raw = W/'originals'/(ident+'.jpg')
        if sha256(raw.read_bytes()).hexdigest() != expected or any(
            source[k] != r[k] for k in ['license','author','original_sha1','source']
        ) or source['license'] != 'https://creativecommons.org/licenses/by-sa/4.0':
            raise ValueError(ident)
        dst = W/'images'/raw.name
        with Image.open(raw) as img:
            view = img.convert('RGB').crop(box)
            view.save(dst,quality=92,optimize=True)
        r.update(sha256=sha256(dst.read_bytes()).hexdigest(),prepared_width=view.width,
                 prepared_height=view.height,transformations=f'Entrance detail {box} xyxy from original, RGB JPEG Q92, CC BY-SA 4.0',
                 entrance_detail=True)
        review['new/qara/'+ident].update(hash=r['sha256'],status='approved_automatic',
            reason='Entrée en brique, ouvertures latérales et évents sur la place, comparaison avec commons-82675913. Pavillon exclu.')
    save(D/'pool.json',pool)
    save(D/'review-freeze.json',review)

if __name__ == '__main__':
    prepare()
