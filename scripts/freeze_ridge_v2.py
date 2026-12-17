"""Write a reproducibility lock for the V2 training/validation candidate."""
import hashlib,json,subprocess
from pathlib import Path
from tourismo.store import ROOT

def sha(path): return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()

def main():
    work=ROOT/'workspace-data/phase2/v2';ridge=json.loads((work/'ridge-results.json').read_text(encoding='utf-8'));aug=json.loads((work/'ridge-augment-results.json').read_text(encoding='utf-8'));fusion=json.loads((work/'ridge-fusion-results.json').read_text(encoding='utf-8'));candidate=json.loads((ROOT/'configs/vision-meknes-ridge-v2.json').read_text(encoding='utf-8'))
    parity=json.loads((work/'http-fusion.json').read_text(encoding='utf-8'))
    if parity.get('candidate')!='fusion' or parity.get('validation_images')!=70 or parity.get('mismatches')!=0: raise ValueError('HTTP parity must pass on all 70 validation rows')
    selected=fusion['weights'][str(fusion['selected_weight'])]['selected']
    if selected['goal_pass']: raise ValueError('Candidate reporting must preserve the unmet goal status')
    if candidate['method']!='ridge_clip_v2' or candidate['calibration']['validation_unknown_false_accepts']!=0: raise ValueError('Unexpected candidate or validation calibration')
    folds=ridge['cv_group_folds'];
    if set(folds)!={str(i) for i in range(5)} or any(not folds[str(i)] for i in range(5)): raise ValueError('Expected five non-empty group folds')
    all_groups=[g for values in folds.values() for g in values]
    if len(all_groups)!=len(set(all_groups)): raise ValueError('Group leakage across CV folds')
    code_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    tracked_inputs=['data/vision-final/manifest.json','artifacts/vision.onnx','configs/vision-meknes-candidate.json','configs/vision-meknes-ridge-v2.json','configs/vision-meknes-candidate.lock.json','tourismo/vision.py','scripts/ridge_clip_v2.py','scripts/ridge_clip_v2_augment.py','scripts/ridge_clip_v2_contain.py','scripts/ridge_clip_v2_fusion.py','scripts/build_ridge_v2_config.py','scripts/diagnose_clip_validation.py','scripts/verify_candidate_parity.py','scripts/render_phase2_v2_report.py','scripts/freeze_ridge_v2.py','tests/test_vision_candidate.py','docs/phase2-vision-v2.md','docs/phase2-soutenance-v2.md','docs/phase2-v2-precision-couverture.svg']
    local_outputs=['workspace-data/phase2/diagnostics/diagnostics.json','workspace-data/phase2/diagnostics/per-image.csv','workspace-data/phase2/v2/ridge-results.json','workspace-data/phase2/v2/ridge-augment-results.json','workspace-data/phase2/v2/ridge-contain-results.json','workspace-data/phase2/v2/ridge-fusion-results.json','workspace-data/phase2/v2/http-top2.json','workspace-data/phase2/v2/http-fusion.json']
    lock={'purpose':'V2 validation candidate; historic test intentionally not scored','code_commit':code_commit,'test_partition_scored':False,'reserve_used':False,'manifest_sha256':sha('data/vision-final/manifest.json'),'onnx_model_sha256':sha('artifacts/vision.onnx'),'v1_lock_sha256':sha('configs/vision-meknes-candidate.lock.json'),'candidate_config_sha256':sha('configs/vision-meknes-ridge-v2.json'),'candidate_method':candidate['method'],'candidate_fusion_weight':candidate['fusion_weight'],'candidate_thresholds':candidate['thresholds']['monument'],'ridge_alpha':candidate['ridge']['alpha'],'cv_folds':{str(i):{'groups':len(folds[str(i)]),'groups_sha256':hashlib.sha256('\n'.join(sorted(folds[str(i)])).encode()).hexdigest()} for i in range(5)},'train_validation_cache_sha256':ridge['embedding_cache_sha256'],'augmentation_cache_sha256':aug['cache_sha256'],'evaluation_result_sha256':sha('workspace-data/phase2/v2/ridge-fusion-results.json'),'http_parity_summary_sha256':sha('workspace-data/phase2/v2/http-fusion.json'),'tracked_input_sha256':{p:sha(p) for p in tracked_inputs},'local_result_sha256':{p:sha(p) for p in local_outputs}}
    target=ROOT/'configs/vision-meknes-ridge-v2.lock.json';target.write_text(json.dumps(lock,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');print({'lock':str(target),'candidate_sha256':lock['candidate_config_sha256'],'commit':code_commit,'folds':{k:v['groups'] for k,v in lock['cv_folds'].items()}})

if __name__=='__main__':main()
