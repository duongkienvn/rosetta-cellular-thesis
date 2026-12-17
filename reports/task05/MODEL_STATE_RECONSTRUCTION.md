# THESIS_TASK_05 — Portable state reconstruction

**18/18 states PASS;1182/1182 held-out predictions reconstructed; no refit.** All available state JSON/NPZ artifacts được include đầy đủ trong PRIVATE review ZIP, total 8052039 bytes (7.679MiB); không compact/drop states.

Outer model state identity gồm candidate/parameters, exact dataset/target/1559 ordered features, training-only context, masks/imputer/scalers, fitting binding và numeric SHA256. Completed manifest membership/scientific fingerprint, model metadata fingerprint và numeric hash PASS. Exact heldout IDs khớp approved outer tests; zero fitting/heldout row overlap.

Producer estimator.predict vs portable state at publication: maximum absolute discrepancy `0`, relative `0`. Independent reload through portable reconstruct vs saved OOF: abs `0`, rel0. Alternate direct serialized affine calculation: max abs `3.5527136788005009e-15`, max relative `7.9811726391821456e-13`. All comparisons pass atol1e-10,rtol1e-8; relative denominator max(abs(saved),1e-300). No fresh sklearn estimator constructed, no estimator.fit hoặc preprocessing.fit called during verification. Original estimator objects không persisted; post-run verification relies on original producer reconstruction receipts plus independently reloaded numeric states, không claim re-executed original estimator.predict.

Training-only provenance audit cho54 actual fit bindings: physically ordered fitting rows được derive từ reviewed plan; approved fit_hash/feature_hash/stage/role/n_fitting và authorization seal đều match. Numerical summaries (missingness/median/variance/X moments/y moments) được recompute từ exact training rows chỉ để verify recorded preprocessing fingerprints; không tạo fitted preprocessing object hoặc refit model. All54 hashes match; all18 outer saved preprocessing payloads match independently audited numeric summaries. Đây là saved-output numerical verification, không additional scientific training.

Inner fitted transformer states không persisted; audit xác nhận recorded inner preprocessing hashes bằng independently calculated summaries, không giả định có18+36 full saved transformer files. Every actual Ridge alpha verified =n_fitting×1 (inner65/66,outer131/132), Lasso/EN alpha=.01; all other actual params/candidate identities match approved declarations.

Detailed18-row evidence, original producer receipts và tolerances: private `state-reconstruction.json`;54-stage audit: `preprocessing-partition-audit.json`. Không claim numerical parity với inherited NCKH outputs hoặc biological calibration.
