# Source repository audit — Thesis Task 0A

Snapshot: 17/12/2026, Asia/Bangkok. Source tìm bằng sibling discovery; không clone remote thay local.

| Identity | Evidence |
| --- | --- |
| Source | `nhanta/gene-rna-protein`, đúng HTTPS remote |
| Branch / HEAD | `branch_b` / `41285d934f19c30a6c5226df0a4b135c44788f7e` |
| Initial status | Dirty: 1 modified tracked file, 4 intent-to-add paths (worktree A; cached diff empty), 64,312 untracked paths |
| Destination | `duongkienvn/rosetta-cellular-thesis`, `main` |
| Initial destination HEAD | `c75da3f19b84260c946c884f79de448386350542` |
| Initial destination files | README/.gitignore tracked; `.idea/` untracked; independent history |
| Canonical local handoff | `work/role-b/results/task12-final-research-handoff-v2-2026-12-14/` |

Không thấy canonical handoff mới hơn trong local results; Master Context audit 17/12 vẫn trỏ V2. Không fetch nên không kết luận remote state. Đã đọc Master Context, V2 README/metrics/registry/claims/scope/verification/delivery, Task10.4, Task7/8/9/9.5/11, SPLIT_PLAN, TODOS và slides outline; Task9.4 kiểm tra bổ sung.

HEAD không đại diện uncommitted scientific state. Raw status, absolute paths, metadata baseline và dependency inventory nằm ignored `.local/task0a/`; migrated files có SHA256 riêng. Không sửa source staging.

## Components và debt

- Preparation: inspect_rosetta, compare_luad_upstream, prepare_luad; identity/metadata checks, workbook parser, strict QC intersection, arithmetic means và provenance. Reverse preparation giữ filter riêng.
- Models: Lasso/constrained sklearn MLP v2, nested folds, grids/scalers, null và atomic/checkpoint/parallel utilities trong local-only dependency closure.
- Gene grouped: Task8 GroupKFold 9 outer/5 inner theo perturbation gene ở cả hai levels; source reference, runner adaptation deferred.
- Compound grouped: Task9 source tuning dùng source groups, compound với LINCS; không suy ra general-purpose thesis compound evaluation.
- External: source-only imputation/variance/scaling, harmonization giữ reference; runnable adaptation deferred.
- Numerical: Task9.4 audit, Task9.5 four-target safeguards là sensitivity, chưa phải thesis protocol.
- Engineering: configs/seeds/fingerprints/locks/resume có nhưng coupled historical layout; không chạy lifecycle hoặc resume.
- Biology: annotation, CP family parsing, repeatability/redundancy/enrichment giữ reference; chưa migrate runnable closure.
- Tests: historical suites có fitting/filesystem coupling nên chỉ giữ reference. Tests Task0A mới chỉ non-training.

Không thấy project LICENSE ở root/project directories đã kiểm tra; dependency license không phải project grant. Public remote không tự cấp quyền tái công bố local uncommitted materials. Mọi inherited file: PUBLICATION_PERMISSION_NOT_VERIFIED; không thêm license.

Debt: monoliths/default paths, artifact-dependent runners, partial fitted-state persistence, historical version variation, external normalization lineage và data/publication rights. Không migrate Role A/C implementation, datasets, predictions/checkpoints, weights, caches hoặc `.git`.
