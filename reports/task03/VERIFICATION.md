# THESIS_TASK_03 — Verification v2 numerical corrections

Status: bounded review corrections complete, pending ChatGPT review. Original Task3 report/evidence remains unchanged in thesis-task-03-review.zip. Current verification supersedes only implementation numerical findings, not research approval.

| Executed check | Observed result |
| --- | --- |
| All existing157 tests plus25 numerical regressions |182 PASS/0FAIL/0SKIP, final local JUnit/stdout |
| Independent clean intended-public source/config/test tree, no initial .local/private references |176 PASS/0FAIL/6 SKIP (optional historical materials unavailable); public dependencies including migration CSV included |
| Supplied P2-01 |Pearson DEFINED1.0; independent Decimal reference1.0|
| Supplied P2-02 |Baseline skill DEFINED0.7777777777777778; independent100-digit SSE arithmetic matches|
| Adjacent numerical audit |Reproduced paired/bootstrap median false finite/ESTIMABLE behavior and unnecessarily undefined R²/RMSE/MAE/SD-ratio; stable equivalent calculations pass regression references|
| Original six split payloads |All SHA256 and bytes unchanged; revision copied payloads, no generator invocation|
| Registry provenance |Original job-c and ZIP preserved; revised full source hash binding/identity/checksum/complete manifest verified; only evaluation.py source hash changed|
| Task2 preservation |All43 files unchanged byte hashes, including matrices/receipts; trusted loader passes original posted anchors|
| Protocol preservation |Original JSON byte SHA256 unchanged; approved method fingerprint unchanged|
| Source NCKH |67,437 size/mtime records and Git HEAD/status equal before/after; excludes .git/.venv/__pycache__/.idea, not full-byte OS protection proof|
| Other checks |pip check, compileall, git diff --check, staged diff empty, publication hygiene and ZIP ignore/CRC/member digests PASS; receipts included|

Numerical safeguards use binary64 power-of-two scaling and standard-library hypot/fsum/frexp/ldexp, not platform-dependent longdouble. Weighted SSE ratios stay in mantissa/exponent form; Pearson norms independently normalized; means, midpoint and percentile interpolation avoid summing/squaring/subtracting huge intermediates. Genuine unrepresentable results and extreme lossy dynamic-range normalization return explicit numerical UNDEFINED. Correlation endpoint clamp only absorbs roundoff, never R²/skill clipping. Ordinary rounding differences within regression tolerances are expected; no arbitrary-precision runtime claim.

Original unit amplitude guard, SST1e−12 validity, all negative scores, exact OOF and identity rules, group weights, paired population/coverage and bootstrap policy unchanged. Numerical paired failures invalidate summary instead of silently shrinking target population. Numerical undefined bootstrap draws remain in planned denominator, no redraw. Synthetic reduced draws only.

NOT_RUN: research model fits/searches/permutations/inference, actual preprocessing sweeps, actual scientific bootstrap, fold regeneration/selection, dataset acquisition, environment changes, Task4 and numerical model parity. Model fits0. Synthetic arithmetic metric verification only; old approved preprocessing tests also execute their permitted synthetic fixtures. Original tests not modified. No stage/commit/push/merge.

Detailed original/corrected examples, independent arithmetic, old/new registry receipts, payload byte equivalence, preservation inventories, command/test receipts, environment/runtime/storage and reviewed dependency hashes in private v2 ZIP. Original ZIP not overwritten.1GiB scratch policy respected; precise byte totals in verification-summary.json/integrity receipt. No raw/full matrices, checkpoints, weights or environments included.
