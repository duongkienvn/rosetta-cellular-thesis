# Thesis Task 0A — standalone handoff cho ChatGPT review

## 1. Executive summary

Đã khởi tạo nền tảng đồ án độc lập và selectively migrate local Role B foundation. Không training, permutation, dataset download, stage, commit hoặc push. Task0B chưa bắt đầu. Toàn bộ inherited content chưa xác minh quyền publication được giữ ignored/local-only; public checkout chỉ có infrastructure và sanitized documentation/provenance.

## 2. Source status

Source `nhanta/gene-rna-protein` được tìm ở sibling của destination. Branch `branch_b`, HEAD `41285d934f19c30a6c5226df0a4b135c44788f7e`; dirty gồm 1 modified tracked path, 4 intent-to-add paths (worktree A, cached diff empty), 64,312 untracked paths. Không checkout/fetch/pull/stash/clean/reset. HEAD không đại diện đầy đủ local scientific snapshot; dùng file-level SHA256 cho migrated artifacts. Raw status và personal paths chỉ nằm `.local/task0a/`.

Canonical handoff local mới nhất: `work/role-b/results/task12-final-research-handoff-v2-2026-12-14/`. Master Context audit 17/12 vẫn xác nhận V2. Source directories có V1/V2, không thấy integrated handoff mới hơn. Không suy ra trạng thái remote.

## 3. Destination status

Remote đúng `duongkienvn/rosetta-cellular-thesis`; branch `main`, initial HEAD `c75da3f19b84260c946c884f79de448386350542`. History độc lập, không copy `.git`. Existing `.idea/` giữ nguyên và ignore. Changes chưa stage/commit/push.

## 4. Final architecture

```text
AGENTS.md README.md .gitignore pyproject.toml requirements-snapshot.txt
configs/
  local.example.toml       public template
  local.toml               ignored machine config
  experiments/task0a.toml  no new scientific protocol
data/README.md manifests/datasets.json
src/rosetta_thesis/
  __init__.py __main__.py paths.py provenance.py
  _inherited/             ignored, 11 adapted legacy modules
tests/test_foundation.py
scripts/inventory_models.py
experiments/ results/ reports/ figures/ thesis/  documented ownership
references/nckh/REFERENCE_MANIFEST.json
references/private/nckh/   ignored originals and research evidence
docs/research-context/NCKH_CONTEXT.md
docs/migration/
  SOURCE_REPOSITORY_AUDIT.md MIGRATION_MANIFEST.csv MIGRATION_REPORT.md
  TASK_0A_VERIFICATION.md TRAINED_MODEL_INVENTORY.md ARTIFACT_POLICY.md
planning/THESIS_TASK_0A_HANDOFF.md
.local/task0a/             ignored baseline/inventory/verification evidence
```

## 5. Migrated foundation

11 local-only modules: inspect_rosetta, compare_luad_upstream, prepare_luad, prepare_ge_to_cp, cp_to_ge_lasso, cp_to_ge_lasso_parallel, cp_to_ge_mlp, mlp_v2, ge_to_cp_lasso, evaluate_shuffle_null, evaluate_repeated_null. Closure được tính qua AST local imports, không copy toàn branch_b. Includes inspection/identity/QC/aggregation, frozen dataset loading, model construction/evaluation, nested folds, null summaries, hashing và atomic/checkpoint primitives.

76 byte-preserving reference copies: original selected modules, context, V2 README/metrics/registry/claims/scope/verification/delivery, Task10.4 headline tables/report, Task7/8/9/9.5/11 methodology reports, historical tests và dependency files. Tổng 87 copied/adapted files, 1,810,484 bytes. Manifest phân biệt original copy và adapted mapping của cùng source.

## 6. Exclusions/deferred components

25 deferred components: 10 experiment-specific source scripts và 15 historical test files. Grouped/compound splitting, harmonization/external transfer, numerical sensitivity và biological interpretation có source reference nhưng chưa runnable adaptation. Không mang historical experiment clutter vào public reusable package. Không copy raw/frozen matrices, predictions, checkpoint trees, weights, caches, environment, .git hoặc Role A/C implementation. Các directories và original locators vẫn tham chiếu read-only.

## 7. Data management

Environment variables ROSETTA_NCKH_ROOT/ROSETTA_DATA_ROOT hoặc ignored local TOML. Public manifest chứa relative paths. `open_input` chỉ binary read; output helper resolve paths và giới hạn destination storage. Không tạo symlink/junction. Direct legacy APIs vẫn đòi caller tuân thủ read-only policy; không gọi historical runner trong Task0A.

Availability CLI xác nhận LUAD upstream/frozen, LINCS-Pilot1 downloads, QC workbook và LUAD/LINCS metadata. CDRP-bio/TA-ORF không tìm thấy trong inspected storage; không kết luận absent toàn máy. Không feasibility audit, tải data hoặc đổi scientific filtering.

## 8–9. Environment và dependency inventory

Đã tạo Python 3.13.5 `.venv` riêng, editable installation và pytest. Direct dependencies pinned: NumPy 2.5.4, pandas 3.1.0, SciPy 1.18.1, scikit-learn 1.9.1, PyArrow 26.0.0, threadpoolctl 3.7.0, psutil 7.2.2, Matplotlib 3.11.2. Transitive pins trong requirements-snapshot.txt, loại editable personal path. Source installed metadata là căn cứ cho direct pins; không claim môi trường tương đương mọi historical run. Không TensorFlow/PyTorch/GPU frameworks; source/global environment giữ nguyên.

## 10. Scientific behavior

Không đổi defaults, alpha grids, random seeds, fold strategy, scaling, QC, missing-value rules, target population, R² hoặc empirical cutoffs. Adapt sibling imports thành package-relative, gồm một lazy import trong parallel finalizer; REPO anchor đổi sang destination. Scientific function/class AST comparison được kiểm tra riêng với import normalization. Không claim numerical training parity.

Legacy MLP là sklearn constrained scalar MLP; native early-stop subset chia sẻ scaler statistics trong fit training partition. External inner-validation/outer-test rows không vào fit; không khẳng định internal holdout có independent scaling. Grouped và external protocols chỉ reference, không freeze thành thesis protocol.

Canonical metrics/scope đã đối chiếu actual repository evidence; unpublished values chỉ giữ private snapshot. Local review supplement: `.local/task0a/RESEARCH_REVIEW_PRIVATE.md`. Không tái tính/thay historical results. Twelve completed NCKH scopes không là completed thesis experiments.

## 11. Verification

9 deterministic non-training tests đã pass: external path safety/read-only stream, checkpoint roundtrip/tampering/exclusive publication, R² fixture, nested fold coverage/isolation/rejection, model defaults/construction không fit, strict QC/exact identity/aggregation, migration hashes và linear-q99 strict null threshold. Dependency check pass; availability CLI hoạt động. Xem TASK_0A_VERIFICATION.md để biết complete commands, final preservation evidence và NOT_RUN checks.

11 adapted modules import được. Original reference bytes và adapted destination hashes được kiểm tra. Source baseline theo dõi 67,387 files (size/mtime), Git status trước/sau byte-identical; không có migrated source hash mismatch. Metadata không phải full byte hash của mọi multi-GB dataset; không claim full disk byte identity.

## 12. Trained model và experiment artifacts

Yêu cầu bổ sung đã tích hợp vào `docs/migration/TRAINED_MODEL_INVENTORY.md`. Inventory phân biệt result checkpoints, serialized estimator candidates, Lasso coefficients/intercepts, MLP weights/biases, preprocessing, optimizer, selected hyperparameters, OOF/null scores và folds. Các saved runs có exact paths/counts/bytes, khả năng inference/importance, baseline reuse và retrain requirements. File-level inventory giữ ignored `.local/task0a/`.

Không đồng nhất result resume với fitted model/optimizer resume. Historical Lasso/MLP chính thường lưu scores/predictions/selected settings và partial scaler diagnostics; những thứ đó không đủ infer sample mới. Task9.5 có 16 numeric Lasso states đủ schema cho source-fitted inference và coefficient analysis trong đúng feature space; không phải serialized sklearn objects. Kiểm tra dimensional schema không là inference numerical parity test. Không retrain model nào.

## 13–15. Publication, limitations và blockers

PUBLICATION_PERMISSION_NOT_VERIFIED áp dụng mọi inherited item. Không project license grant được xác minh; không thêm license. Public README phân biệt collaborative foundation và independent work. Private content không có trong Git candidate files hoặc package distribution. Không credentials/personal absolute paths trong trackable docs.

Không có blocker cho initialization/local non-training review. Blockers cho public redistribution: permissions/ownership/data terms chưa xác minh. CDRP-bio/TA-ORF availability unresolved cho future feasibility. Legacy grouped/transfer/biology runnable refactor, deeper scientific testing và normalization lineage vẫn là debt. Historical fitting tests không chạy; training/parity/permutation/full-scale explicitly NOT_RUN.

## 16–18. Review decisions và readiness

Sẵn sàng để user/ChatGPT review Task0A trước Task0B, không đồng nghĩa approve/start Task0B. Cần review publication boundaries, acceptable legacy reuse, missing dataset availability và scope của feasibility audit. Sau đó mới thiết kế thesis-specific protocols ở Task0B/0C. Không chọn Ridge/Elastic Net/PLS/CCA, null strategy hay target population mới trong task này.

Read cùng SOURCE_REPOSITORY_AUDIT.md, MIGRATION_MANIFEST.csv, MIGRATION_REPORT.md, TASK_0A_VERIFICATION.md, TRAINED_MODEL_INVENTORY.md, NCKH_CONTEXT.md, REFERENCE_MANIFEST.json và AGENTS.md. Detailed private numerical evidence phải được review local hoặc chia sẻ có chủ ý; không đưa vào public Git.

## Final inventory totals và acceptance

Task status: COMPLETE trong authorized local initialization scope. Read-only inventory: 67,372 physical files, 13,298,423,091 bytes (~13.30 GB), 90 storage groups và 95 saved record directories; zero JSON parse errors. Có 18 coefficient/intercept JSON records: 16 Task9.5 main states + 2 smoke records. Tất cả 18 dimensional schemas pass. Không tìm thấy MLP weights/biases, optimizer states hoặc serialized estimator candidates. Ba ZIP/NPZ central directories đã kiểm tra, không có serialized estimator members; NPZ gồm four null-display arrays. 22 Parquet metadata schemas được đọc, không load full tables. Legacy atomic checkpoint exclusive-publication test cũng pass; không training.

Mọi required documentation outputs đã tạo; không blocker cho local review. Pending public redistribution permission và missing datasets không được xem là authorized task tiếp theo. Dừng tại Task0A.
