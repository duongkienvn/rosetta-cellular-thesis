# THESIS_TASK_02 — Historical consistency

Tolerance fixed in public config before differences were evaluated: atol1e-10, rtol1e-8, equal_nan=True; masks also compared separately. Historical source products read only; no predictions, R² or model outputs consumed. Cohort/perturbation group identities and retained replicate counts independently revalidated using exact source metadata/crosswalk.

| Comparison | Aligned dimensions | Result |
| --- | --- | --- |
| New LUAD CP vs historical transfer CP |197×1347 overlapping raw-normalized columns|PASS within predeclared tolerance|
| New LUAD GE vs historical transfer GE |197×978|PASS|
| New LINCS CP vs historical transfer CP |1140×1347 overlapping columns|PASS|
| New LINCS GE vs historical transfer GE |1140×978|PASS|

Rows/columns explicitly realigned by exact identities; no compared missingness-mask discrepancy or out-of-tolerance row/column. Exact finite-cell counts, absolute/relative errors, original file paths/SHA256 and lineage are private historical_comparison.json/dataset_manifest.json. Do not claim new1559CP universe equals historical1347/291 space. Only equivalent overlapping supplied normalization/aggregation products compared. Small floating summation-order differences allowed by fixed tolerance, not model numerical parity.

Saved-output verifier independently recomputed arithmetic means for deterministic first/middle/last treatments in each assay from raw wells, with feature-wise CP nonfinite→missing and no GE imputation. All sample means match at the same tolerance; complete matrix re-read/content/manifest byte hashes pass. Full independent second implementation of all raw matrix arithmetic NOT_RUN; full historical-overlap comparisons and all output integrity checks actually executed.
