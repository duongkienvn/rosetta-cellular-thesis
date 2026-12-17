# THESIS_TASK_04 — Cập nhật corrections v2

> **Current status — APPROVED (2026-12-17):** User xác nhận ChatGPT independently approved Task4 và bounded corrections v2; Phase1 infrastructure APPROVED. Engineering scope COMPLETE, actual research grants0, Task5 NOT_STARTED, two-worker progress NOT_READY. Initial Task5 smoke có thể dùng one worker sau separately reviewed exact execution records. Xem APPROVAL_AND_PHASE1_MILESTONE.md; các trạng thái chờ review/CHANGES_REQUESTED trong phần lịch sử bên dưới đã được approval này thay thế. Scientific protocol v0.1.0 và producer evidence không đổi.

Bản sửa v2 ngày 2026-12-17: COMPLETE về triển khai bounded corrections, **chờ ChatGPT review**, không tự approve. P2-01/P2-02 và destination identity đã sửa; actual research fits/preprocessing fits/predictions vẫn0. Original496 fits giữ nguyên; supplemental260/260 (252 success,8 injected failures,pending0); cumulative756 (732 success,24 injected failures). Supplemental remaining0; không fit thêm. Task5 NOT_STARTED.

Full regressions trước bước tách approval pins sang fixed JSON:293 local PASS,287 clean PASS/6 optional legacy skips. Final-source selective verification:263 local PASS;257 clean PASS/6 skips,8 deselected ở mỗi run. Có all182 old tests,59 authorization corrections, non-fitting model/contract cases và một nested Ridge-P0 case/tree. Các fitting cases khác không rerun sau thay đổi anchor storage vì budget; producer history và full-run evidence được giữ riêng. Không mô tả selective runs là full final suite.

linear_state.py byte-identical v1. Audit cuối reconstruct9 historical states/153 saved predictions chính xác,0 additional fits, giữ original producer. Nine model×arm states từ full v2 regression giữ pre-anchor-storage producer; hai final Ridge outer states bind final source, reconstruct80 rows. Existing nested test cố ý tamper predictions sau successful publication/resume; final evidence giữ corruption để chứng minh rejection, không restore artifacts.

## Hồ sơ implementation/verification v1 (historical)

Phần giữ lại dưới đây mô tả v1; authorization boundary và cumulative counts hiện hành được thay thế bởi nội dung v2 ở trên và REVIEW_CORRECTIONS.md. Original ZIP không thay đổi.

# THESIS_TASK_04 — Portable state và independent reconstruction

Ngày 2026-12-17. 9/9 model×arm cases PASS trên tiny synthetic states. Actual research state generation NOT_RUN.

## Schema và trust

`linear_state.py` cung cấp `state_from_fit`, `validate_model`, `publish_state`, `load_state`, `reconstruct`, `coefficient_units`. Inference module không import sklearn; test subprocess chặn sklearn import vẫn load module được.

`state.json` chứa schema/kind, model objective/candidate/resolved settings, target ID/supplied unit contract, original feature order và feature status, complete Task3 preprocessing state, fit context/binding, held-out/reconstruction row identities, diagnostics, numeric SHA256. Preprocessing giữ missing/variance masks, eligible identities, imputation medians, P1 bounds, X center/scale, y center/scale và fitted statistics.

`state.npz` chỉ có float64 `coef_z` và `intercept_z`; load với `allow_pickle=False`. Không cần pickle/joblib hoặc live estimator để predict. `optimizer_resume=False`: fitted state không phải optimizer continuation checkpoint. Không persist mọi inner candidate estimator.

Trusted load kiểm tra scientific/completion hashes qua Task1 store và metadata/numeric hashes từ expected reference; validate target/partition/feature schema, preprocessing, candidate/alpha binding, shape/dtype/finiteness và feature statuses. Wrong target, row context, feature order, incompatible schema, tampered arrays, missing artifacts hoặc nonfinite state bị từ chối. Outer heldout IDs không được overlap fitting IDs. Full-source reconstruction được ghi `source_self_check`, heldout list rỗng đúng semantics.

## Reconstruction evidence

Saved preprocessing → X transform → z@coef_z+intercept_z → inverse target. `publish_state` so sánh live estimator prediction trước khi publish files; mismatch chặn scientific completion. Kiểm tra toàn heldout partition và deterministic indices first/middle/last `[0,8,16]`, atol=1e-10, rtol=1e-8.

| Model | P0 | P1 | P2 | Rows/case | Max abs / relative live discrepancy |
|---|---|---|---|---|---|
| Lasso | PASS | PASS | PASS | 17 | 0 / 0 |
| Ridge | PASS | PASS | PASS | 17 | 0 / 0 |
| ElasticNet | PASS | PASS | PASS | 17 | 0 / 0 |

Fixture fitting: seed=20261219, n=40, p=5, variant=`missing`; heldout independent fixture: seed=17, n=17, p=5, variant=`destination`. Candidate λ=.01; ElasticNet r=.8. f4 constant được FILTERED. Source/outer orchestration tests bổ sung dùng n=80,p=6. Không fixture nào vượt 100 rows/20 features.

Private bundle giữ nine original state pairs, reconstruction receipts, regeneration recipes, context hashes và independent Ridge arithmetic. Sau tests, saved-output collector chỉ validate/reconstruct, không fit lại. Một pytest `current` alias gây duplicate collection; exclusive publication chặn overwrite. Collector được deduplicate và chạy vào fresh evidence namespace, giữ partial namespace riêng ngoài bundle.

## Coefficient conversion

`beta_original = sy*beta_z/sx`; `intercept_original = my+sy*b_z - sum(beta_original*mx)`. P0/P1 dùng fitted centers/scales; P2 dùng fitted median/IQR. Independent arithmetic trên cả 17 rows của mỗi saved case khớp reconstruction, max absolute discrepancy toàn 9 cases `3.552713678800501e-15`.

P1 biểu diễn imputed/clipped input units; slopes chỉ diễn giải bên trong clipping bounds. Không khẳng định raw unclipped X có unrestricted global linear relation. Missing values vẫn mang imputation semantics.

Support convention `abs(beta_z)>1e-8` phân biệt FILTERED, ELIGIBLE_ZERO, ELIGIBLE_NONZERO; threshold không phải statistical significance. Test riêng kiểm tra eligible zero khác filtered. Ridge coefficients được giữ dense; không diễn giải thành sparse discoveries. Task10 stability/enrichment/biological interpretation chưa thực hiện.

Giới hạn: chỉ kiểm chứng numerical persistence trên synthetic; chưa xác minh external biological calibration, historical parity hoặc cross-machine numerical parity.
