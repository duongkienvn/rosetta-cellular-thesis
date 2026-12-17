# THESIS_TASK_04 — Approval và Phase1 milestone

## Independent approval record — 2026-12-17

User đã xác nhận **ChatGPT independently reviewed và APPROVED Task4 cùng bounded corrections v2**. **Phase1 research infrastructure APPROVED; Task4 engineering scope COMPLETE.** Đây là ghi nhận approval do user cung cấp, không phải agent tự phê duyệt. P2-01, P2-02 và destination identity corrections đã được chấp nhận.

Independent review evidence do user báo cáo:

- ZIP CRC PASS; 234/234 manifest SHA256 PASS.
- 59/59 authorization regression tests PASS với estimator.fit disabled.
- All 756 original/supplemental fit-record checksum pairs verified; attempt identities unique, alpha mappings correct.
- 732 successful, 24 injected failures, 0 pending và 0 research fits.
- All 9 original states independently reconstructed; 153/153 saved predictions matched exactly.
- Final verification source/config/test hashes verified.

Original review bundles, producer receipts, original 496 và supplemental 260 fit records được giữ nguyên trong ignored storage. Supplemental engineering budget 260/260 đã hết; publication này không chạy estimator-fitting tests. Historical verification reports và các trạng thái CHANGES_REQUESTED/chờ review bên dưới được giữ như lịch sử trước approval này.

## Execution gates còn hiệu lực

`configs/authorizations/reviewed-approvals.json` vẫn có `approvals={}`. **Không actual research execution grant nào active.** Accepted protocol v0.1.0 và infrastructure approval không cấp quyền research fitting.

Task5 cần separately reviewed exact smoke execution records: dataset, targets, candidates, preprocessing arm, split/partition identities, execution identity và budget. Chưa tạo smoke splits, chưa kích hoạt grant, chưa bắt đầu Task5.

Two-worker progress vẫn **NOT_READY**: shared budget lock hiện fail-fast khi contention, chưa bảo đảm wait/retry hoặc in-flight time accounting. Initial Task5 smoke **có thể dùng một worker** như conservative execution-only restriction sau khi exact smoke records được review riêng. Điều này không đổi scientific objectives, grids, preprocessing, evaluation policies hoặc cấp quyền chạy ngay. Two-worker execution tiếp tục gated.

## Publication và milestone authorization

User đã yêu cầu commit/push Task4 lên origin/develop với commit message `feat: implement guarded scalar model engine and portable model states`, rồi kiểm tra main ancestor của develop trước fast-forward main và annotated tag `v0.2.0` (`Research infrastructure and model engine`). Không force push/history rewrite/destructive cleanup; stop nếu divergence, conflict hoặc unexpected remote state.

Record này ghi nhận approval và authorized procedure. Actual commit/branch/tag targets cùng push results được kiểm tra sau Git operations và ghi trong final milestone verification/private publication handoff; không tự đưa commit hash dự đoán vào commit của chính nó.

Scientific protocol v0.1.0, datasets/target panels, approved folds, numerical policies và source NCKH không thay đổi. Chỉ public independent implementation, tests, reviewed nonlocal configurations và lightweight engineering reports được publication; không private references, raw matrices, full predictions, weights, checkpoints, fit ledgers, bundles, secrets hoặc machine-local config.
