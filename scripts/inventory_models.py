"""Read-only Role B artifact inventory. Never import historical runners or unpickle."""
from pathlib import Path
from collections import Counter, defaultdict
import argparse, csv, hashlib, json, re, zipfile


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--source', required=True)
    args=parser.parse_args()
    source=Path(args.source).resolve(strict=True)
    destination=Path(__file__).resolve().parents[1]
    local=destination/'.local/task0a';local.mkdir(parents=True,exist_ok=True)
    groups=defaultdict(lambda:dict(files=0,bytes=0,json_read=0,parse_errors=[],states=Counter(),examples={},checkpoint_files=0))
    file_rows=[]
    patterns={
      'lasso_coefficients':r'^(coefficients|coef_|coef)$',
      'lasso_intercepts':r'^(intercept|intercept_)$',
      'mlp_weights':r'^(coefs_|weights|weight_matrices)$',
      'mlp_biases':r'^(intercepts_|biases)$',
      'scaler_values':r'^(x_scaler_mean|target_scaler_mean|target_scaler_scale|input_scaler_mean|input_scaler_scale|input_scaler_variance|imputer_statistics|imputer_statistics_|variance_mask|kept_feature_indices)$',
      'scaler_hash_only':r'^x_scaler_(mean|scale)_sha256$',
      'optimizer_state':r'^(_optimizer|optimizer_state|optimizer_state_dict)$',
      'selected_hyperparameters':r'^(selected_params|selected_alpha|best_params|best_params_|alpha)$',
      'oof_predictions':r'^(oof_predictions|oof_prediction)$',
      'null_scores':r'^(null_scores|null_medians|null_fold_scores|null_r2|fold_r2_median)$',
      'fold_plans':r'^(test_indices|train_indices|inner|outer|fold_plan)$',
    }
    key_map={}
    for state,names in {
      'lasso_coefficients':['coefficients','coef_','coef'],
      'lasso_intercepts':['intercept','intercept_'],
      'mlp_weights':['coefs_','weights','weight_matrices'],
      'mlp_biases':['intercepts_','biases'],
      'scaler_values':['x_scaler_mean','target_scaler_mean','target_scaler_scale','input_scaler_mean','input_scaler_scale','input_scaler_variance','imputation_statistics','retained_mask','bounds_lower','bounds_upper'],
      'scaler_hash_only':['x_scaler_mean_sha256','x_scaler_scale_sha256'],
      'optimizer_state':['_optimizer','optimizer_state','optimizer_state_dict'],
      'selected_hyperparameters':['selected_params','selected_alpha','best_params','best_params_'],
      'oof_predictions':['oof_predictions','oof_prediction','predictions'],
      'null_scores':['null_scores','null_medians','null_fold_scores','null_r2','fold_r2_median'],
      'fold_plans':['test_indices','train_indices','inner','outer','fold_plan'],
    }.items():
        for name in names:key_map[name]=state
    def keys(obj):
        if isinstance(obj,dict):
            for key,value in obj.items():
                if key in key_map:yield key,value
                if isinstance(value,(dict,list)):yield from keys(value)
        elif isinstance(obj,list):
            for value in obj:
                if isinstance(value,(dict,list)):yield from keys(value)
    files=[]
    for base in [source/'work/role-b',source/'branch_b',source/'data/processed/role-b']:
        if base.exists():files.extend(p for p in base.rglob('*') if p.is_file() and not any(x in p.parts for x in ['__pycache__','.venv']))
    for number,path in enumerate(sorted(files)):
        if number%5000==0:print(f'Inventory {number}/{len(files)} files',flush=True)
        rel=path.relative_to(source).as_posix(); parts=Path(rel).parts
        # Every checkpoint directory is a distinct saved run, including nested benchmark/smoke/null copies.
        if 'checkpoints' in parts:
            run='/'.join(parts[:parts.index('checkpoints')]); checkpoint=True
        elif rel.startswith('work/role-b/results/'):
            run='/'.join(parts[:4]);checkpoint=False
        else:run='/'.join(parts[:3]);checkpoint=False
        g=groups[run];g['files']+=1;g['bytes']+=path.stat().st_size;g['checkpoint_files']+=checkpoint
        found=set()
        if path.suffix=='.json':
            try:
                raw=path.read_bytes();obj=json.loads(raw);g['json_read']+=1
                for key,value in keys(obj):
                    if value is None:continue
                    found.add(key_map[key])
                # Fold-median scores alone need a null experiment context before being classified as nulls.
                if 'null' not in rel.lower():found.discard('null_scores')
                for state in found:
                    g['states'][state]+=1;g['examples'].setdefault(state,rel)
                digest=hashlib.sha256(raw).hexdigest()
            except (ValueError,OSError,RecursionError) as exc:
                g['parse_errors'].append(rel+': '+type(exc).__name__);digest='PARSE_ERROR'
        else:digest='NOT_HASHED_NON_JSON'
        if path.suffix.lower() in {'.pkl','.pickle','.joblib','.h5','.hdf5','.pt','.pth','.onnx','.keras'}:
            g['states']['serialized_candidate']+=1;g['examples'].setdefault('serialized_candidate',rel)
        file_rows.append(dict(path=rel,run=run,bytes=path.stat().st_size,checkpoint=checkpoint,states=';'.join(sorted(found)),sha256=digest))
    with (local/'model-artifact-files.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(file_rows[0]));w.writeheader();w.writerows(file_rows)
    output={k:{**v,'states':dict(v['states'])} for k,v in sorted(groups.items())}
    (local/'model-artifact-inventory.json').write_text(json.dumps(output,indent=2),encoding='utf-8')
    lines=['# Trained Model & Experiment Artifact Inventory — Task 0A','',
      'Kiểm kê read-only tất cả files dưới `work/role-b/`, `branch_b/`, `data/processed/role-b/`; bỏ Python bytecode. Mỗi checkpoint directory là một saved run; các dòng tổng hợp không chứa checkpoint đã được tách riêng. File counts và bytes là physical storage, không deduplicate. Không load pickle, import runner, fit model hoặc tính lại historical metrics.',
      '', 'Toàn bộ inherited states/results: **PUBLICATION_PERMISSION_NOT_VERIFIED**. Bảng chỉ mô tả storage/schema; numerical values và file-level inventory nằm local-only trong `.local/task0a/model-artifact-files.csv` và `model-artifact-inventory.json`. Paths relative source root qua `ROSETTA_NCKH_ROOT`.', '',
      'Result checkpoint chứa scores/predictions/hyperparameters không đồng nghĩa serialized fitted estimator. Scaler mean hoặc hash không đủ để reconstruct preprocessing. Cờ restored_best_validation_weights là diagnostic, không phải saved MLP weights. OOF predictions áp dụng cho các rows đã lưu, không cho sample mới.', '',
      '| Saved run / artifact group | Files | Bytes | Result checkpoints | Saved states (file counts) | New inference | Coefficients / importance | Baseline reuse | Retrain requirement |',
      '| --- | ---: | ---: | ---: | --- | --- | --- | --- | --- |']
    for run,g in output.items():
        st=g['states'];full=st.get('lasso_coefficients',0)>0 and st.get('lasso_intercepts',0)>0
        inf='Có candidate linear states; cần đủ feature order, imputer/mask, X/y scales và schema verification; xem chi tiết dưới' if full else 'Không có đủ fitted state trong JSON đã kiểm tra'
        importance='Có coefficients cho subset có state; phân biệt standardized/raw units' if full else 'Không; scores/nonzero counts không phải coefficients. Retrain nếu cần model importance'
        baseline='Saved outputs có thể làm historical comparator sau kiểm tra protocol/population/rights; không coi là thesis result mới' if g['checkpoint_files'] else 'Reference/summary/config; truy original run trước reuse'
        states=', '.join(f'{k}={v}' for k,v in sorted(st.items())) or 'Không phát hiện model/result keys'
        lines.append(f'| `{run}` | {g["files"]} | {g["bytes"]} | {g["checkpoint_files"]} | {states} | {inf} | {importance} | {baseline} | Thiếu fitted state: retrain để infer sample mới; protocol/data/feature change: new approved experiment. Không retrain để đọc saved scores |')
    lines += ['', '## State-bearing evidence', '']
    for run,g in output.items():
        if any(g['states'].get(k) for k in ['lasso_coefficients','mlp_weights','optimizer_state','serialized_candidate']):
            lines += [f'### `{run}`','', *[f'- {k}: `{v}`' for k,v in g['examples'].items()], '']
    lines += ['## Interpretation and limits','',
      '- Hyperparameters và fold plans hỗ trợ rerun; không thay thế fitted states. Null scores hỗ trợ kiểm tra calibration, không tạo estimator.',
      '- MLP inference cần weights/biases tất cả layers, activation và fitted X/y transforms. Optimizer state chỉ cần cho exact training continuation, không bắt buộc cho inference. Nếu không lưu optimizer, không được gọi result resume là exact optimizer resume.',
      '- Lasso inference cần coefficients/intercept, đúng feature order, input preprocessing và inverse target transform. Coefficients chỉ có ý nghĩa dưới đúng units/fold/source domain; predictive association không causal.',
      '- JSON schema inventory đọc toàn bộ JSON, không chứng minh estimator equivalence. Không deserialize executable formats. CSV/Parquet được kiểm kê storage; schema validation cụ thể và archive member review ghi riêng nếu thực hiện.',
      f'- Tổng: {len(files)} files, {sum(g["bytes"] for g in output.values())} bytes; {sum(g["json_read"] for g in output.values())} JSON parsed; {sum(len(g["parse_errors"]) for g in output.values())} parse errors. Không numerical inference parity claim.',
      '- Chỉ xem lại saved metrics không bắt buộc retrain. Dataset/protocol mới, preprocessing thiếu, model state thiếu, full-data deployment model chưa fit, hoặc mục tiêu coefficient stability ngoài saved folds cần experiment được duyệt sau Task 0A.', '']
    (destination/'docs/migration/TRAINED_MODEL_INVENTORY.md').write_text('\n'.join(lines),encoding='utf-8')
    print(json.dumps(dict(files=len(files),groups=len(groups),json_parsed=sum(g['json_read'] for g in output.values()),errors=sum(len(g['parse_errors']) for g in output.values()))),flush=True)

if __name__=='__main__':main()
