# THESIS_TASK_04 — Execution authorization và fit accounting, v2

> **Current status — APPROVED (2026-12-17):** User xác nhận ChatGPT independently approved Task4 và bounded corrections v2; Phase1 infrastructure APPROVED. Engineering scope COMPLETE, actual research grants0, Task5 NOT_STARTED, two-worker progress NOT_READY. Initial Task5 smoke có thể dùng one worker sau separately reviewed exact execution records. Xem APPROVAL_AND_PHASE1_MILESTONE.md; các trạng thái chờ review/CHANGES_REQUESTED trong phần lịch sử bên dưới đã được approval này thay thế. Scientific protocol v0.1.0 và producer evidence không đổi.

Bản sửa v2 ngày 2026-12-17: COMPLETE về triển khai bounded corrections, **chờ ChatGPT review**, không tự approve. P2-01/P2-02 và destination identity đã sửa; actual research fits/preprocessing fits/predictions vẫn0. Original496 fits giữ nguyên; supplemental260/260 (252 success,8 injected failures,pending0); cumulative756 (732 success,24 injected failures). Supplemental remaining0; không fit thêm. Task5 NOT_STARTED.

Full regressions trước bước tách approval pins sang fixed JSON:293 local PASS,287 clean PASS/6 optional legacy skips. Final-source selective verification:263 local PASS;257 clean PASS/6 skips,8 deselected ở mỗi run. Có all182 old tests,59 authorization corrections, non-fitting model/contract cases và một nested Ridge-P0 case/tree. Các fitting cases khác không rerun sau thay đổi anchor storage vì budget; producer history và full-run evidence được giữ riêng. Không mô tả selective runs là full final suite.

## Independent approval boundary

P2-01 v1 nhận record cùng caller-computed trusted_hash, nên có thể self-issue grant. Current reviewed_research_permit(record, approval_id, data=..., plan=...) không nhận expected digest/path từ caller. approval_id chỉ lookup fixed checkout-owned configs/authorizations/reviewed-approvals.json; schema gồm schema=1 và approvals map ID→purpose/record_hash. Default file có approvals={}; missing anchor/file cho zero grants, malformed registry fail closed. Pins được load thành MappingProxyType ở process startup. Thay registry là hành động cấu hình được review riêng, không phải kết quả của protocol approval hoặc API record submission; cần process mới sau reviewed config update.

Record và trusted approval reference tách biệt. Pinned record hash được đối chiếu trước schema/verified-plan checks. Research record bind exact task05–09, một scalar dataset/target, declared candidate IDs/grid scope, arms, split hash, partition hash, execution identity, protocol và budget. Grant lưu approval ID/record hash và derived partitions. Không active research_fit hoặc research_transfer approval nào được tạo. Positive tests dùng isolated synthetic-backed mock views/config/pins và restore monkeypatch; không lấy Task2 data làm research fit.

Approval file nằm ngoài *.py execution identity để record pin không tạo vòng hash: code/environment identity ổn định khi cập nhật reviewed data config; authorization hash riêng vẫn bind pin/record và mọi scope identities. Không có tùy chọn path/env/digest để caller thay trust source. Đây là application-level boundary, không phải authentication service hay bảo vệ trước arbitrary Python/filesystem modification.

## Exact partition và budget boundary

ExecutionPermit.verify nhận stage; partition_bindings derive expected contexts từ verified complete plan, không derive từ candidate FitSlice. Entry gồm evaluation level, fitting role, outer/inner fold IDs, source stage, data/target, ordered row/feature hashes, n_fitting và FitContext identity. Exact order/content/role phải khớp trước preprocessing hoặc estimator construction. Source-final bind toàn authorized source population; destination data không được dùng làm source slice.

Synthetic direct references dùng synthetic_reference_plan riêng, chỉ full genuine regenerated fixture, fixed stage L1:outer:reference; không nhận một split-hash string như partition authority. Synthetic factory không thể cấp research permit. FitBudget bắt buộc đúng task/caps/time identity trước preprocessing; missing/mismatched budget bị từ chối. Identical fitting contexts/preprocessing semantics vẫn giữ; không thay P0/P1/P2 hoặc core split plans.

## Budget lineage và measured use

| Ledger | Attempted | Successful | Failed | Pending | Cap remaining |
|---|---:|---:|---:|---:|---:|
| Original Task4, immutable | 496 | 480 | 16 | 0 | 4/500 |
| Explicit supplemental corrections | 260 | 252 | 8 | 0 | 0/260 |
| Cumulative Task4 | 756 | 732 | 24 | 0 | không gộp/reset quota |

All failed invocations là deliberately injected failing methods; supplemental2 finite convergence-warning fits, cumulative6. Supplemental phases: initial non-fitting0, full local124, full clean124, final local6, final clean6. Original496 không bị reset hoặc dùng lại allowance. Mọi attempt/finish pair có token/hashes/binding, resolved alpha, time, warnings/reason. Zero pending. Pre-dispatch validation không tính estimator invocation. New receipt partition_authorization khớp fitting identity; kiểm tra alpha mappings trên toàn260 receipts không có sai lệch.

Supplemental fit time3.514077800s/600s; cumulative historical adapter time10.058611198s (hai budget độc lập). Actual fixtures tối đa80×6, cap100×20. Fits serial,1 BLAS thread. Không đo peak RSS. Resource receipt đo cumulative Task4-owned scratch/public additions/ZIP dưới1GiB. Fit timer/check là dispatch guard theo summed elapsed, không hard-kill runtime của một invocation.

## Task5 contention prerequisite

Held-lock probe với hai FitBudget instances xác nhận contender bị FileExistsError trước reservation,0 attempts/fits; không stealing lock. Chưa có wait/retry/queue, nên không bảo đảm hai-worker progress. Trước khi bật2workers phải review/test serialized reservations hoặc bounded owner-safe contention handling và in-flight time accounting. Không redesign parallel engine tại corrections này. Receipt scanning cost tại scale NOT_MEASURED; đo ở Task5/6 trước tối ưu.

Không actual research preprocessing/fitting/predictions, smoke splits, training expansion, environment change hoặc Git publication. User/ChatGPT approval riêng vẫn bắt buộc trước Task5.
