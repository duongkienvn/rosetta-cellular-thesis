# THESIS_TASK_0C — Experimental protocol v0.1.0 — accepted method contract

## Approval record — method contract v0.1.0

User đã xác nhận ChatGPT review và **APPROVED** scientific scope, protocol design, computational policy, roadmap16 tasks và34 scientific design decisions. **Method contract ACCEPTED tại v0.1.0; Phase0 COMPLETE, không cần Task0D.** Đây là ghi nhận approval do user cung cấp, không phải agent tự phê duyệt.

Actual thesis dataset fingerprints, selected target identities và fold assignments **chưa materialize**. Future conditional gates chưa được coi là resolved; diagnostic-pilot-driven amendments vẫn phải được review, version và lock trước locked89 evaluation. Không có authorization mặc định cho implementation, training, downloads hoặc full-scale experiments; các future tasks cần explicit authorization. Supervisor registration/title approval vẫn provisional. Historical private review bundle/evidence giữ nguyên trạng như snapshot trước approval.

**ACCEPTED_METHOD_CONTRACT v0.1.0, NOT_EXECUTION_AUTHORIZATION.** No actual target identities, new dataset matrices hoặc split assignments được tạo ở0C. Method contract đã accepted; materialization hashes là later artifacts. Diagnostic amendments có separate approval/version gate.

## 1. Data contract và populations

Modeling unit: one exact treatment-level arithmetic mean per assay, paired by perturbation identity, không same-cell multiomics. Core starting eligibility follows audited historical QC-conditioned identities: LUAD197 treatments/69perturbed genes, LINCS1140 compound-dose treatments/511compounds. Re-derive/validate từ read-only public/source profiles, không xem historical scores; don't blindly copy matrices as new thesis freeze. Existing matrix hashes chỉ historical reference.

LUAD key CP x_mutation_status ↔ GE allele; gene groups qua validated Metadata_NCBIGeneID/crosswalk, không predicted GE target. LINCS CP Metadata_pert_id_dose ↔ GE pert_id_dose; compound Metadata_pert_id validated against mapping. Exact strings; no case/alias/dose20↔20.0 repair silently. negcon controls excluded from fitting/scoring, retained separate reference; positive-control-like treated constructs kept theo existing eligibility unless explicitly amended.

Reject duplicate plate-well records, conflicting treatment-group maps, missing IDs, duplicate feature/probe columns, unverified one-to-many mappings. Replicate aggregation là equal-weight mean per treatment/assay trên fixed input lineage; CP nonfinite→missing before means, all-missing aggregate stays missing (no GE imputation). GE nonfinite fails target/data gate. Controls never inserted as extra independent samples. Reproduction of historical frozen means must report lineage/float tolerance; mismatch requires stop, not overwrite source.

QC rule remains published strict RepCor>Rand90Perc in both assays, exact matched identity; missing/nonfinite QC correlations don't pass, don't substitute imputed correlations. This conditions eligibility on outcome reproducibility; unseen-perturbation claims remain conditional. GE target labels finite/nonconstant within fitting partitions required; do not globally exclude hard targets using test variance/performance.

Three representations: H0 historical globally selected/filtered291/1569/1347 spaces (reference only); P0 thesis common raw-normalized **schema universe1559 exact names**, ordered lexicographically Unicode code-point (ASCII identifiers presently), metadata/probe identities only; native1783 spaces optional TierB distinct arm. Primary E1/E2 and E3 all start same common1559 universe for control comparability. Empirical feature masks differ by fitting partition under same rule and are saved. No full-destination missingness/variance filter; schema intersection from pre-audited headers is an explicit metadata-level transductive assumption, not outcome adaptation.

GE universe:978 exact common probe identities, unique pinned probe→gene map; canonical gene symbols/aliases annotate, never collapse targets silently. Data contracts freeze names/rules, actual file bytes/order/cohort/mapping hashes materialize in Task2. If revalidation fails, no scientific training until reviewed correction. Supporting datasets have separate readiness gate and cannot inherit131/36 as observed population sizes.

## 2. Performance-blind panels / adaptive development boundary

Seed namespace `rosetta-thesis-target-v1`, seed20261217. Later rank eligible probe IDs by ascending SHA256 of UTF-8 `namespace|seed|probe_id`, tie lexical probe ID; no R², predictability, outcome means/SD, transfer results or enrichment. Eligibility only declared schema/mapping contract; fitting/scoring failures stay denominator, not replacement draws. No stratification in primary rule.

Diagnostic pilot ranks1–32, smoke ranks1–2 of that pilot. Locked core ranks33–121 =89 target-disjoint IDs; robustness subset first32 of this core, optional comparator/null subset first4 under same order. Full978 expansion labels diagnostic-origin, locked-core-origin and remaining-origin separately. Never relabel diagnostic targets as untouched confirmations. If universe<121, stop/review target policy, don't shrink silently. No ranking/IDs actually computed at0C.

Diagnostic32 may guide predeclared grid-boundary/convergence/resource gates. Changes after seeing pilot scores invalidate any untouched-confirmatory description of pilot; locked89 gives target-disjoint protocol-locked evaluation, **not independent validation** because targets correlate and same biological units are reused. All978 expansion is expanded descriptive evidence, not978 independent hypothesis tests. Full raw pilot OOF scoring restricted to diagnostic registry; no exposure to locked target test outcomes before lock.

## 3. Evaluation levels / split algorithm

Default5 outer×3 inner, model-comparison fits share saved assignments. Split seed20261218, model seed20261219; namespaces include dataset, level, outer-fold and version. Fresh split function specified independently of sklearn version:

- Level1: treatment IDs are groups even if one row each. Sort by SHA256(`splitnamespace|seed|dataset|level|outer_or_inner|treatment_id`), assign round-robin to K folds. All records of same treatment together. Inner same rule on outer-train IDs, namespace includes outer fold.
- Level2: groups perturbed gene(LUAD)/compound(LINCS). Sort descending treatment-row count, tie by namespace SHA256(group ID), then lexical ID. Assign each complete group to fold with minimum current row count, then minimum group count, then lowest fold index. Inner repeat only outer training groups with outer-fold-specific namespace. No outcome stratification or reassignment using target variance.
- Level3: source tuning3 group-aware inner folds via Level2 rule over full source training cohort; fit final source model after tuning and predict all fixed destination rows. Destination labels/features distribution do not tune model/masks/bounds/scalers or target calibration. Separate exploratory adaptation would need new protocol/approval and is outside TierA.

Structural gates before fits: unique IDs/order; no outer/inner row overlap; inner train∪validation exactly outer train; outer tests exact once coverage; zero Level2 group overlap; ≥5 rows/outer test,≥2 groups in grouped validation/test,≥20 fitting rows; sufficient3 inner groups and no empty folds. Inspect group/row sizes. If5×3 fails structural gates, predeclared3×3 fallback is **review-gated**, documented without test-score selection. If outcome variance fails, mark inestimable; don't search folds until scores improve. Unequal folds retained; no dropping TP53 fold or post hoc reweighting.

Required split artifacts: generator/version/code hash, seeds/namespace, treatment/group mapping hashes, ordered IDs, outer/inner index sets, group counts and overlap/coverage assertions. Only later tasks materialize them. Historical9×5 remains immutable for exact legacy reuse; no paired historical claim after switching to5×3/common1559/fold-local processing.

## 4. P0 preprocessing and bounded ablations

On **each inner fitting partition** (and again outer-train/source-full refit): numeric float64, CP ±inf→missing with warning/count; compute missing fraction, retain columns≤.05 missing with at least2 finite values; fit median imputer on retained training values; optional clipping step only for P1; remove sample SD≤1e−8 after imputation/clipping; scale X with training StandardScaler(ddof0), y with training StandardScaler. No missingness indicator/redundancy selection in primary arm. Reject empty feature mask, nonfinite fitted parameters/transformed inputs, or unreconstructable transforms. Do not drop held-out rows or zero-fill overflow invisibly.

P0=no clipping+standard scaling. P1=identical P0 except training-imputed X quantile bounds(.001,.999), linear interpolation, clipping before variance/scaling; destination only applies source bounds. P2=identical P0 except X RobustScaler(median,25th/75th percentiles,unit_variance=False); y scaling remains standard. Record raw zero-IQR dimensions; deterministic zero-IQR scale set1, no divide-by-zero; report incidence, don't imply robust scaling fixes extremes. All source-only. No simultaneous clipping+robust scaling arm in minimum scope.

E4: P1 and P2 on first32 locked-core targets,2 datasets×Levels1/2 and two external directions, all3 core models; same partitions/target units/metrics/grids as P0. P0 counterparts reused only exact matching experiment fingerprints. Masks can differ as a downstream consequence of the sole intervention, explicitly report counts. No data-dependent clipping threshold sweep or selecting primary representation from external performance. Near-zero MAD remains plausible explanation, not established root cause.

Training target constant if ptp(y_train)≤1e−12×max(1,maxabs(y_train)); fail that fitting/target unit. Held-out R² undefined if SST≤1e−12×max(1,Σy²), force_finite=False; MAE/RMSE still reported if predictions finite. These are new protocol definitions, not retrospective edits to legacy tolerances. Scientific numeric failure/undefined unit accounting remains visible.

## 5. Models / compact grids / deterministic selection

Scalar target objective on standardized training X/y. Fit intercept=True, positive=False. λ denotes sample-normalized regularization:

- Lasso: (1/2n)||y−Xβ−b||²+λ||β||1; λ=[1e−4,1e−3,1e−2,1e−1,1] (H5), sklearn alpha=λ.
- Ridge: (1/2n)||y−Xβ−b||²+(λ/2)||β||²; λ=[1e−4,1e−2,1,1e2,1e4] (H5); sklearn alpha=n_fitting×λ, recalculated for each inner/outer/source fitting partition. solver='svd', max_iter=None,tol=1e−5; no empirical automatic solver switch.
- ElasticNet: (1/2n)||residual||²+λr||β||1+λ(1−r)||β||²/2; same5 Lasso λ ×r=[.2,.8] (H10); sklearn alpha=λ,l1_ratio=r.

Lasso/EN: selection='cyclic',max_iter=20000,tol=1e−5,precompute=False,warm_start=False,copy_X=True,random_state20261219 (cyclic deterministic; record resolved params). No warm-start path/order shortcuts in primary implementation. Ridge multi-output batching allowed only after algebraic/numerical equivalence test for **target-specific** selected λ/transform; no shared target-averaged tuning objective. Otherwise scalar fits.

Selection objective arithmetic mean of3 finite inner validation R² (equal fold weighting). Candidate invalid if any fitting/prediction/inner score nonfinite/undefined. Finite convergence-warning fits remain candidates but warning/dual gap/cap recorded. Max objective wins; scores tied within absolute1e−10 choose larger λ (stronger regularization), EN then larger r, then canonical parameter serialization. Outer/source refit failure doesn't fall back to runner-up. Fold/site failures have typed records, never fabricate predictions.

Diagnostic gate: if ≥20% successful searches for a model/dataset hit one λ grid boundary, optional single extension ×.01 at lower edge or ×100 at upper edge; retain original candidates. EN can extend both r variants, no extra r exploration. No rerun of stored test scores to choose bounds. Review pilot inner-selection/failure/resource receipts; any extension requires versioned approval before locked89, new arithmetic/budget, rerun diagnostic results labeled adaptive. If warning-cap hits>5% fits, stop/review solver cap/tolerance; no automatic change. Locked-core boundary hits are reported limitations, not automatic expansion.

Endpoint trigger is evaluated per diagnostic dataset/level and reported for every case. At most **one new λ endpoint per model globally** may be proposed: among qualifying edges choose the higher pooled hit fraction across all diagnostic within/grouped successful outer selections for that model; exact tie chooses lower edge. External scores/selections never resolve this choice. EN extends both existing r values at that one λ, so max H6/6/12; no simultaneous lower-and-upper extension or iterative grid-growth loop. Optional extension still needs approval, not automatic application.

Bounded MLP uses exact comparable historical evidence first;2targets/18saved states only enable that original fold inference, not new paired5×3/common-space baseline. New optional4-target MLP12-grid historical architecture/settings must run under declared thesis transforms/splits and be labeled new protocol. PLS optional scalar targets,components[1,2,5,10] constrained to training rank in every fitting partition; scale=False inside already scaled pipeline, max_iter500,tol1e−6. If component unavailable in any inner fit, candidate invalid consistently, never clamp silently. Both require separate approval and budget. No production model implemented at0C.

Formulations checked against [Ridge API](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html), [ElasticNet API](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.ElasticNet.html); local installed1.9.1 signatures inspected without fits. Web stable1.10 is contextual documentation, not a dependency upgrade.

## 6. Metrics / paired families / uncertainty

Primary per-target pooled OOF R²=1−Σ(y−ŷ)²/Σ(y−mean(y_all_eval))², original supplied target units, never clip negative values. Model/case summary median across fixed panel target R²; retain mean/quartiles, target/row coverage. Secondary median of outer-fold R² reported distinctly; RMSE,MAE, Pearson, Spearman, source/train-mean baseline skill and prediction SD/observed SD. Undefined/near-constant correlations explicit; row alignment exact. Inner objective differs pooled outer endpoint intentionally.

Primary model-comparison family: Ridge−Lasso,EN−Lasso ×LUAD/LINCS×Level1/2=8 cells, all reported. Generalization gap L1−L2 per target/model/dataset; external minus matched Level2 destination-control R² per target; E4 P1−P0/P2−P0 separately. Never select model/target/family by favorable score or rank test targets. Treatment-weighted pooled metrics primary; group-weighted sensitivity uses each biological group total weight1 and group-weighted target mean/SSE/SST; treatment CV still preserves groups as uncertainty clusters even when train/test gene overlap is legitimate for Level1.

Primary contrast summary explicitly median_t(R²_new,t−R²_Lasso,t), **not** difference of independently computed medians. Generalization/ablation/control contrasts likewise compute paired per-target differences first, then panel median. Report per-model marginal summaries separately. Bootstrap interval targets this paired-median functional on fixed paired-evaluable targets.

Target estimability masks based only on target values/split definition are shared across models, recorded before model comparison. Model failures never redefine population: report full89 denominator, successful-target count, per-model attempted/failed fits/rows and paired-complete-case metrics with explicit intersection. If paired valid coverage<95% of planned targets in any primary case, no summary superiority claim; stop for validity review. Missing cases not replaced or assigned arbitrary R²=0. No formal significance requirement.

Uncertainty:2,000 prespecified group-bootstrap draws (seed20261221), resample perturbed genes/compounds with replacement and carry all evaluated treatments per sampled group, same draws/models/targets per dataset. Recompute metrics/gaps on fixed saved predictions and fixed paired target set; median across panel then2.5/97.5 percentiles. No bootstrap target identities independently. Undefined bootstrap metrics remain undefined, not redrawn; if valid draws<95%, report CI not estimable. This is conditional on fitted predictions/observed cohorts, excludes training/partition/model-selection uncertainty and isn't independent biological replication. L1/L2 gap uses aligned outcomes and same cluster draws; across-dataset CIs remain separate. No independent-fold t-test, targetwise p-values, FDR or global significance from8 descriptive intervals.

Primary family is prespecified protocol-locked evidence; target-disjoint core does not overcome correlated-target/pilot cohort dependence. Formal tests/multiple-testing not in TierA; adding them requires family/exchangeability/multiplicity amendment before execution. No post hoc equivalence/noninferiority claim without predefined margins/power.

## 7. Target-scale gate / controls / transfer claim hierarchy

Gate S0 computational: exact978 IDs/mappings, fixed1559 input schema, aligned units/row identifiers, finite transformations/predictions or typed failures. Can calculate supplied-representation metrics only.

Gate S1 statistical supplied-representation interpretation: provenance of each GE product/transforms/reference controls documented, output units/reference state and96h/24h timing explicit, no destination outcome recalibration. Current Task0B evidence permits **conditional numerical diagnostic**, not equivalence of absolute scales. GE SD ratio median1.5525321493755126 (range.4138367263567856–6.120194288884065) neither proves nor repairs compatibility.

Gate S2 calibrated biological-level interpretation: independently documented compatible assay normalization/reference/units and relevant timing/estimand justification before inspecting transfer outcomes, or independent outcome calibration/validation design under separately approved exploratory arm. Current S2 **NOT_VERIFIED**; dataset labels alone insufficient. If unresolved, external R² remains conditional diagnostic, Pearson/Spearman/dispersion/failure metrics prespecified secondary evidence, no calibrated biological-level/deployment claim. Negative external R² is valid; no metric switch after results.

Before E3 scoring, seal source model, hyperparameters, fitted masks/bounds/scalers and target-scale gate record. During source fit never access destination feature distributions/outcomes (header-only universe already declared). Destination transform/prediction/scoring then audited phases. Source mean baseline computed using source train y, not destination mean calibration. Destination y mean only enters mathematically declared R² denominator as evaluation, never predictions.

LUAD→LINCS: within-LUAD source diagnostic separate; within-LINCS Level1 andLevel2 controls predict same fixed LINCS evaluation rows/targets/units. LINCS→LUAD symmetric. E3-vs-Level2 destination is primary control contrast;Level1 context secondary. Controls use same universe/fit-rule/selection objective, not necessarily identical realized train masks or sample sizes. Freeze destination controls before comparing external outcomes; do not choose comparator representation from results. Document actual mask overlaps. Source197 vs1140 sample-size confounding remains; optional deterministic LINCS197-row **whole-compound-compatible** sensitivity may be impossible at exact197 without group fragmentation: use largest ≤197 whole-group budget and report actual size after approved rule, never select samples using outcomes.

## 8. Null purpose / exchangeability

TierA uses training-mean baseline + paired cluster uncertainty, **no mandatory permutation fits**. Historical empirical q99+.2 retained only for unchanged historical reference, not targetwise p-values/FDR or a universal thesis predictability criterion. No new binary predictable labels unless separate calibrated definition approved.

Optional diagnostic chance audit only: first4 diagnostic targets,Level1,two datasets×three models×5outer×5repeats =600 fixed-hyperparameter refits; use real outer-selected settings and same train partitions, seeded global target-row signal disruption namespace20261222. It is deliberately broken-signal diagnostic, **not exchangeability-valid significance/model-comparison calibration** in allele/compound-correlated cohorts. Fully retuned counterpart12,600 fits, separate approval, not default. No null weights saved; result identity/scores/predictions if needed audit. No null runs at0C.

Level2 unequal groups: no blanket global treatment permutation or naive equal-size whole-group shuffle claimed valid. Formal grouped null requires separate hierarchical/residual/size-matched generative assumptions and calibration design; defer rather than invent p-values. Fixed-null data-informed settings don't replay selection. Model comparison answered by prespecified paired metrics/conditional intervals, not formal permutation superiority.

## 9. Coefficient/family stability (mandatory E5)

Persist every successful real outer model. β_z relates transformed/scaled X to standardized y; for P0, β_original=sy×β_z/sx, intercept_original=my+sy×b_z−Σβ_original×mx. P2 use median/IQR centers/scales. P1 coefficients describe clipped/imputed inputs only; outside clipping bounds raw X relation is piecewise, no unrestricted linear biological claim. Feature order/masks are binding. Record filtered/not-eligible vs eligible-zero separately; zero support threshold |β_z|>1e−8 prespecified numerical convention, not significance.

For each target/model/dataset/level: eligibility frequency, selection frequency conditional on eligible folds, pairwise Jaccard supports for Lasso/EN, sign consistency conditional on eligible nonzero coefficients (defined only≥2 such folds), cosine similarity on intersection eligible feature space (zero norm undefined), and β_original magnitude distributions. Ridge support is generally dense; report norms/cosine, not compare its near-all support as superior discovery. Fold estimates dependent and trained on overlapping rows; no independent-fold p-values. Five folds are limited stability evidence, not resampling reproducibility proof.

Family parser fixed before results: CP compartment×measurement family, channel metadata where unambiguous; unknown/admin features separate. Per-fold family L2 norm share Σβ_z² within family /Σβ_z² over eligible features; zero total norm undefined. Group/cardinality and correlated-feature redundancy reported; normalized shares are relative contributions, not causal importance. Compare across P0/P1/P2 on same32 subset with explicit eligible-feature denominators; no forcing masks/zeros to align. Across datasets associations exploratory due domain/scale, no “stable across all biology” claim. No new feature-family refitting in TierA.

P2 uses IQR units whereas P0 uses SD units: do not directly subtract their β_z magnitudes/family shares as if standardized units were identical. Cross-arm coefficient similarity uses the intersection eligible in both arms and the same-fold **P0 training-only reference** effect vector β_original×sd_X,P0/sy,P0, derived from persisted training transforms, no new fits. Report native-scale within-arm summaries separately. For P1 this vector describes slopes inside clipping bounds, not global raw-X effects; report clipped fractions and this piecewise limitation. Missing/filtered coefficients remain NA rather than forced zero.

## 10. Required artifacts / scope boundaries

Every execution has unique ID, config/protocol version, data/feature/target/fold hashes, seeds, environment/threads, model resolved settings, fitting partition identity, selected candidate scores, convergence/failure logs, predictions/observed rows and metric definitions. State/reconstruction and compute limits in [artifact policy](THESIS_COMPUTE_AND_ARTIFACT_POLICY.md). Original historical outputs immutable; no ignored inherited package as public runtime dependency.

All34 Task0C scientific design decisions đã accepted tại method version v0.1.0; future conditional gates vẫn chưa resolved. Data validity/scale/pilot uncertainties have explicit gates; no unspecified choice is delegated to future test performance. [Decision log](THESIS_DECISION_LOG.md) owns amendments; [master plan](THESIS_MASTER_PLAN.md) orders implementation and authorization.

## Review clarifications — accepted v0.1.0

1. Incomplete outer-fold predictions không được báo pooled OOF R² như complete evaluation. Chỉ target có full planned outer-fold coverage, mỗi evaluation row đúng một prediction hợp lệ, mới có complete pooled OOF R². Target thiếu folds/rows phải có metric NA/incomplete và coverage/failure record; partial diagnostics không được relabel complete.
2. Bootstrap paired target set phải cố định trước draws. Nếu draw có undefined required target metric, draw của contrast đó là undefined; không tính lại panel median trên target subset còn finite, không thay target population hoặc redraw âm thầm. Báo số planned/valid/undefined draws và giữ existing95% valid-draw gate.
3. Ridge alpha=n_fitting×lambda trong **từng fitting partition**, gồm inner training, outer refit và final source fit; không dùng full-cohort n cho inner folds.
4. External test scores không được dùng để lựa chọn grids, representations hoặc hyperparameters. Diagnostic amendments phải review/version; protocol lock trước locked89 evaluation. Source-inner diagnostics không cho phép dùng external test feedback để chọn endpoint.
5. Independent thesis runtime không phụ thuộc Git-ignored inherited modules. Các modules đó chỉ là local references khi publication permission chưa verified, không là hidden execution dependency của published thesis results.

Clarifications làm rõ execution/interpretation invariants đã được review; không thay scientific parameters, grids, seeds, populations, thresholds, workload hoặc roadmap scope. Không tạo thêm scientific decision/task.
