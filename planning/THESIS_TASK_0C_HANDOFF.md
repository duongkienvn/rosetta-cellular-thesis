# THESIS_TASK_0C — Standalone handoff để review

## Approval record — method contract v0.1.0

User đã xác nhận ChatGPT review và **APPROVED** scientific scope, protocol design, computational policy, roadmap16 tasks và34 scientific design decisions. **Method contract ACCEPTED tại v0.1.0; Phase0 COMPLETE, không cần Task0D.** Đây là ghi nhận approval do user cung cấp, không phải agent tự phê duyệt.

Actual thesis dataset fingerprints, selected target identities và fold assignments **chưa materialize**. Future conditional gates chưa được coi là resolved; diagnostic-pilot-driven amendments vẫn phải được review, version và lock trước locked89 evaluation. Không có authorization mặc định cho implementation, training, downloads hoặc full-scale experiments; các future tasks cần explicit authorization. Supervisor registration/title approval vẫn provisional. Historical private review bundle/evidence giữ nguyên trạng như snapshot trước approval.

## 1. Status và authorization

Task status: COMPLETE trong phạm vi planning/protocol finalization. **Toàn bộ34 Task0C scientific design decisions đã review và ACCEPTED tại method version v0.1.0.** Task0A/0B/0C và Phase0 được chấp nhận hoàn thành; implementation chưa authorize. Không cần Task0D. Branch develop, base c93f17c29a108272dbd801247818f7ed8e05b737; main giữ 9814bd632b2cd33e8453d990d533b76bd04bcbb5.

Không training/refitting, hyperparameter search, experimental permutations, dataset downloads, materialize thesis matrices/target panels/fold assignments, production implementation/refactor, stage/commit/push/merge hoặc bắt đầu Task1. Đã đọc full55 context/reports/tables/lightweight evidence files (~3MB); hash reading manifest giữ local-only. Không scan lại13.30GB. Installed sklearn1.9.1 API signatures được inspect không fitting; stable web docs1.10 chỉ tham chiếu formulations, không upgrade dependencies.

## 2. Proposed scope, RQs và independent contribution

Working title Vietnamese vẫn provisional, chưa xác nhận supervisor registration. Primary CP→GE, LUAD/LINCS, scalar Lasso/Ridge/Elastic Net. Independent contribution đề xuất là controlled generalization comparison, numerical robustness, coefficient/family stability, target-scale gates và reproducible independent implementation/persistence.12 collaborative NCKH scopes/results vẫn inherited foundation; không nhận thành individual thesis results. Generalization không phải topic hoàn toàn mới.

| RQ | Hypothesis / primary evidence |
| --- | --- |
| RQ1 within-dataset | Có conditional predictive information, mức độ khác theo cohort; pooled OOF R² trên matched P0 cases |
| RQ2 unseen perturbation | Group holdout có thể làm performance giảm; paired L1−L2 gaps, zero inner/outer gene/compound overlap |
| RQ3 regularization | L2/mixed penalties có thể đổi accuracy/failure/coefficient stability; Ridge/EN vs Lasso, không bắt buộc cải thiện |
| RQ4 transfer/numerics | Domain/scale/timing/extremes có thể giới hạn transfer; source-only matched controls và single-factor ablations |
| RQ5 associations | Một số family-level associations có thể bền hơn individual coefficients; eligibility/sign/cosine/family summaries, không causal |

TierA minimum gồm smoke2, diagnostic32, locked target-disjoint89; matched treatment/grouped evaluation; conditional bidirectional transfer với destination controls; hai numerical ablations trên32 core targets; coefficient stability. TierB là selected full978-target Level2 linear expansion hoặc ready supporting benchmarks. TierC gồm bounded MLP/PLS/null/sample-size sensitivity với approval riêng. CCA, advanced adaptation, new GE→CP không mandatory. Không mở sang RoleA independent batch correction, RoleC MoA fusion hoặc causal discovery. Model mới không cần thắng Lasso để thesis thành công.

## 3. Data và target-panel contract

Revalidate audited QC-conditioned LUAD197 treatments/69 perturbed genes và LINCS1140 compound-dose rows/511 compounds; không gọi copied historical freeze là thesis dataset mới. Treatment-paired assays, không same-cell measurement. Exact matching keys/crosswalks; negcon separate; duplicate/missing/conflicting identities fail. Không tự repair20 vs20.0 hoặc aliases. Eligibility dùng replicate QC của cả assays, nên prospective claims phải conditional.

P0 trong tất cả primary within/grouped/transfer controls bắt đầu chung1559 raw-normalized CP schema identities, rồi fit masks trong từng training partition. Historical291/1569/1347 representations giữ reference; native1783 là optional distinct arm.978 common uniquely mapped GE probe identities là universe. Actual data/target fingerprints materialize Task2; actual splits Task3; không tạo ở0C.

Target ranking chỉ dùng metadata: ascending SHA256 UTF-8 `rosetta-thesis-target-v1|20261217|probe_id`, tie lexical ID. Smoke ranks1–2; diagnostic ranks1–32; locked core ranks33–121 =89; robustness first32 core; optional model comparators first4 core; optional null first4 diagnostic. Không dùng R², predictability, outcome means/SD hoặc transfer scores. Nếu eligible universe<121, stop/review. Full978 expansion giữ diagnostic/core/other origin labels.

Diagnostic pilot có thể trigger predeclared inner-grid/resource gates. Amendments phải version/review trước locked89. Pilot không được gọi untouched confirmatory; disjoint targets vẫn correlated và dùng cùng biological units, nên locked89 là protocol-locked evaluation, không independent validation.

## 4. Evaluation, preprocessing và models

Default5 outer×3 inner. Level1 treatment groups sort bằng namespace SHA rồi round-robin; Level2 whole perturbed-gene/compound groups sort descending row count, tie SHA, greedy vào fold ít rows/groups nhất; inner chỉ dùng outer training groups. Level3 full-source3 group-aware inner folds rồi final source fit; destination chỉ transform/predict/score sau model seal. Split seed20261218, core model20261219, optionalMLP20261220, bootstrap20261221, optionalnull20261222. Structural gates fail có thể request3×3 fallback; không đổi folds/seeds để làm scores tốt hơn. No final splits generated at0C.

P0: CP inf→missing; fit missing fraction≤.05 và≥2 finite values; training median imputation; sample SD>1e−8 filter; training StandardScaler X/y. P1 chỉ thêm training-imputed quantile(.001,.999) clipping trước variance/scaling. P2 chỉ thay X scaler bằng median/IQR25–75 RobustScaler, zero-IQR scale1; y standard scaling giữ nguyên. Both source-only, same32 targets/folds/grids, không factorial search. No guarantee robust methods improve, no established near-zero-MAD root-cause claim.

| Model | Compact proposal | Settings / mapping |
| --- | --- | --- |
| Lasso | λ=[.0001,.001,.01,.1,1],H5 | alpha=λ;cyclic,max_iter20000,tol1e−5,warm_startFalse |
| Ridge | λ=[.0001,.01,1,100,10000],H5 | alpha=n_fitting×λ;solverSVD;scalar target selection |
| Elastic Net | same Lasso λ×r=[.2,.8],H10 | alpha=λ,l1_ratio=r;cyclic settings as Lasso |

Objective inner mean of3 finite fold R². Ties within1e−10 choose largerλ, EN then larger r, canonical params. Any invalid inner fit/score invalidates candidate; outer failure has no runner-up fallback. Finite warning fits retained/flagged;>5% convergence/cap warning incidence stops for review. Diagnostic≥20% searches at a λ boundary may propose one endpoint×.01/×100, only after reviewed amendment and revised counts. Core boundary hits are limitations, not automatic tuning.

## 5. Metrics, uncertainty và null

Primary per-target pooled OOF R² in supplied original units; per-model summary median across panel. Primary contrast summary is median_t(R²_new,t−R²_Lasso,t), not difference of marginal medians. Prespecified8 cells: Ridge/EN vsLasso×2datasets×2levels. Report gaps, control/ablation differences, full failure denominators, median-fold R² separately, RMSE/MAE/Pearson/Spearman/dispersion/source-mean baseline secondary. Treatment-weighted primary; group-total-weight1 sensitivity.

Training target constant when ptp≤1e−12×max(1,maxabs); held-out R² undefined when SST≤1e−12×max(1,Σy²), force_finiteFalse. No failed-target replacement or R²=0 imputation. Shared estimability masks; paired-complete-case metrics tagged conditional alongside full89 denominator. Paired valid coverage<95% in any primary case blocks superiority interpretation and triggers review.

2,000 paired group-bootstrap draws on saved predictions carry all treatment rows of sampled genes/compounds; same draws across models/targets/levels. Percentile2.5/97.5 intervals target paired panel-median functional. Undefined draws not redrawn; valid draws<95% means CI not estimable. These intervals condition on fitted predictions/cohort, omit training/selection uncertainty and do not make folds/GE targets independent biological replicates. No naive fold t-test, targetwise p-values or FDR; formal tests require a new pre-execution family/assumption/correction decision.

TierA mandatory null fits0. Optional Level1 broken-signal diagnostic:2datasets×4 diagnostic targets×3models×5outer×5repeats=600 fixed-settings fits; retuned counterpart12,600, approval riêng. Global row disruption does not preserve correlated groups; no formal exchangeability/model-comparison significance claim. No blanket grouped null for unequal sizes. Historical empirical q99+.2 remains only unchanged historical reference.

## 6. Transfer validity và matched controls

S0 computational alignment/finite pipeline; S1 statistical interpretation on supplied representations; S2 calibrated biological-level interpretation needs independently justified assay normalization/reference units/timing before transfer-score inspection. Current S2 NOT_VERIFIED. Both A549, but LUAD genetic vsLINCS chemical; GE96h vs24h, CP time unknown. GE SD-ratio median1.5525321493755126, range0.4138367263567856–6.120194288884065 is descriptive, not calibration.

Seal source tuning, masks, bounds/scalers/models before destination distribution/outcome access. If S2 unresolved, external R² remains conditional numerical diagnostic with prespecified correlations/dispersion/failure context; no destination GE-moment correction or metric shopping. Negative external R² is valid. Compare LUAD→LINCS against same-row/target/unit within-LINCS Level2 control, Level1 secondary; reverse uses within-LUAD controls. Source-within performance remains separate. Same universe/policy need not yield same empirical training mask; report differences.197 vs1140 sample-size confound remains; optional whole-compound-safe≤197 LINCS sensitivity needs separate approval.

## 7. Coefficients, persistence và resource policy

Mandatory real outer/source states include feature order/masks, filtered-vs-zero eligibility, imputers/bounds, X/y transforms, β/intercept, params/seeds/training IDs/environment/config/code/data/fold hashes. Numerical support threshold|β_z|>1e−8; conditional sign/Jaccard/cosine, zero norm undefined. Ridge dense support is not comparable sparse discovery. Family squared-L2 shares need cardinality/collinearity/unknown-admin coverage. β_original=syβ_z/sx, intercept adjusted by centers; clipped models are piecewise outside bounds. Five overlapping outer models don't prove independent replication or causality.

Numeric JSON/NPZ without pickle; real outer and final-source states retained, no default inner/null weights. Optional all-data inference models and optimizer continuation are separate objects. Current historical2MLP targets/18 unique states don't cover new paired protocol or all targets. Future deterministic held-out reconstruction uses atol1e−10,rtol1e−8, receipt before publication; current inference parity NOT_RUN.

Task0B hardware snapshot14physical/20logical CPU,~39.69GiB RAM,~145GiB free workspace, OpenBLAS20 default threads. Refresh before execution; initial2workers×1BLAS thread, later diagnostic scaling1/2/4. New runtime UNKNOWN; don't convert historical MLP25.245h lower bound into new linear/LINCS duration.

| TierA block | Exact nominal fits |
| --- | ---: |
| Smoke |54|
| Diagnostic within/grouped +external |40,320 +4,032|
| Locked89 within/grouped +external |112,140 +11,214|
| Two robustness arms32 within/grouped +external |80,640 +8,064|
| Total incl development, no mandatory null |256,464|

Upper bounds3,336 result units/12,228 successful final states; baseline payload files31,128 plus run metadata.64KiB numeric state scenario≈0.746GiB before metadata/extra transforms/outputs. Full978 Level2 total616,140 fits, incremental889targets560,070; optional MLP2,960/PLS1,040; supporting32 per ready dataset20,160 if5×3 valid. All are arithmetic proposals, not completed runs.

Proposed smoke10min/1GiB; diagnostic≤4h batches/5GiB; core/robust/external≤4h batches/20GiB aggregate; expansion separate40GiB reserve approval. RAM/disk/task-owned process guards,60s interruption grace, immutable-fingerprint resume; no arbitrary process kills, hidden hard-target deletion or canonical overwrite.

## 8. Acquisition, roadmap và remaining gates

Future Task11 proposal acquires exact6 CDRPBIO036+TAORF037 objects, total464,386,579 compressed bytes from Task0B verified metadata; refresh HEAD/ETag,size and localSHA256/bytes. Destination-owned ignored storage; no fullCDRP047/images. Post-acquisition schema/mapping/QC/group/replicate/time/scale audit determines actual population.131/36 potential QC IDs are not ready cohorts. Supporting absence never blocks valid core work. No downloads in0C.

Roadmap16 future tasks: T01 guards/contracts;T02 data/panels;T03 splits/preprocessing/metrics;T04 scalar engine/persistence;T05 authorized smoke;T06 diagnostic/protocol-lock;T07 core within/grouped;T08 matched transfer;T09 robustness;T10 stability;T11 supporting acquisition;T12 supporting benchmark;T13 full-target expansion;T14 bounded optional arms;T15 independent saved-output verification;T16 integrated handoff. Full19-field specs include all required scientific/implementation/test/budget/approval/bundle fields. Mandatory pathT01–T10,T15,T16; optionalT11–14 only reviewed completed outputs enter verification, never block mandatory completion.

34 decisions record alternatives, selected proposal, evidence, rationale, tradeoffs, limitations, proposed status and future gate. Task0C review đã accepted scope, cohorts/universe/panels,5×3 splits,P0/P1/P2,grids/ties/failure gates,8-contrast metrics/conditional uncertainty/null purpose,scale gates,stability/persistence,budgets and roadmap tại method version v0.1.0. Future conditional gates chưa được coi là resolved; materialization, implementation, downloads/fitting each need separate user authorization. No Task1 started.

## 9. Deliverables và review navigation

- [Final scope proposal](THESIS_SCOPE_FINAL.md)
- [Experimental protocol](THESIS_EXPERIMENT_PROTOCOL.md)
- [Compute/artifact policy](THESIS_COMPUTE_AND_ARTIFACT_POLICY.md)
- [Full roadmap](THESIS_MASTER_PLAN.md)
- [Decision log](THESIS_DECISION_LOG.md)
- [Verification receipt](task0c/VERIFICATION.md)
- Supporting protocol/grid/workload/null/acquisition/roadmap/specification/decision tables under planning/task0c/.
- Private ZIP: `.local/review-bundles/thesis-task-0c-review.zip`.
- Standalone master: `.local/review-bundles/thesis-task-0c-review/THESIS_TASK_0C_MASTER_REVIEW.md`.

All six required documents, tables, decision log, verification, lightweight evidence, index and SHA256 manifest belong in private review bundle. No raw datasets/weights/full checkpoints/secrets. Read final verification receipt for observed checks; don't infer execution from protocol proposals.

## Review clarifications — accepted v0.1.0

1. Incomplete outer-fold predictions không được báo pooled OOF R² như complete evaluation. Chỉ target có full planned outer-fold coverage, mỗi evaluation row đúng một prediction hợp lệ, mới có complete pooled OOF R². Target thiếu folds/rows phải có metric NA/incomplete và coverage/failure record; partial diagnostics không được relabel complete.
2. Bootstrap paired target set phải cố định trước draws. Nếu draw có undefined required target metric, draw của contrast đó là undefined; không tính lại panel median trên target subset còn finite, không thay target population hoặc redraw âm thầm. Báo số planned/valid/undefined draws và giữ existing95% valid-draw gate.
3. Ridge alpha=n_fitting×lambda trong **từng fitting partition**, gồm inner training, outer refit và final source fit; không dùng full-cohort n cho inner folds.
4. External test scores không được dùng để lựa chọn grids, representations hoặc hyperparameters. Diagnostic amendments phải review/version; protocol lock trước locked89 evaluation. Source-inner diagnostics không cho phép dùng external test feedback để chọn endpoint.
5. Independent thesis runtime không phụ thuộc Git-ignored inherited modules. Các modules đó chỉ là local references khi publication permission chưa verified, không là hidden execution dependency của published thesis results.

Clarifications làm rõ execution/interpretation invariants đã được review; không thay scientific parameters, grids, seeds, populations, thresholds, workload hoặc roadmap scope. Không tạo thêm scientific decision/task.
