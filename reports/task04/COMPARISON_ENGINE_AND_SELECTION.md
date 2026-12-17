# THESIS_TASK_04 — Cập nhật corrections v2

> **Current status — APPROVED (2026-12-17):** User xác nhận ChatGPT independently approved Task4 và bounded corrections v2; Phase1 infrastructure APPROVED. Engineering scope COMPLETE, actual research grants0, Task5 NOT_STARTED, two-worker progress NOT_READY. Initial Task5 smoke có thể dùng one worker sau separately reviewed exact execution records. Xem APPROVAL_AND_PHASE1_MILESTONE.md; các trạng thái chờ review/CHANGES_REQUESTED trong phần lịch sử bên dưới đã được approval này thay thế. Scientific protocol v0.1.0 và producer evidence không đổi.

Bản sửa v2 ngày 2026-12-17: COMPLETE về triển khai bounded corrections, **chờ ChatGPT review**, không tự approve. P2-01/P2-02 và destination identity đã sửa; actual research fits/preprocessing fits/predictions vẫn0. Original496 fits giữ nguyên; supplemental260/260 (252 success,8 injected failures,pending0); cumulative756 (732 success,24 injected failures). Supplemental remaining0; không fit thêm. Task5 NOT_STARTED.

Full regressions trước bước tách approval pins sang fixed JSON:293 local PASS,287 clean PASS/6 optional legacy skips. Final-source selective verification:263 local PASS;257 clean PASS/6 skips,8 deselected ở mỗi run. Có all182 old tests,59 authorization corrections, non-fitting model/contract cases và một nested Ridge-P0 case/tree. Các fitting cases khác không rerun sau thay đổi anchor storage vì budget; producer history và full-run evidence được giữ riêng. Không mô tả selective runs là full final suite.

Current permit derive ordered fitting identities từ verified plan: level/role/outer/inner/source stage, context/rows/features/data/target hashes. Source-final bắt buộc full authorized population. predict_destination yêu cầu TransferPermit ràng buộc source sealed hashes, exact destination dataset/ordered rows/features/target/units; caller labels không được relabel matrix. Chưa bật2 workers: budget lock fail-fast, chưa wait/retry. Không redesign engine hoặc tạo smoke plans.

## Hồ sơ implementation/verification v1 (historical)

Phần giữ lại dưới đây mô tả v1; authorization boundary và cumulative counts hiện hành được thay thế bởi nội dung v2 ở trên và REVIEW_CORRECTIONS.md. Original ZIP không thay đổi.

# THESIS_TASK_04 — Comparison engine và deterministic selection

Ngày 2026-12-17. Implementation COMPLETE để review. Chỉ synthetic verification; research execution NOT_RUN.

## Interfaces và leakage boundary

`comparison.py`: `nested_compare` cho Level1/Level2; `fit_source` cho Level3; `predict_destination` riêng sau source sealing; `resume_result`; `result_identity`; plan validation. `execution.py`: `DatasetAccess`, `FitSlice`, permits và shared `FitBudget`. `engine_inputs.py`: trusted immutable Task3 loader.

DatasetAccess thuộc orchestration, giữ complete data. Adapter chỉ thấy physically copied readonly fitting X/y cùng exact FitContext và HMAC proof. Regenerative recipe kiểm tra synthetic data thực, identities và nội dung; label `synthetic` đơn lẻ không đủ. Thay arrays hoặc context sau khi ký bị phát hiện. Đây là application boundary trong Python, không phải OS isolation trước mã tùy ý.

Mỗi inner partition tạo slice riêng, fit preprocessing mới, fit candidate, transform validation X bằng state đó, predict/inverse-transform về supplied units rồi tính R² bằng Task3 corrected utility. Không chia sẻ outer preprocessing vào inner folds. Sau selection, outer-training preprocessing/model được refit mới; outer-test không tham gia selection. Grouped partition checks xác nhận train/test và inner parent coverage, row/group identities và exact-once coverage. Tests thay held-out X/y xác minh fitting state và selection không đổi.

## Selection

Default core dùng approved 5outer×3inner; engine không thay đổi immutable manifests. Mean là arithmetic mean của **tất cả 3 finite inner validation R²**, mỗi fold cùng trọng số. Future smoke và tiny fixtures chỉ dùng fold counts khác khi có explicit design/authorization. Task4 tiny fixtures có 2outer×2inner, không đại diện cho core protocol.

Candidate invalid nếu thiếu fold, fit/prediction lỗi, undefined/nonfinite R² hoặc identity mismatch. Không lấy mean trên các fold thành công còn lại. Finite convergence-warning fit vẫn eligible.

Tìm global maximum mean trước; tập tie có `maximum - mean <= 1e-10` tuyệt đối. Chọn lambda lớn hơn, rồi ElasticNet r lớn hơn, cuối cùng canonical declaration serialization. Không dùng relative tolerance hoặc sequential comparator không bắc cầu. Không valid candidate → explicit failed selection. Selected outer/source refit thất bại → failure, không runner-up fallback. Candidate receipts và warnings được giữ để review. Boundary ≥20% hoặc warning fraction >5% yêu cầu diagnostic review, không tự thay grid.

## Level3

`fit_source` chỉ nhận source DatasetAccess và approved source-only grouped tuning plan; không có destination argument. Source full refit dùng toàn source cohort. Model/preprocessing được kiểm tra reconstruction và sealed trước `predict_destination`. Source self-check rows được ghi đúng vai trò, không gọi là independent holdout.

Destination chỉ được transform bằng source state qua Task3 external authorization. S0/S1 computational identity gates được giữ; S2 biological calibration vẫn NOT_VERIFIED. Không destination-fitted imputer/clipping/mask/scaler/target normalization. Synthetic destination mutation không đổi source state. Không tạo actual LUAD→LINCS/LINCS→LUAD predictions.

## OOF, failures, persistence, resume

Successful outer state được reconstruction trước publication. Complete result cần mọi planned outer row đúng một lần và mọi required state hợp lệ. `predictions.npz` chứa IDs, y, predictions, valid mask, fold IDs và fitting-mean baseline. `result.json` chứa selection/candidate receipts, fit ledger, fixed expected rows/targets/folds, successful counts và typed failures. Task1 owner-safe lock, exclusive atomic writes và completion manifest được dùng lại.

Nếu một fold fail, các successful states vẫn được giữ; target incomplete và pooled OOF R² là undefined với reason `INCOMPLETE_OOF`. Không công bố partial pooled score như complete, không thay undefined bằng 0; negative R² được giữ. Baseline là original-unit fitting y mean của từng outer train. Structurally complete failure receipt không phải scientific success.

`resume_result` kiểm tra full result identity, owner lock và externally expected completion hash; không tiếp tục optimizer. Không overwrite complete result. Identity gắn data/target, ordered plan/grid/arm, historical registry reference và current execution code/environment. Current code thay đổi thì không được resume kết quả cũ như cùng execution.

## Immutable producer provenance

Approved registry science `dba4912c74731f550c2476c55854a6d8080c8e930321969b869b115e3b5701e7`, completion `bf46ab50aba5860e4a2d3f7c2a4dbdc5e97f15d830223ac85e8e897f3329b7c1`, producer code `033133995a6eb9656e60299cba81aa3c4b4a12960725f3ff34584b562c7a473f`. Loader kiểm tra trusted receipt SHA từ approved Task3v2 ZIP, all artifact hashes, six split payloads và Task2 binding. Execution plans chỉ được thêm registry reference trong memory; historical files không đổi. New module set không được dùng để phủ nhận producer provenance cũ. Không regenerate hoặc refresh folds.

Synthetic complete/incomplete result examples cùng original artifact locators và SHA nằm trong private review bundle. Chưa chạy research L1/L2/L3, chưa bootstrap/permutation hay target selection.
