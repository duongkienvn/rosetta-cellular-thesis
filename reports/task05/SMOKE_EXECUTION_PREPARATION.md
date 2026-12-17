# THESIS_TASK_05 — Smoke execution preparation

**PREFLIGHT_COMPLETE — preparation only; execution PENDING independent review.** Actual estimator.fit=0; actual preprocessing.fit=0; research predictions=0; issued research permits=0. Active registry vẫn rỗng; không stage/commit/push/merge.

LUAD-BBBC041-Caicedo; CP → GE; all197 approved QC-conditioned treatment rows; common1559 schema trước fold-local filtering; exact2 diagnostic-origin smoke targets `204587_at` (SLC25A14), `204808_s_at` (RXYLT1); L1 treatment-level; separate3 outer ×2 inner; P0. Lasso λ=.01/alpha=.01; Ridge λ=1/alpha=n_fitting; ElasticNet λ=.01, l1_ratio=.8/alpha=.01. Model seed20261219, split seed20261218; các solver settings khác giữ nguyên accepted v0.1.0. Đây là engineering settings predeclared, không optimized hyperparameters.

Workload nếu mọi unit thành công: 36 inner fits +18 outer refits=54;6 scalar model-target units;18 final outer states;1182 complete OOF predictions. Một candidate/model; không lựa chọn target/candidate bằng performance. Failure/inestimable outcomes giữ nguyên, không thay target/seed/grid hoặc silent retries. Kết quả smoke chỉ engineering verification, không biological causality hoặc independent validation.

Baseline được xác minh: branch develop, committed HEAD `4806155c1a9ee6e55c34db2696cd7193343d3a46`, exact tag v0.2.0, tracked/index clean trước preparation; initial untracked additions chỉ Task5 implementation. Package metadata vẫn0.0.1, khác Git milestone tag, không sửa. Final runner/test/reports là uncommitted additions theo yêu cầu không commit. Execution bytes được freeze bằng fingerprint và bundle manifest; commit identity không được giả định là đã chứa Task5.

Task2/Task3 loaders đã verify trusted manifests/receipts và matrix scientific content từ anchors độc lập do user cung cấp; không derive expected anchors từ candidate output. Full lineage locators và receipts trong private evidence. Task3 producer hashes là historical references, không current engine hash.

Final execution fingerprint: `d7e52546fe2e7297a51893c6c48db5f9bb21f60fdff4fb8ea6bfd7328efcf5cd`. Smoke plan scientific fingerprint: `828d9e1c28bf915ba1eb9e90b20cd49302ad708070e73eee830777b917d2f7a5`. Fingerprint dùng repository schema1: SHA256(canonical JSON của {fingerprint_schema:1,value:payload}); khác raw file SHA256 trong ZIP manifest.

Proposed approval record scientific fingerprints (CHƯA ACTIVE):

- `THESIS_TASK_05_SMOKE_V1_204587_at`: `fc5a32911d6b8e6251cd2b10943ee26272d8320f46a754d0192eaa307c5faa2b`; canonical record: `authorizations/204587_at.json`.
- `THESIS_TASK_05_SMOKE_V1_204808_s_at`: `7a4d680a20c6d018040671e84dab17d6196d9cd81be2d79932c69d7e48fa293e`; canonical record: `authorizations/204808_s_at.json`.

Mỗi scalar-target record bind cùng3 candidate identities, P0, exact dataset, target, split,9 ordered fit contexts, execution hash và54/600 caps. Có3 planned result units/target,9 fits/unit; tối đa27 fits/target trong declared runner. `max_fits=54` là shared task ceiling để permit/budget API equality pass; không phải54 riêng/target. Cả2 records cùng một instance FitBudget và một canonical ledger `.local/task05/execution/ledger`; không cộng thành108. Runner result unit list chính xác nằm trong private specification và được so sánh trước dispatch. Generic scalar permit capability không phải independent per-target27-fit quota; restriction27 đến từ fixed six-unit runner và no automatic resume.

Chỉ `.local/task05/preflight-v3/` là final proposal. Hai snapshots trước giữ nguyên: first resource probe lỗi WindowsPath/psutil (0 fits); v2 đã PASS nhưng được supersede khi hoàn thiện entrypoint deadline và durable worker identity. Split payload không đổi. Không dùng prior proposal hashes để pin.

Entry command sau independent review/pinning và explicit execution authorization: `.\.venv\Scripts\python.exe -m rosetta_thesis.task05 --execute`. Không chạy command này để fit trong preparation. Default entry và --execute đã được kiểm tra rejection bằng guarded in-process invocation; chưa có anchor nên reject trước preprocessing/construction. Runner không sửa approval registry.
