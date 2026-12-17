"""Export only selected photographs. Zip paths are relative to each standalone set."""
from scripts.discover_images import D,W,read,save
from scripts.build_dataset import digest
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import json,csv,io,hashlib,sys,collections
from PIL import Image, ImageOps,ImageDraw,ImageFont

def table(rows,cols):
    buff=io.StringIO()
    writer=csv.DictWriter(buff,cols,extrasaction='ignore')
    writer.writeheader()
    for r in rows:
        writer.writerow({k:"'"+v if isinstance(v,str) and v.startswith(('=','+','-','@')) else v for k,v in r.items()})
    return buff.getvalue().encode('utf-8-sig')
def photos(rows):
    for label in sorted(set(r['label'] or 'unknown' for r in rows)):
        subset=[r for r in rows if (r['label'] or 'unknown')==label]
        for start in range(0,len(subset),20):
            page=Image.new('RGB',(1280,1060),'white')
            dr=ImageDraw.Draw(page)
            dr.text((18,10),label+'   /   '+str(start//20+1),fill='#075247',font=ImageFont.load_default(size=24))
            for i,r in enumerate(subset[start:start+20]):
                x=12+i%4*317;y=55+i//4*200
                img=Image.open(W/'images'/(r['id']+'.jpg'))
                img.thumbnail((300,160))
                page.paste(img,(x+(300-img.width)//2,y))
                dr.text((x,y+164),r['id'],fill='black',font=ImageFont.load_default(size=11))
                dr.text((x,y+179),(r.get('partition') or 'non affecté')+' / '+r['group'][-8:],fill='#075247')
            buf=io.BytesIO();page.save(buf,format='JPEG',quality=89)
            yield f'planches/{label}-{start//20+1}.jpg',buf.getvalue()

def export(out):
    out.mkdir(exist_ok=True,parents=True)
    packs=[]
    for fname,name in [('manifest','Strict'),('experimental-manifest','Experimental'),('reserve','Reserve')]:
        rows=read(D/(fname+'.json'))
        if not rows:continue
        path=out/('Meknes-'+name+'.zip')
        packs.append(path)
        with ZipFile(path,'w',compression=ZIP_DEFLATED,compresslevel=2) as z:
            z.write(D/(fname+'.json'),fname+'.json')
            z.writestr('attribution.csv',table(rows,['id','label','partition','author','source','license','title','transformations','review_mode','sha256']))
            z.writestr('LIRE-MOI.txt',f"""Tourismo Maroc AI | Lot {name} | Décembre 2026
Les identifiants correspondent aux JPEG du répertoire images. Les étiquettes nulles désignent des témoins hors catalogue. Seul le lot Strict sert aux partitions. Ne pas combiner les autres lots avec les partitions.
Respecter la licence de chaque image indiquée dans attribution.csv. Conserver les crédits, les liens et la mention des transformations. Pour les images BY-SA, les copies adaptées sont fournies sous la même licence que la source. Les vignettes sont des réductions. Les métadonnées des originaux ont été retirées des nouveaux JPEG. Les entrées historiques sont les JPEG du lot 4 conservés à l’identique.
Revue automatique pour démonstration universitaire. Aucune prédiction du modèle. Les étiquettes restent sujettes à erreur. Voir le rapport de constitution.""")
            for r in rows:z.write(W/'images'/(r['id']+'.jpg'),'images/'+r['id']+'.jpg')
            for entry,data in photos(rows):z.writestr(entry,data)
            if name=='Strict':
                for f in ['manifest.sha256','validation-report.json','class-decisions.csv','split-report.json','missing-data.json']:z.write(D/f,f)
        with ZipFile(path) as z:
            assert z.testzip() is None
            for r in rows:
                assert hashlib.sha256(z.read('images/'+r['id']+'.jpg')).hexdigest()==r['sha256']
        print(name,len(rows),path.stat().st_size)
    (out/'SHA256SUMS').write_text(''.join(digest(p)+'  '+p.name+'\n' for p in packs),'utf8')
if __name__=='__main__':export(Path(sys.argv[1]))
