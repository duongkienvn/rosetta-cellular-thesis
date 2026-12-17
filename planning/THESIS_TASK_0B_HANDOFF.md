# THESIS_TASK_0B — Research Scope & Dataset Feasibility Audit handoff

## 1. Executive summary / status

**COMPLETE trong authorized feasibility-audit scope.** Triển khai trên `develop` từ Task0A commit `9814bd632b2cd33e8453d990d533b76bd04bcbb5`; `main` giữ cùng commit. Không training/refit, hyperparameter search, permutations, fit preprocessing, freeze thesis data/splits, large download, stage/commit/push hoặc Task0C implementation.

Đề xuất minimum thesis: CP→GE, LUAD/LINCS, Lasso/Ridge/Elastic Net, treatment/grouped evaluation, matched within-source/within-destination controls và bounded numerical/transfer analysis. Full978 targets, all-dataset MLP, reverse direction/domain adaptation không bắt buộc. Success không đòi model mới thắng Lasso.

Các findings quyết định scope: (a) source data available không đồng nghĩa scale/semantics compatible; (b) full CDRP047 khác bioactive036; (c) Task0A MLP detector bỏ sót schema, thực tế có18 unique representative fold states; (d) supporting QC potential cohorts nhỏ; (e) multi-model/full-scale/null tuning có thể tạo hàng triệu fits.

## 2–3. Dataset evidence và dimensions

Source NCKH vẫn local/read-only; original profiles, existing frozen matrices, QC workbook, pinned mapping metadata và canonical artifacts được inspect. Search chỉ trong known source data/Role B download storage, configured roots và sibling projects; không kết luận absent toàn máy. Full exact path/hash diagnostics nằm ignored `.local/task0b/`; public [source-relative dimensions table](task0b/DATASET_DIMENSIONS.csv).

| Measured local product | Well rows | Numeric features | negcon wells | Exact noncontrol treatment IDs |
| --- | ---: | ---: | ---: | ---: |
| LUAD CP normalized |6144|1783|320|593|
| LUAD CP selected |6144|291|320|593|
| LUAD GE |4232|978|8|528|
| LINCS CP normalized |52223|1783|3264|9394|
| LINCS CP selected |52223|1212 union|3264|9394|
| LINCS GE |27837|978|1485|8369|

Exact raw noncontrol overlaps:LUAD525,LINCS6984. Duplicate plate-well pairs0; no missing raw match keys. Retained LUAD197 rows, CP291→GE978 forward; reverse CP1569; transfer LUAD197×1347 and LINCS1140×1347 with978 common GE. All GE/LUAD frozen matrices finite; LINCS transfer CP2664 nonfinite values. Existing cohort QC uses both modalities and global representation; no new thesis cohort frozen.

Retained wells LUAD CP1768/GE1576; LINCS CP5628/GE3343. Retained replicates min/median/max LUAD CP8/8/64,GE8/8/8; LINCS CP2/5/5,GE2/3/4. LUAD16 plates each assay; LINCS136 raw CP/75 GE,121 CP plates in QC cohort. Both A549; **GE LUAD96h vs LINCS24h**, CP timepoint NOT_VERIFIED. Retained LINCS doses0.04–3.33 across five recoded doses; precise dose-unit/recoding equivalence requires review. Raw20 vs20.0 keys are not automatically repaired.

Raw selected LINCS1212→119 via descriptive≤5% nonfinite rule; only43 of228 selected common names survive that LINCS rule. Raw normalized CP common1559 differs historical1347 after inherited LUAD filtering. Whole-file LINCS CP max≈2.42e19, existing transfer max4e18; absolute extremes/near-zero variance depend feature universe. No new exclusion/normalization policy chosen.

Missing datasets: CDRPBIO-BBBC036-Bray, TA-ORF-BBBC037-Rohban profiles not found locally. CDRP-BBBC047-Bray is full parent collection, not equivalent to CDRP-bio. Workbook-only both-QC intersections:bioactive131,TA36,fullCDRP3; these are potential IDs, not verified missing-dataset model populations. Public paper expected dimensions differ raw schemas; never substitute paper counts for measured file shape.

## 4. Grouped CV feasibility

LUAD197→69 perturbation genes,39 singleton groups,median1,max26 (TP53); LINCS1140→511 compounds,234 singletons,median2,max5 dose rows. Retained maps have0 ambiguous/missing groups/duplicate treatment IDs. Grouping uses perturbed gene, not predicted GE target. Existing LUAD9×5 gene plan is historical evidence; candidate3/5/9 outer and3/5 inner have adequate counts but actual balance/target-variance diagnostics remain later gate. No new fold assignments generated. Unequal LUAD groups/TP53-only holdout affect fold-median weighting; multi-dose leakage must be prevented at both levels.

## 5. Compatibility / matched controls

978 common GE probe-style targets with unique pinned probe→symbol mapping,0 duplicate/ambiguous rows. Raw normalized CP common1559; historical transfer1347; selected common228. Exact ordered lists/hashes local-only `compatibility-identities.json`; common names don't establish common acquisition/normalization units.

Within-LUAD FEASIBLE computationally; within-LINCS CONDITIONALLY_FEASIBLE due missing/extreme inputs; both transfer directions CONDITIONALLY_FEASIBLE for a reviewed numeric prediction diagnostic, **deployment/biological interpretation of absolute external R² gated by unresolved target scale/time/normalization lineage**. Do not normalize destination GE to improve external scores. Candidate secondary metrics can describe rank/association and bias but do not establish calibrated levels. Metric choice must be predeclared.

For LUAD→LINCS, compare external predictions on same LINCS rows/targets/units to within-LINCS control; within-LUAD source performance is separate diagnostic. Reverse transfer uses within-LUAD destination control and separate within-LINCS source diagnostic. Shared representation, metric/preprocessing policy and nested tuning must be comparable.197 vs1140 source sample size also confounds transfer contrasts; optional size sensitivity requires approval.

All12 ordered cross pairs +4 diagonals of intended four dataset identities evaluated in [compatibility matrix](task0b/DATASET_COMPATIBILITY_MATRIX.csv). Pairs involving absent profiles BLOCKED availability, scientific semantics NOT_VERIFIED; not required execution scope. U2OS supporting vsA549 core shifts cannot be ignored.

## 6. Baseline reuse decisions

37 canonical registry rows classified in [reuse matrix](task0b/BASELINE_REUSE_MATRIX.csv). Exact unchanged legacy Lasso/fullMLP/grouped results/calibration may DIRECT_REUSE locally without retraining; this is historical evidence, not new thesis output. Any cohort/feature/fold/tuning/scale change makes fair paired baseline REFIT_REQUIRED. Selected/sensitivity/engineering context generally HISTORICAL_REFERENCE_ONLY; unrun matched-within/reverse/full-target transfer rows NOT_APPLICABLE. Saved Task9 predictions permit RECOMPUTE_METRICS_FROM_SAVED_PREDICTIONS only under unchanged meaningful sample/scale definitions; no scientific metrics recomputed here.

Original Lasso NumPy2.2.3/pandas3.0.0 vs fullMLP2.5.4/3.1.0 means environment equivalence cannot be claimed. Config/fold/input fingerprints and target populations remain traceable through [fingerprint table](task0b/BASELINE_FINGERPRINTS.csv) and private original protocols. Pooled OOF R²/fold median/null estimands remain distinct; no empirical threshold claimed FDR.

## 7. MLP state reconciliation

**INVENTORY_DETECTOR_MISSED_STATE_SCHEMA / STATES_PRESENT_AND_LOCATED.** Found top-level `model_states`, numeric `coefs`/`intercepts` plus `x_mean`/`x_scale`,`y_mean`/`y_scale`, activation and output activation. Canonical targets `203379_at` CP→GE and `Cells_Texture_SumAverage_ER_10_0` GE→CP have9 states each,18 unique. Four physical files include hash-identical preparation copies;36 fold copies are not36 independent models. Canonical two checkpoint files25,750,078 bytes; none duplicated into thesis.

Current targeted hashes match Task10.4 inventory; layer/scaler dimension checks pass. Historical coverage/scientific verification and source `common.py:state_of/reconstruct` explain18-fold reconstruction. Current numerical reconstruction NOT_RUN, no training/source runner import/unpickle/full13.30GB scan. Fold inference possible in original bound feature space; optimizer state unavailable; weights are not direct validated feature importance. Other MLP targets lack complete fitted states. Original Task0A audit preserved with authoritative addendum in [trained-model inventory](../docs/migration/TRAINED_MODEL_INVENTORY.md).

## 8–9. Models / computational budget

Minimum Lasso/Ridge/ElasticNet; supporting PLS; MLP representative/optional; regularized CCA deferred without a distinct predictive/source-only justification. Candidate ranges and costs are proposals, no models implemented. Fair comparisons must use common data/splits/preprocessing/scoring/failure accounting; multi-output shortcuts can change tuning objective and need review.

Measured machine14 physical/20 logical CPU cores,~39.69GiB RAM,~24GiB available and~145GiB workspace free at snapshot; OpenBLAS20 default threads. Propose2–4 workers ×1 BLAS thread initially, no guarantee. Exact environment/resources in computational document; no identifiers/public personal paths.

Illustrative regularized scenario H28/13/65,K5,I3,two datasets/two evaluations:32-target panel205,440 real fits +20,544 external fits;89-target panel571,380 +57,138;978-target panel6,278,760 +627,876. Fixed-null10 repeats adds19,200/53,400/586,800 respectively; fully retuned null multiplies real work10×. This supports reduced-grid diagnostic pilots before large searches, not automatically running those grids.

Historical full LUAD bidirectional MLP/null1,627,533 nominal fits, measured primary wall lower bound~25.245h; not full project runtime and not transferable wall guarantee to LINCS. Two-dataset/two-evaluation full CP→GE MLP historical9×5×12 scenario2,147,688 real fits, before nulls. No training benchmark here.

Persistence proposal: outer/source-final/all-data model states separate result/optimizer checkpoints; store numeric parameters, full transforms/feature order/partition/config/environment identity and reconstruction receipt. Default no inner/null weights. Linear estimated~54KiB/model numeric payload; shared preprocess can reduce duplication. Large MLP state JSON can consume manyGiB. No framework implemented.

## 10–11. Scope / acquisition

Minimum: two core datasets, bounded performance-blind targets, three regularized models, treatment/grouped/matched controls, conditional transfer and numerical validation, limited association stability. Expanded: full linear targets or one supporting cohort if justified. Full MLP×all datasets, general domain adaptation, GE→CP and CCA optional. No RoleA independent correction benchmark or RoleC MoA fusion; no causality/exact reproduction claims.

Verified S3 ListObjects/HEAD: CDRPBIO036 normalized CP298,314,116 +selected112,143,618 +GE24,681,738 bytes; TA normalized26,199,482 +selected1,049,962 +GE1,997,663. Proposed total464,386,579 bytes. Six AWS dry-runs pass; actual profile bytes downloaded0. Optional TA curated34,392,817 bytes available, not needed duplicate by default. FullCDRP curated~2.98GB not proposed. Download authorization and post-acquisition audit remain later gate; no images.

## 12. Technical debt / blockers

All25 Task0A deferred items mapped in technical readiness. Prerequisites: explicit destination/output/input-overlap guards before legacy runners; independently version-controlled data/evaluation/model implementation; source-only/fold-local transforms; stronger group leakage/failure tests; fingerprint-safe resume/persistence; separate saved-output and future fitting parity checks. Public reproducibility cannot depend silently on ignored modules.

Blocking decisions for execution: target/representation/metric/scale/null/control/budget protocol; supporting profile availability and036 identity confirmation. No blocker to completing audit with explicit missing-data limits. Public upstream data/code declarations don't authorize local collaborative modifications/results: inherited permissions remain pending. New docs contain sanitized storage/schema/planning metadata; private supplement holds exact paths/full existing scientific context.

## 13–14. Review decisions / Task0C recommendations

Review priorities, target-panel construction independent of prior scores, group-aware uncertainty/fold counts, handling of outcome-conditioned QC, source-only representation/missingness and unit estimand, matched controls, numerical-sensitivity boundary, null purpose/cost and model-state coverage. Decide whether to authorize supporting data bundle; no downloads here. Then Task0C can build dependency-aware master plan/final protocol. Task0B has not frozen those choices or started Task0C.

## 15. Supporting files / verification

- [Scope draft](THESIS_SCOPE_DRAFT.md)
- [Dataset audit](THESIS_DATASET_FEASIBILITY_AUDIT.md)
- [Baseline audit](THESIS_BASELINE_REUSE_AUDIT.md)
- [Computational feasibility](THESIS_COMPUTATIONAL_FEASIBILITY.md)
- [Acquisition plan](THESIS_DATA_ACQUISITION_PLAN.md)
- [Technical readiness](THESIS_TECHNICAL_READINESS.md)
- [Supporting tables directory](task0b/): dimensions, grouping, common spaces, compatibility,37 baseline decisions, fingerprints, workload and exact download objects.
- Private standalone review: `.local/task0b/THESIS_TASK_0B_PRIVATE_REVIEW.md` (ignored, not for public Git).

Verification receipt will be recorded in `task0b/VERIFICATION.md`: current Git branch/main integrity, source status/metadata/hashes, document/table consistency, non-training tests, safe public candidates, no staged changes. Read that receipt for observed final checks; don't infer checks from this plan text.
