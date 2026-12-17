# THESIS_TASK_05 — Model results và independent OOF verification

**6/6 COMPLETE.** All rows: dataset LUAD-BBBC041-Caicedo, P0, expected/actual inner6/6 và outer3/3; successful9,failure0,pending0; completed folds3/3; exact197/197 ordered finite OOF rows. Lasso204808_s_at có1 warning fit; other units0. Every outer partition giữ1365 eligible CP features từ1559 initial schema; removed194 features theo fold-local masks, không global adaptation.

Display rounded9 decimals; `MODEL_RESULTS_SUMMARY.csv` có17 significant digits (round-trip exact floats), metric statuses/reasons và per-unit accounting. Private `result-table.json` lưu full typed engine/recomputed metrics, per-fold R², locators và result identities. Tất cả requested metrics DEFINED; no undefined coercion/drop. Original artifacts là authoritative producer outputs; CSV/table là saved-output recomputation.

| Target | Model | Pooled OOF R² | Median-fold R² | RMSE | MAE | Pearson | Spearman | SD ratio | Fit-mean skill | Status |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 204587_at | Lasso | -0.090453524 | 0.001385296 | 1.665385730 | 1.267037865 | 0.396342753 | 0.430274463 | 0.893421032 | -0.088775459 | COMPLETE |
| 204587_at | Ridge | 0.173666468 | 0.184746172 | 1.449736079 | 1.072255982 | 0.456913817 | 0.542790905 | 0.642440298 | 0.174938087 | COMPLETE |
| 204587_at | ElasticNet | -0.118749194 | -0.016955186 | 1.686854510 | 1.303876938 | 0.391742065 | 0.418345372 | 0.912732112 | -0.117027585 | COMPLETE |
| 204808_s_at | Lasso | 0.245633834 | 0.287184404 | 0.492697796 | 0.389804953 | 0.568815469 | 0.484732333 | 0.839030660 | 0.251790081 | COMPLETE |
| 204808_s_at | Ridge | 0.419728675 | 0.453527154 | 0.432120702 | 0.334383265 | 0.653754569 | 0.590832180 | 0.736686596 | 0.424464165 | COMPLETE |
| 204808_s_at | ElasticNet | 0.208133927 | 0.258265362 | 0.504795398 | 0.401527501 | 0.551248653 | 0.464484271 | 0.852443117 | 0.214596203 | COMPLETE |

Pooled OOF R² tính trên toàn197 rows; median-fold R² là median của3 separately scored held-out folds. Không đồng nhất hai quantities. RMSE/MAE theo supplied GE units. SD ratio=std(pred)/std(observed), ddof0. Fit-mean skill=1−SSE(model)/SSE(training-fold mean baseline), không phải pooled-mean R². Pearson/Spearman không thay thế explained variance hoặc calibrated amplitude. Pooled values positive không chứng minh null-calibrated predictability hoặc formal FDR; no null/permutation tests.

Independent calculations dùng saved OOF artifacts, direct SSE/SST/errors/centering và average-tie ranking; không gọi evaluation.metrics cho recomputation. Compare toàn typed metrics/per-fold statuses với producer: max absolute discrepancy `6.6613381477509392e-16`, atol1e-12,rtol1e-10. Training-mean baseline được check riêng với means của exact outer-train targets; observed target values khớp trusted Task2 arrays. Exact fold IDs/ordered treatment IDs/target/feature/unit alignment PASS; no incomplete OOF reported complete.

Mỗi target/model/stage unique; shared outer fitting contexts across models là intentional pairing, không duplicate attempts. Nine stages/unit gồm6 inner+3 outer. Inner slices không chứa outer test; indices/order khớp approved partition manifests. R²_Lasso204587 pooled negative nhưng median-fold positive là possible unequal fold/outcome denominator behavior, không correction target hay folds.

Per-unit original artifact anchors:

| Model / target | Scientific result fingerprint | Completion manifest fingerprint |
|---|---|---|
| Lasso / 204587_at | `846e8f22bfe1ccda57a25bd130a6d3058c33f8d4f957961cece9fe99d4f094e6` | `67119ac2f76b84ebb49b6a5543a0a57118ca556f3c790be7c9327f1d82e5ed63` |
| Ridge / 204587_at | `296de6b206baa668f9b6751d37eef9e104d99e7535b4e9b21afc61bfc9a4f1b7` | `cea811edfaf6b9465cfb25244a3a2af8b1a081c6b8537d8a8db7954684fd27b2` |
| ElasticNet / 204587_at | `aa556787ce1121db2d5f39fcaf92ba6d57aa7f20962735d801c8f6978f4c112a` | `b5a67fd59e753c988d0025253dcbc8f3bc1de1e19cacf6c13c5c062a454859ee` |
| Lasso / 204808_s_at | `454e865f533d2a0d56b0e14f6e7aec3fabf68b4c81cf23abad9d9fe86cd8e090` | `bb4d6d471b50a95df8fedc5b96956d0e03c921b04c1ab4099852ce74d4e2edb0` |
| Ridge / 204808_s_at | `50ea16b18373274db24f7e71da866db5b1427b5f8c2d73c988792d3b4900d967` | `b1026b9e63b4ce578dd64d59e15b0987cc281fdc46f1c9700e91716ca61fd961` |
| ElasticNet / 204808_s_at | `a7ea269b1cc8ce265aa3b95c0b93c1e4d6eb6c5a942769af5b1ba9d9704c8938` | `263a2368582de16065b44b9e340112b871453462c6726531b7b29957960bb49f` |


Full original locators nằm ở private `completion-fingerprints.json` và `result-table.json`; all6 completed manifests independently verified, toàn108 attempt/finish files mapped/hash checked. Task3 historical registry reference hashes khác smoke payload identity và được giữ riêng.
