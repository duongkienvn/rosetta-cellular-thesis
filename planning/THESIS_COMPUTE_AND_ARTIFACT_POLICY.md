# THESIS_TASK_0C — Compute, persistence và artifact policy

## Approval record — method contract v0.1.0

User đã xác nhận ChatGPT review và **APPROVED** scientific scope, protocol design, computational policy, roadmap16 tasks và34 scientific design decisions. **Method contract ACCEPTED tại v0.1.0; Phase0 COMPLETE, không cần Task0D.** Đây là ghi nhận approval do user cung cấp, không phải agent tự phê duyệt.

Actual thesis dataset fingerprints, selected target identities và fold assignments **chưa materialize**. Future conditional gates chưa được coi là resolved; diagnostic-pilot-driven amendments vẫn phải được review, version và lock trước locked89 evaluation. Không có authorization mặc định cho implementation, training, downloads hoặc full-scale experiments; các future tasks cần explicit authorization. Supervisor registration/title approval vẫn provisional. Historical private review bundle/evidence giữ nguyên trạng như snapshot trước approval.

**ACCEPTED_METHOD_CONTRACT v0.1.0; future run authorization vẫn riêng.** Counts là exact nominal arithmetic theo compact grids H5/5/10, không measured training results hoặc wall-time guarantees. Default5outer×3inner. No execution at0C.

## Workload registry

Within/grouped fits = D×E×T×A×K×Σ(3H+1); Σ(3H+1)=63. External final-source fits =2×T×A×63. Reused controls/metrics/coefficients don't add fits when full identities match. [WORKLOAD_PLAN.csv](task0c/WORKLOAD_PLAN.csv) gives every row's dataset/target/fold/grid/arm counts, real model result/state upper bounds. [NULL_BUDGET.csv](task0c/NULL_BUDGET.csv) separates optional null purpose.

| Execution block | Nominal fits | Real result units | Saved final states upper bound |
| --- | ---: | ---: | ---: |
| Smoke2,1dataset/level,3×2,one candidate/model |54|6|18|
| Diagnostic32 within/grouped |40,320|384|1,920|
| Diagnostic32 external |4,032|192|192|
| Locked89 within/grouped |112,140|1,068|5,340|
| Locked89 external |11,214|534|534|
| Robust32,2ablations,within/grouped |80,640|768|3,840|
| Robust32,2ablations,external |8,064|384|384|

TierA all listed blocks total**256,464 fits**,3,336 model-target result units,12,228 outer/source states (if all successful). Sum includes development and no mandatory null. If scale/pilot gates prevent external block execution, preserve NOT_RUN reason and gate receipts; do not count attempted as completed. Optional diag external32 released only after source tuning/grid decision lock, and cannot select grids/representation from destination test scores.

Compact diagnostic within40,320 vs Task0B illustrative205,440 fits; reduction is grid-budget choice, not measured speedup. Review-gated max single-endpoint extension gives H6/6/12, revised diagnostic within48,000 fits; this is a nonadditive revised scenario, not always extra48,000. Explicit recomputation required for all later affected stages if grid changes. C89/external/E4 workload table otherwise refers unchanged20-candidate-sum contract.

TierB Level2 full978 total616,140 fits; additional889targets560,070 fits after exact reuse of89 locked core **for that unchanged Level2 arm**. Diagnostic32 overlaps full universe but must be rerun under locked protocol where needed and keep diagnostic-origin labels. Supporting32 per ready dataset20,160 within/grouped fits under5×3, no promised grouping/target availability. Optional MLP4×2datasets×2levels×5×(3×12+1)=2,960; scalar PLS4-grid counterpart1,040. Optional transfer for those comparators requires separate counted scope. Optional fixed diagnostic null600 fits; fully retuned12,600, not both by default, no formal significance claim.

## Historical resources và measurement policy

Task0B measured14 physical/20logical CPU,42,619,097,088-byte RAM (~39.69GiB), snapshot free workspace~145GiB; OpenBLAS20default threads. Availability must be rechecked before every run; omit identifiers/private paths from public receipts. Historical full LUAD bidirectional MLP+null25.245h is a recorded primary batch lower bound, not linear/LINCS runtime estimator. New linear runtime UNKNOWN.

After authorized smoke, measure1/2/4 worker scaling on identical **diagnostic** task identities, never train extra core targets for hardware tuning. Start2workers×1 BLAS thread; increase to4 only if deterministic results, memory/headroom and throughput improve. Measure per-target/model wall/CPU/peak RSS, setup/serialization/verification time, successful and abandoned fits; distinguish summed worker time vs session elapsed. Store numerical thread backend/version and actual worker settings.

## Budget gates / interruption

Proposed caps, not forecasts: smoke10min/1GiB; diagnostic pilot up to4h per batch and5GiB storage, initially2workers; locked-core/robust/external batches each≤4h, aggregate reserved output20GiB; expanded separate reviewed budget initially40GiB reserve. No full-scale run automatically authorized by protocol approval; task-specific user approval includes fit count/version/upper limits and hardware snapshot.

Require available RAM≥8GiB and free disk≥planned remaining output+10GiB before dispatch; stop dispatch if available RAM<6GiB, free disk<10GiB or own process tree RSS>24GiB (initial own-worker limit6GiB). Check at least every30s, source input lock not acquired because read-only; no source output dirs. Per-target task soft wall cap30min: checkpoint complete jobs, mark remaining pending/active interrupted; don't score partial OOF as complete. Hard termination only task-owned verified child processes after grace60s; never kill legacy/source jobs or arbitrary Python processes. Dispatched fits aborted count separately; no hidden deletion.

Finite predictions but excessive convergence warnings (>5% fits) or paired coverage<95% triggers review, not automated solver/target changes. Runtime budget exhaustion means safe resume under same science fingerprint or explicit NOT_RUN/incomplete, not evidence of scientific failure of a model. Retries only I/O/transient infrastructure under logged same identities, max2; convergence/numerical failures not retried with new settings silently.

Resume verifies exact dataset/target/features/folds/preprocessing/model/selection/grids/seed/environment-version identity, code version and manifest. Atomic exclusive per-job publication with checksum validation and owner/heartbeat locks in destination-owned run directory. Changed scientific config gets new experiment ID; canonical results never overwritten. Environment differences require documented new run, not forced acceptance. Uncommitted/dirty code hash recorded; canonical science runs should use reviewed implementation version. No auto commit required/authorized.

## Persistence schema and file-count policy

Each model-target-evaluation-case result unit stores result.json (metrics/inner scores/warnings/failures/bindings) + predictions.npz (row order/probe identity, observed/predicted arrays; allow_pickle=False). Each successful outer/source-final estimator stores numeric state.npz + state.json metadata. Thus successful-payload upper baseline files=2R+2S; run-level config/environment/data/fold/target manifests add explicitly counted overhead, bounded allowance100 files/block. Failure units keep result.json/failure trace without fake state/prediction artifacts. No actual result files produced in0C.

TierA baseline files2×3336+2×12228=31,128 plus metadata/verification/locks/logs; package homogeneous summaries/Parquet rather than thousands of redundant CSV copies. R/S are upper-bound successful units, not guaranteed saved models. Per-fold source preprocessing can be referenced by checksum/shared schema if **mathematically identical across targets**; y scalers/selection still target-specific. Inner candidate weights and null-model weights not retained by default.

Real state must include β/intercept or all MLP layer arrays; full original schema/order; every missingness/variance mask and filtered-vs-zero flag; median imputer/bounds; X/y centers/scales/variance; RobustScaler quantiles and zero-IQR convention; selected hyperparameters/resolved solver settings; target ID; seed/RNG contract; training/held-out IDs or bound index+ID digests; data/fold/code/config/environment fingerprints; warnings/convergence; scalar objective/units. Source-final model distinct from outer-fold states and optional all-data inference model. Don't infer optimizer continuation from an estimator. Optional optimizer state only with separate restart objective/schema/RNG/step buffering policy; not needed for linear inference.

Reconstruction before publish: load numeric state with no object/pickle, validate shape/dtype/checksum/finiteness and masks, reconstruct original-unit predictions for deterministic held-out rows (first/middle/last plus full small test partition when feasible), compare saved estimator predictions at atol1e−10,rtol1e−8; report max absolute/relative error and expected clipping behavior. Tolerance failure blocks state/scientific publication, not silently rescale predictions. Reconstruct metrics from saved OOF independently using SSE/SST/row identities; verify leakage/fold/target origins. Historical MLP18-state receipts remain prior evidence; new implementation reconstruction must be actually run in later tasks.

Storage scenario p1559: coefficient,median,mean,scale,variance five float64 vectors +boolean mask≈63,919bytes/state, ~62.4KiB before feature IDs/JSON/other arrays. Reserve64KiB numeric payload per state,12,228states≈0.746GiB; actual masks/JSON/clipping/metadata and duplicated preprocess can multiply this. OOF numeric rows2levels×(197+1140)×89×3≈713,958 predictions (~5.71MB float64 only), before observed values/IDs and robustness/development outputs. No precision downgrades to fit budget. Actual bytes measured after smoke/pilot replace estimates by recorded scenarios, never claim pre-run exact storage.

## Retention/publication policy

Keep all final real outer/source states needed for E5/inference and reconstruction receipts; scored predictions/errors, negative results and failure/selection summaries are retained. Runtime/temp/lock artifacts distinguish complete/interrupted runs. Large matrices/weights/predictions remain destination-owned ignored storage; approved small aggregate reports/manifests/figures may be tracked after review. No secrets, private paths or unapproved inherited content in Git.

Dataset inputs remain external read-only or authorized destination raw storage; no links/junctions to source outputs. Numeric JSON/NPZ schema portable, no pickle. Pin dependencies and attribution; public runtime cannot depend on ignored inherited modules. Every task ends standalone handoff + private ZIP/master/reports/evidence/verification/SHA256 manifest; user/ChatGPT review before commit/push, develop only, main merge at approved milestones.
