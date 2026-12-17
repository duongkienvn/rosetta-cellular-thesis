# THESIS_TASK_05 — Observed computational measurements

One worker×one BLAS thread; reviewed runner watchdog/resource guards giữ nguyên. Measured subprocess session wall 70.488030400s <600s; total completed estimator fit time 18.005873300s <600s. Fresh preparation/verification ngoài subprocess được đo riêng, không cộng vào session execution cap. Exact run start UTC `2026-12-17T15:33:39.035961+00:00`.

| Quantity | Observed |
|---|---:|
| Lasso fitting18 calls | 9.999245200s |
| Ridge fitting18 calls | 0.730091400s |
| ElasticNet fitting18 calls | 7.276536700s |
| Session less total fit time (combined residual overhead) | 52.482157100s |
| Guarded saved-output scientific verification | 17.082097200s |
| Available RAM before | 23516266496 bytes (21.901GiB) |
| Free disk before | 153753034752 bytes (143.194GiB) |
| Sampled process-tree peak RSS | 532779008 bytes (508.098MiB) |
| Sum observed per-process peak working sets (not simultaneous peak) | 563040256 bytes |
| Execution/scratch payload | 24410703 bytes (23.280MiB), <1GiB |
| Ledger | 6966720 bytes |
| Model-state JSON / NPZ | 7845975 / 206064 bytes |
| Execution artifact file count | 382 |
| Convergence warnings / numerical failures | 1 / 0 |

RSS sampled every nominal50ms (1104 samples); actual monitor work/scheduling makes intervals variable. Windows venv launcher, supervisor và one fitting worker có3 observed PIDs; đây không phải3 fitting workers. Process identities/create times, OS peak-wset observations, resource snapshots và file inventory retained private. Sampling không bảo đảm exact instantaneous global RSS peak. Source/data snapshot runtime và bundle-build runtime chưa gộp vào scientific verification timer; individual preprocessing/orchestration/persistence durations NOT_MEASURED. Combined residual70.488−18.006s gồm startup, trusted input verification/repeated hashing, preprocessing, prediction, reconstruction, persistence, scheduling và monitor/poll completion overhead; không gán hết cho preprocessing.

Python 3.13.5, numeric versions `{"numpy": "2.5.4", "scikit-learn": "1.9.1", "scipy": "1.18.1", "threadpoolctl": "3.7.0"}`; approved numeric backend identities/execution fingerprint unchanged. Actual fit_scalar luôn threadpool_limits1, child BLAS/OpenMP env1. Bound enforcement là application guards/watchdog, không OS hard-real-time/filesystem-quota claim. All observed budgets respected, no resource abort.

For future Task6 review: ledger/artifact handling overhead đáng đo riêng;1/18 Lasso fits có convergence warning (1/54 overall), finite outcome được giữ. Không extrapolate small LUAD smoke timings thành guaranteed LINCS/core throughput. Two-worker progress vẫn NOT_READY; no parallel benchmark hoặc scheduler redesign. Any Task6 execution/grid amendment cần separate explicit approval.
