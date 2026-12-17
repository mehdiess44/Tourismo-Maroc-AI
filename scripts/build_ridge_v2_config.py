"""Build the compact, versioned FastAPI V2 config from local experiment artifacts."""
import json
from scripts.diagnose_clip_validation import baseline_vectors

from tourismo.store import ARTIFACTS, ROOT


def main():
    work=ROOT/'workspace-data/phase2/v2';result=json.loads((work/'ridge-fusion-results.json').read_text(encoding='utf-8'));weight=str(result['selected_weight']);selected=result['weights'][weight]['selected'];manifest_path=ROOT/'data/vision-final/manifest.json';manifest=json.loads(manifest_path.read_text(encoding='utf-8'));train=[r for r in manifest if r['partition']=='train'];val=[r for r in manifest if r['partition']=='validation'];vectors,_=baseline_vectors(manifest_path,ARTIFACTS/'vision.onnx',train,val)
    config={'method':'ridge_clip_v2','supported_kinds':['monument'],'size':224,'mean':[.48145466,.4578275,.40821073],'std':[.26862954,.26130258,.27577711],'class_labels':result['labels'],'clip_reference_labels':[r['label'] for r in train],'clip_gallery':vectors.tolist(),'ridge':result['model'],'fusion_weight':float(weight),'thresholds':{'monument':{'score':selected['ridge_threshold'],'margin':selected['margin_threshold'],'clip_similarity':selected['clip_similarity_threshold']}},'calibration':{'ridge_alpha':result['model']['alpha'],'fusion_weight':float(weight),'validation_known_coverage':selected['known_coverage'],'validation_min_class_coverage':selected['min_class_coverage'],'validation_unknown_false_accepts':selected['unknown_false_accepts']}}
    target=work/'rebuilt-vision-meknes-ridge-v2.json';target.write_text(json.dumps(config,separators=(',',':'))+'\n',encoding='utf-8');print({'path':str(target),'bytes':target.stat().st_size,'fusion_weight':weight,'thresholds':config['thresholds']['monument']})

if __name__=='__main__':main()
