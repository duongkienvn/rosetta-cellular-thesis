# THESIS_TASK_04 — REVIEW_CORRECTIONS

> **Current status — APPROVED (2026-12-17):** User xác nhận ChatGPT independently approved Task4 và bounded corrections v2; Phase1 infrastructure APPROVED. Engineering scope COMPLETE, actual research grants0, Task5 NOT_STARTED, two-worker progress NOT_READY. Initial Task5 smoke có thể dùng one worker sau separately reviewed exact execution records. Xem APPROVAL_AND_PHASE1_MILESTONE.md; các trạng thái chờ review/CHANGES_REQUESTED trong phần lịch sử bên dưới đã được approval này thay thế. Scientific protocol v0.1.0 và producer evidence không đổi.

Ngày2026-12-17. Original review: CHANGES_REQUESTED. Scalar objectives/selection/preprocessing/state architecture accepted within reviewed scope; corrections không redesign engine hoặc scientific protocol. Trạng thái engineering corrections COMPLETE để independent review; chưa tự approve.

## P2-01 — Self-issued research execution authorization

**Original behavior/reproduction:** reviewed_research_permit(record,fingerprint(record)) cấp signed research permit cho arbitrary mock Task5 record. Local reproduction ghi SELF_ISSUED_MOCK_RESEARCH_PERMIT,0 fits; reviewer cũng đã tái hiện. Task6–9 có cùng lỗ hổng.

**Root cause:** caller record và caller-derived digest không tạo independent trust anchor. Human review được mô tả trong docs nhưng chưa được issuance API enforce.

**Correction:** lookup approval ID trong fixed reviewed JSON registry tách khỏi candidate record. Default approvals={} và không actual research grant. Không nhận trusted_hash/path/env từ issuer caller. Full pinned record/schema và exact verified plan/execution/budget được kiểm tra; source code pins không tự tham chiếu vì registry là data config ngoài *.py execution hash. Missing anchor/malformed config fail closed. Research/transfer purposes tách biệt.

**Regression/observed behavior:** Task5–9 self-digest rejected; accepted protocol/missing pin/modifications/schema và scope identity mismatches rejected, trước estimator invocation. Positive issuance chỉ isolated synthetic-backed mock records/config, restored sau test. Fixed registry loader positive và missing/malformed checks đều0 fits; current configured actual grants0. Nhóm59 corrections tests không dispatch estimator.

**Limitations:** trusted filesystem/config review nằm ngoài runtime caller API; không cryptographic authentication hoặc chống arbitrary Python/filesystem modification. Pins load lúc process startup; reviewed config update cần process mới. Không Task5 approval được cấp trong prompt này.

## P2-02 — Overall split hash chưa authorize exact fitting partition

**Original behavior/reproduction:** synthetic L1 n80 plan cho phép complete40-row outer-test slice đóng vai outer_train; permit.verify accepted và fit_scalar chạm construction sentinel.0 estimator fits trong reproduction.

**Root cause:** authentic signed content/role và overall split hash không chứng minh rows thuộc đúng stage/fold. Candidate slice tự cung cấp role và arbitrary indices.

**Correction:** partition_bindings derive exact expected FitContext/ordered identities từ verified complete plan. Permit bind evaluation level/role/outer ID/inner ID/source stage, data/target/features/ordered rows/n_fitting; fit_scalar check trước preprocessing/construction/fit. Source-final phải full source. Synthetic references dùng explicit canonical full-fixture contract, không hash-string convenience grant. Research không được dùng synthetic factory. FitBudget type/task/caps/time cũng validate trước preprocessing.

**Regression/observed behavior:** exact outer/inner/source contexts accepted; outer-test/inner-validation, injected row, wrong IDs cùng count, reorder, wrong fold/level/stage/role, partial source, destination-as-source và tampered content rejected. Spies chứng minh0 calls tới fit_transform/construct/fit trên rejected paths. Direct transcript có2 accepted và4 representative rejected cases; full tests bao phủ các trường hợp còn lại. Existing scientific assertions giữ nguyên, APIs/fixtures đổi vì trước đó chỉ caller-issued split hashes không đủ authority.

**Limitations:** application capability boundary; không ngăn mã cố tình sửa private signing internals. Preprocessing definitions/context identity không đổi, reuse của identical authorized contexts vẫn hợp lệ; engine vẫn fresh-fit theo default workflow.

## DEST-ID — Adjacent destination identity hardening

**Original behavior/root cause:** predict_destination nhận feature_ids độc lập với destination.features; verified matrix có thể bị caller relabel. Expected destination/row/target identities chưa là transfer contract.

**Correction:** explicit TransferPermit bind sealed source science/manifest/state/data/target, expected destination data/ordered rows/target/features và original target units. feature_ids phải đúng actual destination.features và source context order. Source loaded state units phải khớp contract. Research transfer cần separate reviewed pin; default none. Synthetic permit factory chỉ genuine verified source/destination fixtures.

**Regression/observed behavior:** wrong labels/features/rows/dataset/probe/source-state/units, missing contract hoặc unsealed source rejected trước reconstruction. Declared synthetic contract accepted; source-only3models full regressions vẫn PASS, source state không đổi khi evaluate hai declared destinations. S0/S1 computational semantics/S2 NOT_VERIFIED giữ nguyên. Không actual transfer experiment.

**Limitations:** exact probe/unit identity không xác nhận biological calibration. Mock identity tests kiểm tra narrow boundary; real cross-dataset data vẫn NOT_RUN.

## Verification, resources và readiness

Bản sửa v2 ngày 2026-12-17: COMPLETE về triển khai bounded corrections, **chờ ChatGPT review**, không tự approve. P2-01/P2-02 và destination identity đã sửa; actual research fits/preprocessing fits/predictions vẫn0. Original496 fits giữ nguyên; supplemental260/260 (252 success,8 injected failures,pending0); cumulative756 (732 success,24 injected failures). Supplemental remaining0; không fit thêm. Task5 NOT_STARTED.

Full regressions trước bước tách approval pins sang fixed JSON:293 local PASS,287 clean PASS/6 optional legacy skips. Final-source selective verification:263 local PASS;257 clean PASS/6 skips,8 deselected ở mỗi run. Có all182 old tests,59 authorization corrections, non-fitting model/contract cases và một nested Ridge-P0 case/tree. Các fitting cases khác không rerun sau thay đổi anchor storage vì budget; producer history và full-run evidence được giữ riêng. Không mô tả selective runs là full final suite.

Supplemental fit time3.514077800s, cap600s;100rows/20features caps, actual80×6. Original496+additional260=cumulative756; successful732/failed24/pending0/research0. All old/new per-call provenance giữ producer identity, không sửa states/receipts để match code mới. Post-test tamper evidence được ghi đúng là expected failure, không overwrite.

Pipeline full local/clean chạy trước final fixed-file anchor separation; final selective local/clean giữ59 new authorization tests và remaining non-fitting regressions, cộng one nested Ridge case/tree(12 fits) trong đúng remaining budget. Không rerun mọi fitting case sau separation; phase code snapshots/hash manifests cho phép review giới hạn này. Cumulative scratch cap1GiB, actual measurement trong bundle resource receipt; peak RSS NOT_MEASURED.

Held-lock contention probe fail-safe nhưng chưa wait/retry: Task5 two-worker progress NOT_READY. Trước2workers cần separately reviewed contention/in-flight budget handling; receipt-file scanning cần đo khi Task5/6 có workload. Không tối ưu hoặc redesign parallel execution trong task này.

Original Task4 ZIP giữ nguyên. Updated handoff/master và .local/review-bundles/thesis-task-04-review-v2.zip được tạo để review, với CRC/SHA/Git-ignore. Không source/data/split/protocol changes ngoài authorized engine boundaries, không Task5 smoke splits/research fitting/stage/commit/push/merge/tag. Dừng cho ChatGPT review.
