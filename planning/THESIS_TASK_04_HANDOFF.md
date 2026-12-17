# THESIS_TASK_04 — Bàn giao corrections v2

## Current approval — Task4 / Phase1 APPROVED (2026-12-17)

User xác nhận ChatGPT independently reviewed và **APPROVED Task4 cùng bounded corrections v2**. Task4 engineering scope COMPLETE; **Phase1 research infrastructure APPROVED**. Đây là external approval được ghi nhận, không phải agent tự approve. Xem [approval record](../reports/task04/APPROVAL_AND_PHASE1_MILESTONE.md).

No actual research execution grant active; reviewed-approvals.json vẫn rỗng. Task5 NOT_STARTED và cần separately reviewed exact smoke execution records. Two-worker progress NOT_READY; initial approved Task5 smoke có thể dùng **one worker** như conservative execution-only restriction. Không đổi scientific protocol v0.1.0, objectives, grids, preprocessing hoặc evaluation. Không tạo smoke plans/grants từ approval này.

Original/supplemental engineering ledgers và historical review bundles/producer receipts được bảo toàn. Publication/Phase1 milestone Git operations được user authorize riêng trong approval này; không tự authorize future research execution. Các Task0C statements dưới đây ghi lịch sử tại thời điểm method freeze, không phải current implementation status.

Ngày2026-12-17. **COMPLETE về bounded engineering corrections; chờ ChatGPT review, không tự approve Task4.** Task5 NOT_STARTED. Thesis cá nhân Generalization & Robust Cross-modal Prediction, primary CP→GE; inherited collaborative foundations không được tính thành personal scientific results mới.

## Review findings và resulting behavior

P2-01: v1 cho caller record+self-computed digest cấp research permit. V2 reviewed_research_permit(record,approval_id,data=...,plan=...) chỉ lookup trusted config cố định configs/authorizations/reviewed-approvals.json; không caller expected-hash/path/env. File schema1 approvals map ID→purpose/record_hash, hiện **rỗng**; missing pin/file cho zero grants, malformed config fail closed. Candidate record/schema và exact task/dataset/target/candidates/grid/arms/split/partition/execution/protocol/budget phải khớp. Registry là data ngoài execution source hash để tránh self-referential pinning. Positive checks chỉ isolated mock config/synthetic-backed views, không actual research grants. Config review riêng và process restart sau approved pin update là trust prerequisites; không authentication service, không claim chống arbitrary malicious Python/filesystem edits.

P2-02: v1 split hash không chặn outer-test40 rows labeled outer_train. V2 derive allowed fitting identities từ verified complete plan, không từ candidate slice: level, role, outer/inner IDs, source stage, ordered fitting rows/features, data/target/n/fit hash. Stage/role/order/content mismatch bị chặn trước fit_transform/construct/fit. Source-final là exact full source population, destination không thể authorize làm source. Genuine synthetic direct references dùng canonical full-fixture plan với fixed stage L1:outer:reference. Missing/wrong FitBudget type/task/caps/time bị chặn trước preprocessing. Identical fitting preprocessing semantics không đổi.

Destination adjacent correction: predict_destination bắt buộc TransferPermit. Caller labels phải bằng actual matrix destination.features và source model feature order; contract bind sealed source science/manifest/state/data/probe, exact destination dataset/ordered rows/probe/features và original target units. Wrong identity/units/unsealed source rejected trước reconstruction. Research transfer needs separate reviewed purpose pin; default none. Synthetic source/destination vẫn được kiểm tra. Computational S0/S1 giữ nguyên, S2 biological calibration NOT_VERIFIED; không thực nghiệm transfer thật.

## Modules và scientific contracts

execution.py giữ DatasetAccess/FitSlice/HMAC capabilities, regenerative fixtures, permits và persistent FitBudget; execution_contracts.py bổ sung reviewed config/schema và partition derivation; transfer_contracts.py bổ sung destination contract. linear_models.py thêm entry guards/partition receipt, comparison.py chỉ harden destination inference interface. linear_state.py và Task1–3 source byte-identical. Không redesign selection/nested/source orchestration.

Lasso: SSE/(2n)+λL1, λ=[.0001,.001,.01,.1,1], alpha=λ. Ridge: SSE/(2n)+λL2²/2, λ=[.0001,.01,1,100,10000], alpha=n_fitting×λ tại mỗi partition, solver=svd/max_iter=None/tol1e-5. ElasticNet: SSE/(2n)+λrL1+λ(1-r)L2²/2, Lasso λ×r[.2,.8], alpha=λ. Candidate counts5/5/10; scientific Candidate/settings/selection AST không đổi.

Shared fit_intercept=True, positive=False, copy_X=True, random_state20261219. Lasso/ElasticNet cyclic/max_iter20000/tol1e-5/precomputeFalse/warm_startFalse. Không solver/grid/seed/tolerance fallback. All inner finite folds, equal mean; ties global max absolute1e-10, largerλ rồir rồi canonical serialization. Finite warning fits eligible; missing/failed/undefined candidates invalid, selected refit fail không runner-up fallback. Core5×3 và source3 tuning plans giữ nguyên; synthetic tiny2×2 không thay core. P0/P1/P2 fold-local preprocessing, inverse target, metrics/baseline/negative R² và incomplete OOF semantics không đổi.

JSON/NPZ float64 portable state, allow_pickle=False, không pickle/joblib/live estimator required; atol1e-10/rtol1e-8. Support abs(beta_z)>1e-8 không là significance; coefficient conversion sy*β_z/sx và intercept=my+sy*b−Σβ_original*mx; P1 chỉ imputed/clipped input units. Fitted states không phải optimizer continuation checkpoints. Không hidden feature selection/multi-output/new estimators/stability interpretation.

## Verification và accounting lineage

Bản sửa v2 ngày 2026-12-17: COMPLETE về triển khai bounded corrections, **chờ ChatGPT review**, không tự approve. P2-01/P2-02 và destination identity đã sửa; actual research fits/preprocessing fits/predictions vẫn0. Original496 fits giữ nguyên; supplemental260/260 (252 success,8 injected failures,pending0); cumulative756 (732 success,24 injected failures). Supplemental remaining0; không fit thêm. Task5 NOT_STARTED.

Full regressions trước bước tách approval pins sang fixed JSON:293 local PASS,287 clean PASS/6 optional legacy skips. Final-source selective verification:263 local PASS;257 clean PASS/6 skips,8 deselected ở mỗi run. Có all182 old tests,59 authorization corrections, non-fitting model/contract cases và một nested Ridge-P0 case/tree. Các fitting cases khác không rerun sau thay đổi anchor storage vì budget; producer history và full-run evidence được giữ riêng. Không mô tả selective runs là full final suite.

Final-source tests có295 cases khi collect toàn suite; full295 NOT_RUN. Final selected runs gồm all182 approved old tests,59 zero-fitting corrections,18 model non-fitting cases,3 contract non-fitting cases và one nested Ridge-P0/tree. Previous full293/clean287+6 có all3models×3arms, states, nested/grouped/source-only/failure coverage; exact producer snapshots giữ trong bundle. Eight deselected trên final runs là selected-files fitting cases; other state/comparison fitting tests không được chọn lại. Không tuyên bố complete full final-suite numerical rerun. Assert AST của54 old Task4 tests giữ nguyên; fixture/API đổi để bỏ self-issued partitions và thêm destination contract.

Original ledger496/500:480 success/16 injected failures, pending0; original4 allowance không dùng. User-granted supplemental260/260:252 success/8 injected failures,pending0,2 injected finite warning fits; cumulative756:732success/24failed,6warningfits,research0. Phase fits0+124+124+6+6; không reset khi clean checkout. Mọi call có attempt/finish checksum/identity/time/warnings; all260 alpha mappings và partition bindings verified. Supplemental fit time3.514077800s/600s, cumulative adapter time10.058611198s nhưng không gộp quota. Actual fixtures80×6, cap100×20, serial1BLAS; scratch/public additions/ZIP measured<1GiB, peak RSS NOT_MEASURED. No further estimator fits authorized under supplemental ledger.

Original9 states/153 saved predictions re-audited exact0 discrepancy, giữ old producer code; conversion max3.55e-15. Nine full-corrections regression states có pre-final-storage producer, reconstruction live receipts0 discrepancy; final-source Ridge2outer states numeric-reconstructed80 rows. Existing resume test deliberately corrupts predictions after successful publication/resume; collector confirms expected integrity rejection and intact other states. Không sửa artifact để làm manifest pass. Saved audits/refitting được phân biệt rõ; audit fits0.

## Preservation và artifacts

Branch develop, HEADfcf85b500ea3e391723491324f2372aac301e763.2,074 immutable hashes before/after match: original496 ledger/events, original Task4 ZIP/integrity, protocol/Task2/Task3 core artifacts và review ZIPs. Original .local/review-bundles/thesis-task-04-review.zip giữ nguyên. NCKH67,437 size/mtime-ns records và Git HEAD/status match, exclusions.git/.venv/__pycache__/.idea; không full content rehash hoặc source write.

Protocol logical hash4d4b921d8275fb2f61d8909e7e83559eff8c98708ff452c14325e75aee34bd36. Task2 sciencef28649a63bdf12343c98f667c6851ed8d58e61be5877ffd5bb40b85076cce084/completion65553d6bd79e968d67e5c8f5025e7d537fea0b12201d6c4789599162dbc66af9. Task3 authoritative metrics-v2 sciencedba4912c74731f550c2476c55854a6d8080c8e930321969b869b115e3b5701e7/completionbf46ab50aba5860e4a2d3f7c2a4dbdc5e97f15d830223ac85e8e897f3329b7c1. Original job-c và revised registries/producer bindings giữ nguyên; current execution code không được dùng để rewrite historical provenance. Actual research fitting/preprocessing/prediction, new smoke plans, permutations/pilots đều0/NOT_RUN.

Đọc reports/task04/REVIEW_CORRECTIONS.md và five updated reports. Standalone Vietnamese master nằm trong .local/review-bundles/thesis-task-04-review-v2.zip; có corrected source, complete public tests/config dependencies, fixed empty approval registry, per-phase source/hash/test provenance, old/new fit catalogs, saved state and partition/approval/tamper evidence, preservation, changed inventory, README/SHA256SUMS. CRC/all hashes/member set/Git-ignore verified bằng external integrity receipt. Không raw/full research matrices, real weights, inherited code, environments hoặc secrets. No stage/commit/push/merge/tag.

## Remaining limits và Task5 prerequisite

Không phát hiện unresolved implementation finding P2-01/P2-02/DEST-ID trong bounded checks. Biological calibration, historical paper parity và actual research numerical behavior NOT_VERIFIED. Full final295 suite chưa refit vì supplemental cap, coverage lineage nêu rõ phía trên.

Shared FitBudget fail-safe khi contention: lock busy→FileExistsError trước reserve, không stealing, nhưng không wait/retry; two-worker progress NOT_READY. Trước enable2workers Task5 cần separately reviewed serialized reservations hoặc bounded owner-safe contention/in-flight time handling. Receipt scanning cost cần đo Task5/6, chưa tối ưu hoặc redesign ở task này.

Task5 vẫn cần separate explicit approval cho exact one dataset, two smoke target IDs, preprocessing config, one candidate/model, separate3outer×2inner Level1 split identities và actual research fitting grant; planning54fits/18states, initially2workers×1BLAS và10min/1GiB chỉ là envelope, không hiện hành authorization. Không thay core5×3, không tạo actual smoke plans. Dừng cho ChatGPT review.

Final execution code hash: `c27752013b3bc4b9a7d6eabf80e0614ba3fa7b0f46c243c43b630da4760c5ec0`. Original and pre-anchor producer hashes nằm trong evidence, không bị thay thế.
