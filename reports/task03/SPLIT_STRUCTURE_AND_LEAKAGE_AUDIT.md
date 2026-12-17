# THESIS_TASK_03 — Actual split structure/leakage audit

All6 manifests materialized under immutable private Task03 job.4 within designs each5 outer×3 inner:20 outer/60 inner. Two Level3 designs each3 tuning folds plus full source definition:6 tuning/2 source-final. These are partition definitions, not model-fit counts. Default5×3 passed; fallback not used or automatically approved.

| Design | Test/validation rows (fold order) | Test/validation groups | Minimum inner/source train rows | Minimum inner/source validation groups |
| --- | --- | --- | ---: | ---: |
| LINCS_L1 | 228, 228, 228, 228, 228 | 174, 186, 190, 187, 188 | 608 | 217 |
| LINCS_L2 | 228, 228, 228, 228, 228 | 102, 102, 102, 102, 103 | 608 | 136 |
| LINCS_L3 | 380, 380, 380 | 170, 170, 171 | 760 | 170 |
| LUAD_L1 | 40, 40, 39, 39, 39 | 21, 25, 25, 26, 25 | 104 | 26 |
| LUAD_L2 | 40, 40, 39, 39, 39 | 12, 15, 14, 14, 14 | 104 | 17 |
| LUAD_L3 | 66, 66, 65 | 22, 24, 23 | 131 | 22 |

Each partition records exact global ordered indices/IDs, train/test rows/groups and group overlap; full per-inner statistics in private audit. All fitting partitions≥20 rows; outer tests≥5 rows; grouped validations/tests≥2 groups;3 inner/source folds nonempty. Inner train∪validation equals outer train, neither accesses outer test, exact once test/validation coverage. No duplicated/omitted planned rows, no invalid indices. L2 outer/inner and L3 tuning group overlaps zero. L1 biological group overlap is legitimate, recorded per partition; treatment IDs never cross train/test.

LUAD-source Level3 fits all197 source rows/69 groups, evaluates separately defined1140 LINCS rows. LINCS-source fits1140/511, destination197 LUAD rows. Row identities are dataset-qualified; equal text in distinct datasets does not merge records. Split generator never receives GE/CP numeric values; loader reads matrices only for trusted integrity. Destination fingerprints are provenance, not inputs to sorting/tie-breaking.

Independent audit recomputed SHA sorting/greedy assignment using a separate scalar reference, checked all partitions, copied IDs, integer indices, counts, group intersections and exact-once coverage. Registry manifest integrity rechecked. No target variance/performance inspection or fold repair. Earlier jobs-a/b remain immutable; final job-c binds final metric implementation. All6 split payload bytes are identical between jobs; no outcome-based change.

## Bounded numerical review revision

Task3 architecture/split/preprocessing/method accepted within review scope; current numerical corrections pending ChatGPT review. Only evaluation.py runtime changed. Pearson covariance, SSE ratios, error/SD norms and aggregate interpolation use stable equivalent arithmetic; thresholds/units/weights/coverage/bootstrap policy unchanged. No actual data scores/fits. Original job-c/six split payloads preserved, new metrics-v2 registry copies exact bytes with revised code provenance. See REVIEW_CORRECTIONS.md and current VERIFICATION.md for actual182 local PASS and176 clean PASS/6 optional SKIP plus old/new identities. Original v1 ZIP is immutable evidence; no Task4 authorization.
