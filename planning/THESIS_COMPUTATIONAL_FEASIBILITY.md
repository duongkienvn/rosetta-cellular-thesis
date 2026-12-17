# THESIS_TASK_0B — Computational feasibility và model candidates

Các counts/ranges là **planning scenarios**, không frozen grid hoặc authorization. Không training benchmark/search. Source timing chỉ được đọc từ saved receipts; detailed receipts và hardware snapshot ở ignored `.local/task0b/`.

## Machine/environment snapshot

Measured:14 physical/20 logical CPU cores; RAM42,619,097,088 bytes (~39.69GiB), available khoảng24GiB tại audit; workspace volume241,281,527,808 bytes total, khoảng144.8GiB free. Available RAM/disk thay đổi theo thời điểm. Không công bố CPU/machine/user identifiers hoặc personal paths.

Python3.13.5; destination NumPy2.5.4, pandas3.1.0, sklearn1.9.1, SciPy1.18.1. OpenBLAS0.3.34.106.0,20 threads mặc định trong process được inspect, thread limit env vars chưa set. Future parallel execution nên bắt đầu2–4 workers ×1 BLAS thread, đo peak memory qua smoke/pilot trước khi tăng;20 threads/worker dễ oversubscribe. Không đổi env hoặc run policy ở0B.

Chunked descriptive audit dùng2,000 rows/chunk. Existing treatment matrices nhỏ hơn raw well tables; LINCS1140×1347≈12.3MB numeric float64, LUAD197×1347≈2.1MB, mỗi GE matrix thêm~8.9/~1.5MB. Copies, pandas/string metadata, CV workers và state JSON làm actual RSS cao hơn; không suy từ matrix bytes thành peak memory guarantee.

## Candidate feasibility

| Model | Motivation / output structure | Cost và failures | Preprocessing, interpretation, candidate ranges chưa duyệt |
| --- | --- | --- | --- |
| Lasso CORE | Scalar targets preserve legacy comparison; sparse prediction in correlated p≥n | Coordinate descent roughly O(iterations×n×p)/fit; correlated features cause unstable support, convergence/grid-edge risk | Fold-local missingness/variance/scaling; original28 positive alphas retained for legacy arm; new log-grid chỉ khi Task0C approve; standardized vs raw coefficients distinguished |
| Ridge CORE | L2 shrinks correlated coefficients; scalar or independent multi-output possible | Dense algebra depends solver; primal O(p³), dual O(n³), matrix products O(np min(n,p)); multi-target reuse can amortize | Scale alpha to explicit objective/sample size; candidate13 log-spaced values e.g1e−4…1e4 after standardization, not frozen. Dense coefficients not sparse discoveries |
| Elastic Net CORE | L1+L2 support grouping/stability questions | Coordinate descent; alpha×l1_ratio multiplies tuning; convergence/degenerate support | Example13 alpha values ×5 l1_ratio values [.1,.3,.5,.7,.9]; positive alpha, no silent OLS candidate; interpret signs/stability conditional on collinearity |
| sklearn MLP OPTIONAL comparator | Scalar nonlinear reference; multi-output network is a different experimental model | ~epochs×n×(p h1+h1 h2+h2) with repeated fits; local minima, internal holdout/scaler behavior and convergence | Historical12-candidate grid (20,10)/(64,32),tanh/relu,alpha .001/.01/.3;500 max epochs. Changing it requires explicit arm. No TensorFlow/PyTorch needed |
| PLSRegression SUPPORTING | Supervised low-rank latent predictor; scalar/multi-output alternatives | Iterative latent extraction ~components×iterations×n×(p+q); unstable small singular directions, weak rank selection | Candidate components1,2,5,10,20 capped by each inner-training rank; pipeline scaling semantics explicit; joint-output PLS changes target-selection coupling |
| Regularized CCA OPTIONAL/defer | Cross-view association potentially useful for latent transfer, requires source-only predictive head | Covariance/inverse solve expensive or singular p,q≥n; rotation/regularization and leakage risks | sklearn CCA is not a general ridge-regularized CCA implementation. A justified regularized formulation needs separate dependency/license/numerical review; not MoA fusion |

Minimum viable set: Lasso/Ridge/Elastic Net. Fairness: same row IDs/order, eligible features, target units, outer/inner splits, scoring/tie policy, fitting partitions, finite/failure accounting và declared search budgets. Compare multi-output Ridge/PLS to scalar models only with explicit shared-objective/tuning decision; fit-count optimization không tự đổi methodology. [Linear model formulations](https://scikit-learn.org/stable/modules/linear_model.html), [cross-decomposition](https://scikit-learn.org/stable/modules/cross_decomposition.html). Web stable docs hiện khác installed1.9.1; implementation phải kiểm tra against pinned local version trước Task0C execution.

## Workload arithmetic và budget tiers

For scalar models: real fits = D×T×E×K×Σ_m(I×H_m+1). External source tuning =2×T×Σ_m(I×H_m+1), không outer loop khi final source-fitted transfer. Fixed-config null reference =D×T×E×M×K×R; fully retuned null =R×real fits. Counts không gồm retries, extra controls/representations, stability repetitions, aborted jobs hoặc alternative spaces. No runtime equivalence between model fits.

Scenario H={Lasso28,Ridge13,ElasticNet65},K5,I3,E2 (treatment+grouped),two datasets; smoke dùng one candidate/model. [Exact arithmetic table](task0b/WORKLOAD_SCENARIOS.csv).

| Tier | Targets/dataset | Real scalar fits | External fits | Fixed-config null R10 | Fully retuned null R10 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Smoke,1 dataset,3×2 folds |2|54|0|0|540 theoretical, not proposed smoke |
| Performance-blind pilot |32|205,440|20,544|19,200|2,054,400|
| Core bounded panel |89|571,380|57,138|53,400|5,713,800|
| Expanded full targets |978|6,278,760|627,876|586,800|62,787,600|

These grids make even32-target pilot substantial. Recommend a first **reduced-grid diagnostic pilot**, then review coverage/solver failures and cost before scientifically final pilot/full runs; no full large search mandate. Match control folds/representations so some fits reusable only when scientific identities identical. Do not silently reuse configurations chosen from external test performance.

Proposed operational caps for future review: smoke≤10min/2GiB outputs; pilot explicit2–4h first budget/10GiB; bounded core staged daily batches≤4h with checkpoints/20GiB reserve; expanded requires separate time/storage approval. These are stop-budget proposals, not predicted completion times. Linear model wall runtime UNKNOWN until future non-test-performance-selected pilots; no benchmark in0B.

Historical measured full bidirectional LUAD MLP/null nominal1,627,533 completed-result fits, primary batch wall lower bound90,882.408s (~25.245h). It excludes unknown setup/cleanup, idle gaps, some preparation and abandoned fits. Forward real978 targets: measured batch lower bound18,741.856s (~5.206h), summed target worker wall109,578.185s; reverse real1569:56,586.486s (~15.718h), summed worker333,033.908s. Summed worker time is not session wall/CPU time; no hardware-controlled speedup ratio.

Two datasets×978 CP→GE targets, two evaluation levels, historical9×5 and12 MLP candidates:2,147,688 real fits plus352,080 fixed-null fits forR10. LINCS n≈5.8×LUAD, common input p1347 vs original forward291≈4.6×, so first-layer n×p work can change ~26.8× before epochs/architecture/parallel effects. This is an operation-count scenario, **not26.8× wall prediction**. Full MLP all datasets not minimum thesis scope; start representative targets only if justified.

## Future persistence proposal

Separate result checkpoints (scores/predictions/identity), outer-fold estimators, final source-fitted transfer estimators, optional all-data inference estimators và optimizer resume states. Preserve immutable configuration/dataset/feature-order/fold/training-ID/seed/environment hashes for each. No canonical overwrite, no deleting negative/failure records.

Real models intended for inference/explainability should retain coefficients/intercepts or weights/biases, feature order/masks, source-fitted imputation/bounds, X/y scaler states, hyperparameters, partition identity, warnings and reconstruction receipt. Portable numeric JSON/NPZ without pickle for linear arrays is suitable; numeric load must disallow object/pickle and validate dtype/shape/hash. Exact optimizer continuation additionally requires optimizer buffers/step/RNG state; inference does not. Store optional optimizer only for explicit resume goals.

Do not save every inner candidate or null-model weights by default. Result/null predictions may be necessary for audits; choose retention policy before execution. Save shared per-fold preprocessing once when truly identical across targets to reduce duplication; no framework implemented here.

Approximate float64 linear payload with p1347, coefficient vector, means/scales/variance/imputer/mask≈54KiB/model excluding feature strings/IDs/JSON overhead. For3 models×978 targets×5 folds×2datasets×2evaluations≈58,680 model states, naive duplicate transforms≈3GiB binary-scale payload; JSON/hashes can increase several-fold. Shared preprocess states and source final models change this estimate.

MLP p1347,h=(64,32) scalar network has88,385 parameters (~0.674MiB float64) plus transforms. 19,560 outer states for978×5×2×2≈12.9GiB numeric weights; JSON can be much larger. Current representative2-target18-state canonical checkpoint files total25.75MB, includes diagnostics not just weights; don't extrapolate it as exact model bytes.

Predictions storage examples, scalar float64 only:978×(197+1140)≈10.46MB OOF;two evaluations≈20.9MB,10 full null repeats≈209MB, before IDs/observed/columns/Parquet overhead. Checkpoints with searches/curves can dominate: historical whole Role B artifact tree~13.30GB. Keep external read-only references; don't duplicate that tree into thesis.
