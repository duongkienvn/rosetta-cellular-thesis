# THESIS_TASK_0C — Dependency-aware master research plan

## Current approval — Task4 / Phase1 APPROVED (2026-12-17)

User xác nhận ChatGPT independently reviewed và **APPROVED Task4 cùng bounded corrections v2**. Task4 engineering scope COMPLETE; **Phase1 research infrastructure APPROVED**. Đây là external approval được ghi nhận, không phải agent tự approve. Xem [approval record](../reports/task04/APPROVAL_AND_PHASE1_MILESTONE.md).

No actual research execution grant active; reviewed-approvals.json vẫn rỗng. Task5 NOT_STARTED và cần separately reviewed exact smoke execution records. Two-worker progress NOT_READY; initial approved Task5 smoke có thể dùng **one worker** như conservative execution-only restriction. Không đổi scientific protocol v0.1.0, objectives, grids, preprocessing hoặc evaluation. Không tạo smoke plans/grants từ approval này.

Original/supplemental engineering ledgers và historical review bundles/producer receipts được bảo toàn. Publication/Phase1 milestone Git operations được user authorize riêng trong approval này; không tự authorize future research execution. Các Task0C statements dưới đây ghi lịch sử tại thời điểm method freeze, không phải current implementation status.

## Approval record — method contract v0.1.0

User đã xác nhận ChatGPT review và **APPROVED** scientific scope, protocol design, computational policy, roadmap16 tasks và34 scientific design decisions. **Method contract ACCEPTED tại v0.1.0; Phase0 COMPLETE, không cần Task0D.** Đây là ghi nhận approval do user cung cấp, không phải agent tự phê duyệt.

Actual thesis dataset fingerprints, selected target identities và fold assignments **chưa materialize**. Future conditional gates chưa được coi là resolved; diagnostic-pilot-driven amendments vẫn phải được review, version và lock trước locked89 evaluation. Không có authorization mặc định cho implementation, training, downloads hoặc full-scale experiments; các future tasks cần explicit authorization. Supervisor registration/title approval vẫn provisional. Historical private review bundle/evidence giữ nguyên trạng như snapshot trước approval.

**ACCEPTED_METHOD_CONTRACT v0.1.0.** Roadmap T01–T16 is a specification for future independently authorized tasks, not execution authorization. No Task1 started. Each task stops for user/ChatGPT review and private bundle; commit/push only after approval plus request. Develop workflow; main merge only explicitly approved milestone.

## Dependency milestones / completion

M1 infrastructure+data+evaluation+model/persistence: T01→T02→T03→T04. M2 smoke→diagnostic→protocol-lock: T05→T06. M3 primary scientific evidence: T07→T08→T09→T10. M4 scientific verification→integrated handoff: T15→T16. T11 supporting acquisition can branch after T01 only under separate download approval and never blocks core. Optional T12(afterT11,T04,T06),T13(afterT10),T14(afterT10) require their own readiness/budget approvals; T15 includes any **completed** optional outputs, not an obligation to run optional branches.

Minimum defensible thesis complete when mandatory T01–T10,T15,T16 are accepted, matched within/grouped comparison/state/stability verification valid, and transfer/numerical limitations and failed/blocked arms are recorded according to protocol gates. Invalid primary evaluation can't be waived silently. Biological-scale transfer gate may remain NOT_VERIFIED without preventing a thesis on conditional diagnostics/limitations. Negative model improvements/generalization findings are accepted science, not a completion failure.

TierB complete only for explicitly selected expansion and verified population; TierC is individually bounded. No arbitrary requirement exactly12 tasks, no repeated planning tasks without new diagnostic evidence. Pilot lock is a gate insideT06, not another open-ended planning cycle. Actual data/target/fold hashes materialize inT02/T03; no such artifacts generated at0C.

Machine-readable full18-field specifications: [TASK_SPECIFICATIONS.json](task0c/TASK_SPECIFICATIONS.json); overview [ROADMAP.csv](task0c/ROADMAP.csv). Each task below includes objective/scope, related RQ, priority, dependencies, inputs, implementation/config, deliverables, acceptance/tests/science, budget/risks, stop/go/approval and bundle contents. The accepted design decisions và future conditional gates are recorded in [decision log](THESIS_DECISION_LOG.md).

## T01 — Infrastructure hardening / independent data contracts

- **Scientific objective / related RQ:** RQ1–5
- **Priority:** CORE
- **Dependencies:** none
- **Inputs:** Task0C proposals; Task0A infrastructure/debt; source locators
- **Exact scope / objective:** Destination-only guards, read-only inputs, IDs/fingerprints, independent package/config/logging; no fitting/data freezing
- **Implementation requirements:** Resolve junctions/input-output overlap, atomic exclusive writes, owner-safe locks; no ignored runtime imports
- **Experimental configuration:** Non-training only; pinned environment; accepted method version v0.1.0; future execution approval required
- **Deliverables:** Independent infrastructure, guard contracts, synthetic fixtures, dependency/attribution map
- **Acceptance criteria:** Unauthorized output/source overlap rejected; public package imports without private modules; no source changes
- **Required tests:** Traversal/junction, source-overlap, lock/atomic/tamper/resume/schema tests; no fitting
- **Scientific validation:** Ensure protocol constants/schema and units are typed, all unresolved fields explicit
- **Computational budget:** 0 fits; <=1h non-training checks; storage100MiB
- **Risks:** Inherited path defaults/ownership; no OS permission illusion
- **Stop/go:** Go only guards/tests pass; otherwise fix within scope; no train dispatch
- **Required approval:** Task0C method accepted v0.1.0; explicit Task1 authorization still required; no execution authorized now
- **Review bundle:** Standalone task handoff +master review +specified deliverables +lightweight input/protocol/fit/failure evidence +verification +SHA256 manifest +privateZIP; exclude raw/weights/fullcheckpoints

## T02 — Core dataset revalidation / target-universe materialization

- **Scientific objective / related RQ:** RQ1–5
- **Priority:** CORE
- **Dependencies:** T01
- **Inputs:** Read-only LUAD/LINCS raw/QC/mapping and Task0B hashes
- **Exact scope / objective:** Re-derive fixed QC cohorts/means; audit masks/metadata; store destination-owned raw-normalized matrices; materialize schema/978 eligible universe and ranked panel IDs, not fitted preprocessing
- **Implementation requirements:** No silent identity repair; distinguish historical freeze vs thesis lineage; controls separate; no target performance selection
- **Experimental configuration:** Expected197/1140 rows,69/511 groups;1559 common CP/978 GE; ranking20261217 per protocol
- **Deliverables:** Dataset/mapping/feature/target manifests, exact file hashes, panel origin labels, data validation report
- **Acceptance criteria:** Counts/lineage verified or discrepancy stops; no outcome-performance panel choice; controls excluded
- **Required tests:** Matching/duplicate/nonfinite/QC fixtures, deterministic ranking tests, source-write tests
- **Scientific validation:** Outcome-QC and supplied-normalization limitations; verify against historical means without replacing source
- **Computational budget:** 0 model fits; chunked reads,5GiB scratch cap
- **Risks:** Raw product drift,GE time/unit unknown, ambiguous group/probe maps
- **Stop/go:** Go only data contract passes; otherwise versioned discrepancy review before splits/training
- **Required approval:** Explicit task authorization; actual fingerprints reviewed before scientific runs
- **Review bundle:** Standalone task handoff +master review +specified deliverables +lightweight input/protocol/fit/failure evidence +verification +SHA256 manifest +privateZIP; exclude raw/weights/fullcheckpoints

## T03 — Evaluation / split / fold-local preprocessing implementation

- **Scientific objective / related RQ:** RQ1–4
- **Priority:** CORE
- **Dependencies:** T02
- **Inputs:** Validated ordered treatment/group IDs and proposed split/P0/P1/P2 contracts
- **Exact scope / objective:** Independent deterministic Level1/2/3 split materialization, leakage validators, transformer serialization and metrics; no research model fits
- **Implementation requirements:** SHA-tie split rules, train-only masks/imputation/scaling/bounds, undefined metrics and group-weighted sensitivity
- **Experimental configuration:** 5x3 structural gate;3x3 only reviewed fallback; no outcome-driven seed search
- **Deliverables:** Frozen split manifests, synthetic preprocessing/metric tests, exact transform-state traces
- **Acceptance criteria:** Coverage/group/row assertions pass; transformations traced to fitting partitions; no full-destination masks
- **Required tests:** Malicious inner leakage,unequal groups,duplicate IDs,NaN/inf/empty/constant cases; synthetic transformer fits allowed only within task authorization
- **Scientific validation:** Check expected group counts/balance without changing based on scores; flags for target estimability
- **Computational budget:** 0 research-model fits; lightweight synthetic transformer tests; <=1GiB fixtures
- **Risks:** Global preprocessing disguised as local; target-based fold repairs
- **Stop/go:** Go after guard/leakage/metric contracts pass and splits reviewed
- **Required approval:** Explicit implementation task approval; synthetic transformer tests are future scope, not0C
- **Review bundle:** Standalone task handoff +master review +specified deliverables +lightweight input/protocol/fit/failure evidence +verification +SHA256 manifest +privateZIP; exclude raw/weights/fullcheckpoints

## T04 — Scalar linear models / persistence / comparison engine

- **Scientific objective / related RQ:** RQ1–5
- **Priority:** CORE
- **Dependencies:** T03
- **Inputs:** Pinned APIs,objective mappings,shared folds/transform states
- **Exact scope / objective:** Implement Lasso/Ridge/EN candidate selection,ties,failure registry,portable states and reconstruction; no research fits
- **Implementation requirements:** Ridge n_fit*lambda; scalar objective; immutable candidate identities; optional optimization only equivalence-proven
- **Experimental configuration:** H5/5/10,20000 cyclic iterations,tol1e-5; SVD Ridge; same source-only pipelines
- **Deliverables:** Independent version-controlled engine, numeric state schema, checkpoint/report contracts
- **Acceptance criteria:** Public scientific runtime independent from ignored legacy modules; guards and state tests pass
- **Required tests:** Objective/alpha scaling,selection ties,fit-counter,serialization/tamper,coefficient unit conversion; tiny synthetic model fitting only explicit later task approval
- **Scientific validation:** Independent arithmetic/reconstruction on synthetic data, not historical parity claim
- **Computational budget:** No research fits; synthetic tests bounded <=10min/1GiB
- **Risks:** Silent multioutput estimand change,wrong Ridge sample normalization,missing preprocessing state
- **Stop/go:** Go only complete failure/identity/reconstruction tests pass
- **Required approval:** Explicit implementation/test authorization; no automatic research run
- **Review bundle:** Standalone task handoff +master review +specified deliverables +lightweight input/protocol/fit/failure evidence +verification +SHA256 manifest +privateZIP; exclude raw/weights/fullcheckpoints

## T05 — Authorized smoke / execution scaling check

- **Scientific objective / related RQ:** RQ1–5 engineering
- **Priority:** CORE
- **Dependencies:** T04
- **Inputs:** Reviewed code/data/splits and first2 diagnostic target IDs
- **Exact scope / objective:** One dataset/Level1,3outerx2inner,one predeclared candidate/model; validate end-to-end writes/metrics/state reconstruction
- **Implementation requirements:** No tuning science from two targets; confirm own-process interruption/resume and capped resource telemetry
- **Experimental configuration:** S0_SMOKE:54 nominal model fits,18 final outer states;2workersx1BLAS thread
- **Deliverables:** Smoke predictions/state receipts,54fit ledger,resource and lifecycle report
- **Acceptance criteria:** Finite/typed failures,correct counters,no leaks/source writes,reconstruction pass; no performance superiority requirement
- **Required tests:** Interrupted/incomplete publication,owner locks,nonfinite/failure injection,metric recalculation
- **Scientific validation:** Verify outcomes/predictions row IDs,unit inverse transforms; smoke not thesis evidence
- **Computational budget:** 10min/1GiB soft budget; no silent expansion
- **Risks:** Incomplete pipeline/memory failures or hard-target cherry-pick
- **Stop/go:** Stop on integrity failure; go only reviewed smoke passed
- **Required approval:** Explicit model-fitting smoke approval and exact fixed configs before run
- **Review bundle:** Standalone task handoff +master review +specified deliverables +lightweight input/protocol/fit/failure evidence +verification +SHA256 manifest +privateZIP; exclude raw/weights/fullcheckpoints

## T06 — 32-target diagnostic pilot / protocol-lock gate

- **Scientific objective / related RQ:** RQ1–4
- **Priority:** CORE-development
- **Dependencies:** T05
- **Inputs:** Performance-blind first32 panel,validated core inputs/code/splits
- **Exact scope / objective:** Run D32 within/grouped; source-only diagnostic transfer only after source/grid lock; measure resource/failures,review inner grid-boundary diagnostics
- **Implementation requirements:** Inspect1/2/4worker scaling on diagnostic identities only; no changes using destination outcomes or locked-target scores
- **Experimental configuration:** 40320 within +4032 external fits (external gate); compact grids;5x3; endpoint extension requires new version/counts
- **Deliverables:** Diagnostic outputs/warnings/fit ledger,timing/bytes,grid-gate decision and sealed confirmatory protocol version
- **Acceptance criteria:** No untouched-confirmatory pilot claim;>=95% paired coverage before core;boundary20%/cap-warning5% gates logged
- **Required tests:** Full saved-output integrity,state reconstruction,grid-boundary rule/failure-denominator tests
- **Scientific validation:** All target/protocol origins documented; GE-scale gate record before external scoring
- **Computational budget:** Up to4h per approved batch/5GiB cap, resume same config; runtime unknown
- **Risks:** Pilot-adaptive decisions,correlated targets,external feedback leakage
- **Stop/go:** No automatic move to core; explicit review approves unchanged contract or amendment first
- **Required approval:** Pilot fitting approval then protocol-lock plus core-budget approval; no planning loop without new evidence
- **Review bundle:** Standalone task handoff +master review +specified deliverables +lightweight input/protocol/fit/failure evidence +verification +SHA256 manifest +privateZIP; exclude raw/weights/fullcheckpoints

## T07 — Locked89 within / unseen-perturbation benchmark

- **Scientific objective / related RQ:** RQ1–3
- **Priority:** CORE
- **Dependencies:** T06
- **Inputs:** Approved protocol-lock digest,disjoint89,identical Level1/2 folds
- **Exact scope / objective:** Two datasetsx2levelsx3models,P0 common1559 eligible universe; training-only preprocessing
- **Implementation requirements:** Complete per-target results/OOF/states and8 prespecified contrast cells; all failures/negative scores retained
- **Experimental configuration:** C89_WITHIN_GROUPED112140fits;1068result units;5340states upper bound
- **Deliverables:** Core result archive,paired endpoints,coverage/imbalance/convergence tables,conditional group-bootstrap intervals
- **Acceptance criteria:** Gate>=95%paired target coverage percase;otherwise validity review; no superiority requirement
- **Required tests:** Dataset/fold/target/config binding,exact OOF coverage,R2 recalculation,state reconstruction
- **Scientific validation:** L1-L2 dependence/unequal groups,conditional bootstrap limitations,no targetwise FDR
- **Computational budget:** <=4h batches;approved total budget updated from T06,20GiB aggregate core reserve
- **Risks:** Grid edges on core cannot trigger automatic retuning;population/QC conditioning
- **Stop/go:** Stop after task for review; valid evidence even negative gap/differences
- **Required approval:** Explicit expensive core-run approval,not inferred from pilot approval
- **Review bundle:** Standalone task handoff +master review +specified deliverables +lightweight input/protocol/fit/failure evidence +verification +SHA256 manifest +privateZIP; exclude raw/weights/fullcheckpoints

## T08 — Matched source-only transfer / target-scale decision

- **Scientific objective / related RQ:** RQ4
- **Priority:** CORE
- **Dependencies:** T07
- **Inputs:** Same89 panel/P0,source fingerprints,destination controls from T07,scale-gate evidence
- **Exact scope / objective:** Fit both source-final directions; sealed models before destination transform/score; compare same destination rows to Level2 controls,Level1 context
- **Implementation requirements:** No destination feature distribution/outcome access during tuning; separate S0/S1/S2 claims and failed predictions
- **Experimental configuration:** C89_EXTERNAL11214fits;534source states;no duplicated within control fits
- **Deliverables:** Source-final states,predictions,matched control tables,scale/claim gate receipts
- **Acceptance criteria:** Row/target/unit/policy matched;S2unverified explicitly restrict claims;documented negative transfer acceptable
- **Required tests:** Source-only taint/partition guards,feature-order/scaler masks,external metric/reconstruction checks
- **Scientific validation:** Supplied-unit diagnostics vs calibrated biological claims;197vs1140sample-size/timing confounding
- **Computational budget:** <=4h batches,within20GiBcore cap;may NOT_RUN scores if S0fails
- **Risks:** Outcome-driven calibration or semantic equivalence assumed from shared names
- **Stop/go:** S0failure blocks scoring;S2failure limits claim not core within/grouped completion
- **Required approval:** Explicit transfer-fit budget approval plus pre-score scale-gate review
- **Review bundle:** Standalone task handoff +master review +specified deliverables +lightweight input/protocol/fit/failure evidence +verification +SHA256 manifest +privateZIP; exclude raw/weights/fullcheckpoints

## T09 — Controlled numerical robustness ablations

- **Scientific objective / related RQ:** RQ3–4
- **Priority:** CORE
- **Dependencies:** T08
- **Inputs:** Deterministic32subset of locked89,matchedP0 outputs,P1/P2rules
- **Exact scope / objective:** Two independent single-factor arms (clipping;robust X scaling),within/grouped and conditional transfer,all3models
- **Implementation requirements:** Reuse P0 only exact identities;preserve changed masks as outputs;no factorial/policy choice from scores
- **Experimental configuration:** 80640within +8064external fits;3840outer +384source states upper bound
- **Deliverables:** Paired score/failure/dispersion/mask tables and states for coefficient comparison
- **Acceptance criteria:** All two arms attempted or justified integrity/scale-block records; no automatic best-arm promotion
- **Required tests:** Clip-bound provenance,zeroIQR,overflow,imputation/mask,paired-row and reconstruction tests
- **Scientific validation:** Numerical improvement not causal/root-cause proof;keep adverse effects and undefined targets
- **Computational budget:** 88,704 nominal fits (80,640 within/grouped +8,064 external);<=4h batches;20GiB aggregate core cap
- **Risks:** Simultaneous intervention confounding,external-driven thresholds
- **Stop/go:** Abort integrity-invalid arm with failure report;scope revision only reviewed
- **Required approval:** Explicit ablation-fit approval;primary remainsP0 regardless findings
- **Review bundle:** Standalone task handoff +master review +specified deliverables +lightweight input/protocol/fit/failure evidence +verification +SHA256 manifest +privateZIP; exclude raw/weights/fullcheckpoints

## T10 — Coefficient / family stability and narrative

- **Scientific objective / related RQ:** RQ3,RQ5
- **Priority:** CORE
- **Dependencies:** T09
- **Inputs:** Successful real outer/source states fromT07–09;fixedfamily parser
- **Exact scope / objective:** No refits;support eligibility/zero,sign/cosine,Jaccard,squared-norm family shares and unit conversions
- **Implementation requirements:** No denseRidge-as-sparse-discovery framing;nonlinear clipping attribution limited;unknown/admin families separate
- **Experimental configuration:** 89P0 targets;32matchedrobust targets;five dependent outer estimates,source states separately
- **Deliverables:** Stability/family tables,denominators,plots/claims,limitations and negative findings
- **Acceptance criteria:** Every interpretation traceable to state/order/units/masks;no causal or independent-replication claim
- **Required tests:** Syntheticfiltered-vs-zero/sign/zero-norm/family-normalization tests;state hash verification
- **Scientific validation:** Collinearity/family cardinality/QC/domain bias,conditional folds not independent replicates
- **Computational budget:** 0model fits;analysis<=2h/2GiBnew summaries
- **Risks:** Signed coefficients change under correlations/scaling
- **Stop/go:** Stop for review;insufficient states gives coverage-limited conclusion not fabricated stability
- **Required approval:** Explicit analysis task approval;no new model training
- **Review bundle:** Standalone task handoff +master review +specified deliverables +lightweight input/protocol/fit/failure evidence +verification +SHA256 manifest +privateZIP; exclude raw/weights/fullcheckpoints

## T11 — Supporting profile acquisition / readiness audit

- **Scientific objective / related RQ:** RQ1/RQ2expansion
- **Priority:** SUPPORTING-GATED
- **Dependencies:** T01
- **Inputs:** Six Task0B verified objects (464,386,579 compressed bytes), QC reference and public mapping documentation
- **Exact scope / objective:** Future authorized acquisition of CDRPBIO036 and TA-ORF037; hash/size/provenance and descriptive readiness audit only
- **Implementation requirements:** Destination-owned ignored storage; refresh object metadata; exclude full CDRP047/images; potential131/36 IDs are not ready populations
- **Experimental configuration:** No model fitting; determine actual schema, groups, replicates, usable cohort and target units
- **Deliverables:** Acquisition/checksum manifest, readiness matrix, actual treatment/group counts, normalization and identity blockers
- **Acceptance criteria:** All approved objects verified or precise incomplete-download report; no assumed modeling readiness
- **Required tests:** Partial-download/checksum/retry/output ownership checks; metadata, QC, probe and grouping invariants
- **Scientific validation:** TA cohort may not satisfy core minimum training rows or folds; any supporting exception requires separate review
- **Computational budget:** 0 fits; historical compressed total464,386,579 bytes; reserve5GiB scratch and recheck resources
- **Risks:** Object drift, ambiguous metadata, insufficient groups, normalization lineage
- **Stop/go:** Never blocks the core branch; no supporting benchmark before readiness approval
- **Required approval:** Separate explicit download/task authorization; no downloads authorized at0C; stop for post-acquisition review
- **Review bundle:** Standalone task handoff +master review +specified deliverables +lightweight input/protocol/fit/failure evidence +verification +SHA256 manifest +privateZIP; exclude raw/weights/fullcheckpoints

## T12 — Bounded supporting-dataset benchmark

- **Scientific objective / related RQ:** RQ1–3
- **Priority:** TIER-B-OPTIONAL
- **Dependencies:** T11, T04, T06
- **Inputs:** Actual ready supporting cohort, compatible target metadata and reviewed supporting protocol amendment
- **Exact scope / objective:** At most32 performance-blind targets in one approved supporting dataset at a time; within/grouped regularized comparison if estimable
- **Implementation requirements:** Independent cohort/target/split readiness; do not force5x3 folds or core minima onto small datasets
- **Experimental configuration:** 20,160 fits per dataset under the reference5x3 scenario; changed folds/targets require new arithmetic and approval
- **Deliverables:** Bounded benchmark, coverage/state archive and metadata/normalization limitations
- **Acceptance criteria:** Claims bounded by actual design; failing readiness produces explicit NOT_RUN, not fabricated comparison
- **Required tests:** Core leakage/metrics/state checks plus dataset-specific identity/QC fixtures
- **Scientific validation:** U2OS versus A549, timing and perturbation differences remain confounded
- **Computational budget:** Separate approved budget; first batch<=4h,10GiB reserve; no automatic scheduling
- **Risks:** Small cohort, inadequate variance/group counts and misleading cross-dataset interpretation
- **Stop/go:** Defer when readiness fails without blocking minimum thesis completion
- **Required approval:** Explicit dataset/model/fold/run approval after T11 review
- **Review bundle:** Standalone task handoff +master review +specified deliverables +lightweight input/protocol/fit/failure evidence +verification +SHA256 manifest +privateZIP; exclude raw/weights/fullcheckpoints

## T13 — Selected full978-target linear expansion

- **Scientific objective / related RQ:** RQ2/RQ3
- **Priority:** TIER-B-OPTIONAL
- **Dependencies:** T10
- **Inputs:** Locked P0 data/folds/grids and89 Level2 results;978-target metadata universe
- **Exact scope / objective:** Initially expand only Level2 on two core datasets with three linear models; reuse identical89 and add889
- **Implementation requirements:** Origin labels retained; no automatic all-level/ablation expansion; changed methods invalidate exact reuse
- **Experimental configuration:** 616,140 total fits;560,070 incremental; no mandatory new permutation nulls
- **Deliverables:** Expanded verified scores, coverage/stability summaries and real-state archive
- **Acceptance criteria:** No dropped hard targets; full-scale label only after complete verified population; no978 independent biological tests
- **Required tests:** Reuse/increment fingerprint consistency, deduplication, counts, metrics and reconstruction
- **Scientific validation:** Diagnostic-origin32 remain adaptive/exposed; all targets are correlated
- **Computational budget:** Separate full-scale approval; initial40GiB reserve; timing extrapolated only from relevant new pilots with limits
- **Risks:** Workload, storage, numerical failure coverage and adaptive target-origin confusion
- **Stop/go:** Run only with approved scope and resource budget; minimum thesis can finish without it
- **Required approval:** Explicit full-scale target/level/model run authorization
- **Review bundle:** Standalone task handoff +master review +specified deliverables +lightweight input/protocol/fit/failure evidence +verification +SHA256 manifest +privateZIP; exclude raw/weights/fullcheckpoints

## T14 — Optional nonlinear / latent / diagnostic sensitivity

- **Scientific objective / related RQ:** RQ3/RQ4
- **Priority:** TIER-C-OPTIONAL
- **Dependencies:** T10
- **Inputs:** Exact historical reuse audit, first4 locked-core targets for model comparators, first4 diagnostic targets for optional null
- **Exact scope / objective:** Select a separately approved MLP/PLS comparator or bounded null/sample-size sensitivity, not all extensions by default
- **Implementation requirements:** No default CCA, adaptation or reverse direction; source-only and persistence contracts preserved
- **Experimental configuration:** MLP2,960 within/grouped fits; PLS1,040; optional null600 fixed or12,600 retuned on diagnostic4
- **Deliverables:** Bounded comparator/sensitivity archive, exact estimand labels, adverse outcomes and resource receipt
- **Acceptance criteria:** No full-scale promotion from handpicked wins; historical18 states are not a new paired baseline
- **Required tests:** Early-stop/rank/state reconstruction checks and diagnostic null identity checks as applicable
- **Scientific validation:** MLP internal holdout scaling limitation; no group-exchangeability significance; scalar PLS tuning objective
- **Computational budget:** Arm-specific approved fit count; first batch<=2h and5GiB outputs; runtime unknown
- **Risks:** Selection feedback, cost and scientific scope creep
- **Stop/go:** Optional arm can stop without affecting TierA completion
- **Required approval:** Separate arm-specific authorization before fitting
- **Review bundle:** Standalone task handoff +master review +specified deliverables +lightweight input/protocol/fit/failure evidence +verification +SHA256 manifest +privateZIP; exclude raw/weights/fullcheckpoints

## T15 — Independent saved-output scientific verification

- **Scientific objective / related RQ:** RQ1–5
- **Priority:** CORE
- **Dependencies:** T10
- **Inputs:** Mandatory T01–T10 evidence plus any completed, approved optional outputs; no obligation to run T11–T14
- **Exact scope / objective:** Independent saved-output metric, identity, fold, prediction, reconstruction, coverage and claims verification; no refits
- **Implementation requirements:** Distinguish physical and unique records; preserve incomplete/failed/NOT_RUN cases and original denominators
- **Experimental configuration:** 0 fits; review all completed cases in the authorized scope
- **Deliverables:** Independent verification report, claims/limitations matrix, sealed artifact manifest and unresolved-issue list
- **Acceptance criteria:** Headline values trace to verified artifacts; state/OOF integrity passes or scientific publication is blocked
- **Required tests:** Tamper, deduplication, independent SSE/SST, denominator and manifest consistency checks
- **Scientific validation:** Separate fresh checks from historical receipts; no refitting to conceal failed outputs
- **Computational budget:** 0 fits; <=4h read-only verification and2GiB receipts
- **Risks:** Missing cases, stale configuration and inconsistent target/row counts
- **Stop/go:** Resolve verification defects within authorized scope; new fitting needs separate approval
- **Required approval:** Explicit verification-task authorization; no automatic experiment repeat
- **Review bundle:** Standalone task handoff +master review +specified deliverables +lightweight input/protocol/fit/failure evidence +verification +SHA256 manifest +privateZIP; exclude raw/weights/fullcheckpoints

## T16 — Integrated thesis research handoff / milestone review

- **Scientific objective / related RQ:** ALL
- **Priority:** CORE
- **Dependencies:** T15
- **Inputs:** Reviewed RQ evidence, protocol/decision log, state, compute, provenance and verification receipts
- **Exact scope / objective:** Standalone integrated Vietnamese research handoff, scientific narrative, claims/tables/figures and final private review ZIP
- **Implementation requirements:** Separate collective NCKH foundation from new thesis evidence; expose unrun extensions and limitations
- **Experimental configuration:** No new models, downloads or protocol changes
- **Deliverables:** Final master review, publication-readiness record and indexed SHA256-verified private ZIP
- **Acceptance criteria:** Mandatory tasks accepted and legitimate gate limits explicit; no implicit extension authorization
- **Required tests:** Links, hashes, ZIP, claim/table counts and public/private boundary verification
- **Scientific validation:** No causal, unconditional prospective, calibrated-deployment or exact-reproduction overclaims
- **Computational budget:** 0 fits; lightweight bundle<=1GiB
- **Risks:** Attribution/publication rights and unresolved scientific gates
- **Stop/go:** Stop for user/ChatGPT/supervisor review; no automatic main merge or writing-task execution
- **Required approval:** Explicit integration authorization; commit/push/main milestone require separate user requests
- **Review bundle:** Standalone task handoff +master review +specified deliverables +lightweight input/protocol/fit/failure evidence +verification +SHA256 manifest +privateZIP; exclude raw/weights/fullcheckpoints
