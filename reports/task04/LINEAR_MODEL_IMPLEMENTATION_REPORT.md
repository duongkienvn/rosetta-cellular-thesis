# THESIS_TASK_04 — Cập nhật corrections v2

> **Current status — APPROVED (2026-12-17):** User xác nhận ChatGPT independently approved Task4 và bounded corrections v2; Phase1 infrastructure APPROVED. Engineering scope COMPLETE, actual research grants0, Task5 NOT_STARTED, two-worker progress NOT_READY. Initial Task5 smoke có thể dùng one worker sau separately reviewed exact execution records. Xem APPROVAL_AND_PHASE1_MILESTONE.md; các trạng thái chờ review/CHANGES_REQUESTED trong phần lịch sử bên dưới đã được approval này thay thế. Scientific protocol v0.1.0 và producer evidence không đổi.

Bản sửa v2 ngày 2026-12-17: COMPLETE về triển khai bounded corrections, **chờ ChatGPT review**, không tự approve. P2-01/P2-02 và destination identity đã sửa; actual research fits/preprocessing fits/predictions vẫn0. Original496 fits giữ nguyên; supplemental260/260 (252 success,8 injected failures,pending0); cumulative756 (732 success,24 injected failures). Supplemental remaining0; không fit thêm. Task5 NOT_STARTED.

Full regressions trước bước tách approval pins sang fixed JSON:293 local PASS,287 clean PASS/6 optional legacy skips. Final-source selective verification:263 local PASS;257 clean PASS/6 skips,8 deselected ở mỗi run. Có all182 old tests,59 authorization corrections, non-fitting model/contract cases và một nested Ridge-P0 case/tree. Các fitting cases khác không rerun sau thay đổi anchor storage vì budget; producer history và full-run evidence được giữ riêng. Không mô tả selective runs là full final suite.

Candidate/objective/solver/selection AST không đổi. fit_scalar kiểm tra ExecutionPermit, FitBudget và exact approved stage partition trước fit_transform/construct/fit; fit receipt thêm partition_authorization. Các số496/236 bên dưới là lịch sử v1. Xem REVIEW_CORRECTIONS.md cho current authorization; các trust assumptions v1 đã bị finding thay thế.

## Hồ sơ implementation/verification v1 (historical)

Phần giữ lại dưới đây mô tả v1; authorization boundary và cumulative counts hiện hành được thay thế bởi nội dung v2 ở trên và REVIEW_CORRECTIONS.md. Original ZIP không thay đổi.

# THESIS_TASK_04 — Scalar linear model implementation

Ngày 2026-12-17. Trạng thái triển khai: COMPLETE, chờ ChatGPT review; chưa tự phê duyệt. Đây là hạ tầng độc lập cho hướng Generalization & Robust Cross-modal Prediction, CP → GE; không phải kết quả nghiên cứu mới trên LUAD/LINCS.

## Implementation

`src/rosetta_thesis/linear_models.py` cung cấp `Candidate`, `candidates`, `construct`, `fit_scalar`, `predict_fit`, `select_candidate`, `diagnostic_summary`. Candidate bất biến chứa canonical model ID, lambda, l1_ratio, solver settings, grid version `core-v0.1.0`, objective và accepted protocol fingerprint. Identity không phụ thuộc thứ tự duyệt hoặc điểm số. Các giá trị ngoài approved grid, model không biết và scalar shape sai bị từ chối.

Với X/y đã được Task3 fold-local preprocessing, intercept không bị regularize:

| Model | Objective | Approved grid | sklearn alpha |
|---|---|---|---|
| Lasso | SSE/(2n) + λ‖β‖₁ | λ=[0.0001,0.001,0.01,0.1,1] | λ |
| Ridge | SSE/(2n) + λ‖β‖₂²/2 | λ=[0.0001,0.01,1,100,10000] | n_fitting×λ |
| ElasticNet | SSE/(2n) + λr‖β‖₁ + λ(1-r)‖β‖₂²/2 | Lasso λ × r=[0.2,0.8] | λ |

Cardinality lần lượt 5/5/10. Ridge alpha được tính lại trong từng inner fit, outer refit và full-source refit; solver=`svd`, max_iter=None, tol=1e-5. Không tự đổi solver.

Tất cả: fit_intercept=True, positive=False, copy_X=True, random_state=20261219. Lasso/ElasticNet: selection=`cyclic`, max_iter=20000, tol=1e-5, precompute=False, warm_start=False. Adapter ghi toàn bộ `get_params` đã resolve. Không có multi-output, MLP, PLS, CCA, hidden selection hay automatic grid extension.

`fit_scalar` nhận `FitSlice` được ký và sao chép riêng, execution permit, budget và stage; không nhận complete dataset. Authorization/shape/identity được kiểm tra trước preprocessing và estimator invocation. Task3 `fit_transform` chạy mới trên fitting slice; `predict_fit` dùng saved transformation và inverse target về supplied original units. Số fit được reserve bền vững ngay trước `.fit`. BLAS bị giới hạn 1 thread trong fitting.

## Diagnostics và numerical evidence

Mỗi fit lưu ordered rows/features, n_fitting, target/dataset, stage/level, arm, candidate, resolved alpha, preprocessing/config/protocol, code/environment, authorization hashes và seed. n_iter_, dual_gap_, warnings, iteration-cap flag được lưu cho coordinate descent. Nonfinite coefficients/intercept/dual gap/predictions là failure. Finite convergence-warning fits vẫn hợp lệ; không retry hoặc sửa tolerance/seed/grid.

Tests kiểm tra Ridge bằng centered normal equations tại n=20 và 40; Lasso/ElasticNet bằng KKT residual và objective arithmetic; repeated fits deterministic. Audit đọc saved Ridge-P0 state với n=40, λ=.01, alpha=.4 cho coefficient max absolute difference `1.1796119636642288e-15`, normal-equation residual `1.3426759704060487e-15`, objective `0.1640728791435787`. Audit này không gọi estimator.fit.

Toàn Task4 có 496 estimator invocations, 480 successful, 16 injected failures, 4 injected finite convergence-warning fits, actual research fits=0. Chi tiết trong báo cáo accounting và private `evidence/fit-catalog.json` trong review ZIP. Synthetic verification không chứng minh historical numerical parity, exact paper reproduction hay biological causality.

## Phụ thuộc và giới hạn

Tái sử dụng Task1 artifact/locking/contracts và Task3 preprocessing/evaluation/splits; không sửa các module cũ hoặc 182 tests cũ. Không import `_inherited` trong runtime độc lập. Python 3.13.5, numpy 2.5.4, scipy 1.18.1, scikit-learn 1.9.1, threadpoolctl 3.7.0; không install/upgrade environment. Tính tương đương trên synthetic chưa xác minh numerical behavior trên research matrices; Task5 cần authorization riêng.
