# THESIS_TASK_0B — Technical readiness / debt

Task0A infrastructure/imports are usable locally; public clone deliberately lacks unpublished `_inherited`. Đây không là fully reproducible scientific implementation cho thesis. Task0B chỉ đề xuất dependency graph, không refactor/implement production experiments.

## Audit tất cả25 deferred components

Source locators below relative NCKH root; mọi item vẫn PUBLICATION_PERMISSION_NOT_VERIFIED. Suffix result paths dưới `work/role-b/results/`.

| Deferred component | Core need / dependency | Proposed action sau protocol review |
| --- | --- | --- |
| task7-methodology-sensitivity-2026-12-11/task7.py | Numerical/representation sensitivity | Reference expected behavior; independent bounded sensitivity runner after guards/data contract |
| task8-1-gene-grouped-cv-2026-12-11/prepare.py | Perturbation group crosswalk + grouped-plan validation | Independent exact identity mapping; no target-gene grouping; freeze only in later approved task |
| task8-1-gene-grouped-cv-2026-12-11/grouped_experiment.py | Group-aware inner/outer execution | Independent evaluator, leakage/coverage tests, explicit output ownership |
| task9-1-luad-lincs-transfer-2026-12-11/prepare_data.py | Schema harmonization / provenance | Separate names from semantic compatibility, no destination outcome-driven selection |
| same/transfer.py | Source-only external evaluation | Independent preprocessing/tuning contract; matched source/destination controls |
| same/lifecycle.py | Safe locks/checkpoints/run ownership | Destination guards first; don't reuse source absolute paths/process killing behavior |
| same/sensitivity/task9_5/sensitivity.py | Source-only bounds/alternate space | Reference to independent numerical tests; no canonical rewrite |
| task11-biological-interpretation-2026-12-11/annotate.py | CP families / probe mapping | Metadata implementation with explicit mapping versions/ambiguities |
| same/repeatability.py | Supporting reliability context | Reuse read-only summaries first, independently implement only if RQ needs it |
| same/analyze_biology.py | Redundancy/enrichment/explainability | Supporting scope, conditional on adequate state/association coverage |
| branch_b/tests/test_compare_luad_upstream.py | Matching/aggregation | Review pure fixtures and independently reimplement assertions |
| branch_b/tests/test_final_results.py | Saved-output integrity | Extract arithmetic checks after file/protocol binding |
| branch_b/tests/test_inspect_rosetta.py | Schema/identity | Independent malformed metadata/duplicate tests |
| branch_b/tests/test_lasso_parallel.py | Atomicity/resume | Destination-only fault/integrity fixtures, no legacy workers |
| branch_b/tests/test_lasso_v1.py | Legacy behavior | Separate non-training checks from explicit future parity fitting |
| branch_b/tests/test_luad_alignment.py | Exact matching | Ambiguous/discordant construct fixtures; no silent repairs |
| branch_b/tests/test_mlp_v1.py | Legacy reference | Optional, not prerequisite for linear core |
| branch_b/tests/test_mlp_v2.py | Fold/MLP behavior | Representative state-schema tests; future parity requires approval |
| branch_b/tests/test_mlp_v2_null.py | Null identities | Saved identity/threshold checks; no null refits now |
| branch_b/tests/test_mlp_v2_task2.py | Historical pilot | Reference-only for selected-population limits |
| branch_b/tests/test_mlp_v2_task3.py | Reverse pilot | Optional, not core CP→GE dependency |
| branch_b/tests/test_repeated_null.py | Null reproducibility | Independent RNG/coverage/arithmetic contracts; no experiment here |
| branch_b/tests/test_repeated_null_validation.py | Null integrity | Separate saved-output audit from fitting validation |
| branch_b/tests/test_reverse_lasso.py | Reverse direction | Optional secondary extension |
| branch_b/tests/test_shuffle_null.py | Permutation identities/metrics | Independent deterministic tests after Task0C null estimand decision |

Table covers10 deferred implementation sources +15 historical tests; read manifest decisions against actual source imports/functions. No wholesale test suite execution because it may fit/write in historical paths.

## Dependency ordering proposed

1. Dataset identity/provenance and output guards → input schema/metadata contracts → fold-local preprocessing plan.
2. Group crosswalk validation → fold isolation/coverage contract → common-space/matched-control design.
3. Independent scalar model/evaluation implementation → numerical/failure rules → checkpoint identity + persistence/reconstruction checks.
4. Non-training tests → separately approved fitting parity/smoke → performance-blind pilots → budget/validity review → approved core experiments.
5. Explainability requires saved feature order/units/states; broader association stability requires prespecified repeated partitions or independent cohorts, not just one saved fold. Optional MLP/reverse/PLS only after core.

This is dependency readiness, not dependency-aware Task0C master plan or frozen task schedule.

## Output guards và leakage requirements

All legacy runner defaults remain unsafe to call casually: arbitrary explicit output path could point into source. Before any future execution, resolve final paths including junctions; reject source/external roots and overlap with any input or canonical output; require experiment-owned destination directory; atomic exclusive publication; validate fingerprints before resume. `paths.py` helper is policy support, not OS-level read-only enforcement. Validate workers/child processes inherit destination paths; no dynamic sys.path/source runner import side effects.

Fit imputation, scaling, feature missingness/variance/selection and source bounds on fitting partitions according to reviewed protocol. Existing normalized/global-selected inputs are inherited preprocessing, not evidence of fold-local selection. Test inner folds independently: no gene/compound overlap at both levels, no repeated-dose leakage, no test outcomes for target/hyperparameter/policy selection. Explicit outcome-conditioned QC generalization limit remains even with correct local transforms.

Model/pipeline numerical tests should cover constant/near-constant targets, missing/inf/extreme inputs, undefined R²/correlation, conversion back to target units, selected-grid edge cases, convergence/failure reporting and output integrity. Identical protocol parity tests may be useful later, but no fitting/parity claim in0B. Changing global→fold-local selection is a new arm, not expected historical parity.

MLP detector correction: add future inventory schema coverage for coefs/intercepts/x_mean/x_scale/model_states with synthetic nested fixtures. Preserve original inventory receipts; current Task0B is targeted evidence/addendum only. Result checkpoints, estimator states and optimizer continuation must be separately typed.

## Long-term public reproducibility

Independent version-controlled thesis implementation from documented mathematical/protocol contracts, retaining attribution. Do not publish copied local uncommitted code unless rights verified. Upstream author code BSD-3-Clause and public data CC0 do not grant rights over collaborative NCKH modifications/results. [Upstream license declaration](https://github.com/carpenter-singh-lab/2022_Haghighi_NatureMethods#license), [Gallery license](https://github.com/broadinstitute/cellpainting-gallery/blob/main/LICENSE).

Public reproducible path should use verified public acquisition manifest, original profile checksums, executable independent package, explicit environment, synthetic fixtures and approved small non-sensitive outputs. Ignored modules can remain development references; they cannot be undocumented runtime requirements of published thesis claims. Keep publication permissions as a separate gate from scientific feasibility.

## Blocking decisions / validation

Core execution gated by Task0C protocol review, target panel rule, source-only feature/target-unit policy, group-aware uncertainty, null purpose and compute budget. Supporting datasets gated by identity/download approval and post-acquisition audit. Main remains at Task0A commit; no stage/commit/push, Task0C hoặc production refactor trong0B.
