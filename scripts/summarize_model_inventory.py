"""Summarize locally generated inventory metadata without rereading model artifacts."""
from pathlib import Path
from collections import Counter,defaultdict
import csv,json

root=Path(__file__).resolve().parents[1]
local=root/'.local/task0a'
with (local/'model-artifact-files.csv').open(encoding='utf-8') as f:
    rows=[r for r in csv.DictReader(f) if '.venv' not in Path(r['path']).parts]
groups=defaultdict(list);runs=defaultdict(list)
for r in rows:
    parts=Path(r['path']).parts
    group='/'.join(parts[:4]) if r['path'].startswith('work/role-b/results/') else '/'.join(parts[:3])
    groups[group].append(r)
    states=set(r['states'].split(';'))
    isresult=bool(states & {'oof_predictions','null_scores','lasso_coefficients','mlp_weights'})
    if isresult and r['path'].endswith('.json'):
        # Separate all physical saved record directories, including Task7 variants/Task8 grouped runs.
        runs[Path(r['path']).parent.as_posix()].append(r)
def counts(records):
    c=Counter()
    for r in records:c.update(s for s in r['states'].split(';') if s)
    return c
def evidence(records,kind):
    return next((r['path'] for r in records if kind in r['states'].split(';')),'—')
lines=['# Trained Model & Experiment Artifact Inventory — Task 0A','',
'Kiểm kê read-only toàn bộ physical files dưới `work/role-b/`, `branch_b/` và `data/processed/role-b/`, ngoại trừ `.venv` và Python bytecode. Không copy historical checkpoints, không import runner, không unpickle, không training/retrain/permutation. Paths relative source root cấu hình qua `ROSETTA_NCKH_ROOT`.', '',
'**PUBLICATION_PERMISSION_NOT_VERIFIED** cho inherited artifacts. Bảng là storage/schema metadata, không công bố numerical results/weights. File-level paths/sizes/JSON SHA256 và state-key detections lưu ignored `.local/task0a/model-artifact-files.csv`; detailed schema results ở `linear-state-schema-checks.json`.', '',
'## Experiment-level storage inventory','',
'Mỗi dòng gồm mọi files trong top-level experiment, kể cả logs/reports/copies. Counts/bytes không deduplicate; không cộng với bảng saved runs bên dưới. Role B auxiliary materials và frozen matrices cũng được liệt kê. Những ô states đếm JSON files có key thực tế, không phải số fitted estimators.', '',
'| Experiment / artifact location | Files | Total bytes | Result/prediction JSON | Lasso coefficients/intercepts | MLP weights/biases | Scaler values/hash-only | Selected settings | Fold plans | Null-score JSON | Serialized estimator candidates |',
'| --- | ---: | ---: | ---: | --- | --- | --- | ---: | ---: | ---: | ---: |']
for name,recs in sorted(groups.items()):
    c=counts(recs);serialized=[r for r in recs if Path(r['path']).suffix.lower() in {'.pkl','.pickle','.joblib','.h5','.hdf5','.pt','.pth','.onnx','.keras'}]
    lines.append(f'| `{name}` | {len(recs)} | {sum(int(r["bytes"]) for r in recs)} | {c["oof_predictions"]} | {c["lasso_coefficients"]}/{c["lasso_intercepts"]} | {c["mlp_weights"]}/{c["mlp_biases"]} | {c["scaler_values"]}/{c["scaler_hash_only"]} | {c["selected_hyperparameters"]} | {c["fold_plans"]} | {c["null_scores"]} | {len(serialized)} |')
lines += ['', '## Saved result runs: inference, interpretation và reuse','',
'Result checkpoint lưu scores/predictions không là fitted estimator. Một saved JSON có thể là smoke/benchmark/preparation copy; physical directory không tự chứng minh canonical experiment. Chọn canonical baseline theo V2 registry/provenance, không theo filename.', '',
'| Exact record directory | Files with results | Bytes | Actual saved state | Inference without retraining | Coefficients/feature importance without retraining | Thesis baseline reuse | When retraining is required |',
'| --- | ---: | ---: | --- | --- | --- | --- | --- |']
for name,recs in sorted(runs.items()):
    c=counts(recs);haslinear=bool(c['lasso_coefficients'] and c['lasso_intercepts'])
    actual=', '.join(f'{k}: {v}' for k,v in sorted(c.items()))
    inference='YES cho Task9.5 numeric states; đúng feature order/preprocessing; smoke copies không là canonical baseline' if haslinear else 'NO: không đủ fitted model + preprocessing state; chỉ replay predictions cho saved rows'
    importance='YES coefficients/subset có state; raw-unit contribution cần target scale và X scale; không causal' if haslinear else 'NO fitted coefficient/weight analysis; có thể phân tích saved scores/hyperparameters/association summaries'
    reuse='Có điều kiện: canonical mapping, cùng population/folds/metric/units, rights verified; label historical NCKH baseline'
    retrain='New protocol/data/target/features hoặc cần model chưa có state; không cần retrain chỉ để đọc saved outputs'
    lines.append(f'| `{name}` | {len(recs)} | {sum(int(r["bytes"]) for r in recs)} | {actual} | {inference} | {importance} | {reuse} | {retrain} |')
lines += ['', '## Evidence and exact state limitations','',
'- Main forward/reverse Lasso checkpoints lưu selected alpha/search diagnostics, OOF predictions, nonzero coefficient counts và scaler means; không lưu coefficient vectors/intercepts/full scales. Không reconstruct model từ counts/means.',
'- Historical MLP checkpoints lưu selected settings, predictions, loss/iteration diagnostics và partial scaler means/hashes. Diagnostic `restored_best_validation_weights` không phải serialized weights. Không tìm thấy actual MLP weight/bias keys hoặc optimizer state trong JSON đã scan; không thể infer mẫu mới hoặc exact optimizer resume.',
'- Task9.5 có 16 numeric linear `model_state` records (9.5B/9.5C × LUAD/LINCS × four targets). Kiểm tra đủ input feature order, imputation statistics, retained mask/features, optional clipping bounds, input mean/scale/variance, target mean/scale, coefficients/intercept. Tất cả 16 dimensional schemas pass. Source serializer/reconstruction: `work/role-b/results/task9-1-luad-lincs-transfer-2026-12-11/sensitivity/task9_5/model_state.py`. Không import file này vì có sys.path và process-wide settings. Không numerical inference parity claim.',
'- Full-data estimator không tồn tại chỉ vì có outer-fold OOF records. Fold models, source-fit transfer estimators và deployable all-data model là các objects khác nhau.',
'- Optimizer state cần cho exact continuation, không cần inference. Checkpoint/resume các target jobs không là resume optimizer.',
'- Null scores/thresholds không là model states. Empirical q99+margin không FDR. Fold plans/configuration hỗ trợ reproducible rerun nhưng không substitute fitted state.',
'- OOF predictions tái sử dụng được cho saved samples sau integrity/protocol audit; không suy ra prediction cho unseen samples. Baseline theo protocol mới phải rerun riêng khi được duyệt; không tự đổi historical result.',
'', '## Non-JSON result tables, arrays and archives','',
'CSV/Parquet/NPZ/ZIP chỉ inventory storage và filename; không deserialize estimator. Per-file locators dưới đây giúp phân biệt tables/folds/predictions, không phải declaration rằng mỗi archive member đã verified.', '',
'| Artifact | Bytes | Kind by storage/name |','| --- | ---: | --- |']
for r in rows:
    p=r['path'];ext=Path(p).suffix.lower()
    if ext in {'.npz','.zip','.parquet','.pkl','.pickle','.joblib','.h5','.hdf5','.pt','.pth','.onnx','.keras'} and not p.startswith('branch_b/'):
        kind='array archive, NOT fitted estimator evidence' if ext=='.npz' else 'archive; members not inspected' if ext=='.zip' else 'table/matrix; schema not fully audited' if ext=='.parquet' else 'serialized candidate; not deserialized'
        lines.append(f'| `{p}` | {r["bytes"]} | {kind} |')
errors=[r['path'] for r in rows if r['sha256']=='PARSE_ERROR']
lines += ['',f'Tổng phạm vi sau loại environment/bytecode: **{len(rows)} files**, **{sum(int(r["bytes"]) for r in rows)} bytes**, **{len(groups)} storage groups**, **{len(runs)} saved record directories**; **{len(errors)} JSON parse errors**. Source HEAD/status không đủ: JSON files có SHA256 trong local file inventory. Không mô tả archive/opaque formats chưa mở thành model usable.', '',
'NOT_RUN: model fitting, new predictions/inference parity, permutation experiments, full historical tests, cross-dataset feasibility và pickle deserialization. Inventory chỉ xác định reuse khả thi từ saved state và limits; không authorize Task0B.', '']
extra=local/'nonjson-schema-inventory.json'
if extra.exists():
    more=json.loads(extra.read_text())
    schemas=json.loads((local/'linear-state-schema-checks.json').read_text())
    lines += ['## Final additional schema checks','',
      f'{len(schemas)} Task9.5 numeric states: 16 main checkpoints + 2 smoke records. Tất cả dimensional schemas pass: {all(s["complete_linear_inference_schema"] for s in schemas)}. Smoke records không là thêm independent baseline targets.',
      f'{len(more["archives"])} ZIP/NPZ central directories inspected, {sum(len(a["serialized_candidates"]) for a in more["archives"])} serialized estimator members. NPZ gồm four null-display arrays, không là fitted estimator.',
      f'{len(more["parquet"])} Parquet metadata schemas read; full schema names ở ignored nonjson-schema-inventory.json. Không load full tables hoặc fit model. Những dòng archive/table ở trên là inventory storage ban đầu; phần bổ sung này xác nhận member/schema metadata, không verification numerical contents.', '']
(root/'docs/migration/TRAINED_MODEL_INVENTORY.md').write_text('\n'.join(lines),encoding='utf-8')
summary=dict(files=len(rows),bytes=sum(int(r['bytes']) for r in rows),groups=len(groups),record_directories=len(runs),parse_errors=errors,state_counts=dict(counts(rows)))
(local/'model-inventory-summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
print(json.dumps(summary,indent=2))
