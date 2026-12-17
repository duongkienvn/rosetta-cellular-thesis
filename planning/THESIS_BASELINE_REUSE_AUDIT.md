# THESIS_TASK_0B — Historical baseline reuse audit

Evidence: canonical V2 registry37 rows, original configurations/fold locators, saved-state coverage, Task10.4 validator và targeted checkpoint reads. [All37 reuse decisions](task0b/BASELINE_REUSE_MATRIX.csv), [configuration fingerprints](task0b/BASELINE_FINGERPRINTS.csv). Full original registry/protocols nằm `.local/task0b/baseline-original-registry.csv` và `baseline-protocols.json`; không tái công bố historical performance tables.

## Reuse semantics

DIRECT_REUSE chỉ trong **đúng unchanged historical estimand/protocol** hoặc reuse annotation/provenance metadata. Không có nghĩa directly paired baseline cho một thesis protocol chưa được freeze. Khi input selection, cohort, targets, folds, tuning objective, missingness, scale hoặc metric thay đổi, cần REFIT_REQUIRED cho fair paired benchmark; không phải mọi inherited result đều bắt buộc retrain.

RECOMPUTE_METRICS_FROM_SAVED_PREDICTIONS áp dụng metrics mới chỉ khi saved outcomes/units/sample alignment đủ và metric được predeclare; Task0B chưa recompute scientific scores. HISTORICAL_REFERENCE_ONLY dùng để contextualize selected/sensitivity/engineering results. NOT_APPLICABLE cho unrun/deferred registry rows, không gọi chúng completed baselines.

## Family-level compatibility

| Canonical IDs / family | Population/representation/targets | Folds, preprocessing/tuning | Saved outputs/states và decision |
| --- | --- | --- | --- |
| LASSO_FULL_FORWARD | LUAD197; globally selected291CP→978GE | Historical9 outer treatment groups/5 shuffled inner; train-only X/y scaling;28 positive alphas;seed42 | Full OOF/fold/search diagnostics, partial scaler means, không complete coefficient vectors; DIRECT_REUSE unchanged; new protocol REFIT_REQUIRED |
| LASSO_FULL_REVERSE | Same197;978GE→1569CP | Same fold identities, scaling/grid | Saved predictions usable; no full fitted model state; contextual secondary only |
| LASSO_REPEATED_NULL_FORWARD/REVERSE | Same real populations | Fixed alpha.1 global-y refit,10 draws; pooled target-repeat linear q99+.2 strict fold-median decision | DIRECT_REUSE only original calibration; not formal FDR or grouped exchangeability test |
| MLP_V1_PILOT / MLP_V2_CP_to_GE / MLP_V2_GE_to_CP | Historical selected89 per direction, success/category selection limitations | Saved folds, sklearn native early stopping; variants differ | HISTORICAL_REFERENCE_ONLY; do not choose thesis targets from pilot performance |
| TASK10_FULL_MLP / TASK10_NULL_* | LUAD197, full978/1569 targets |9×5,12 real grid candidates; real seed0; null fixed modal configuration10 repeats | DIRECT_REUSE unchanged predictions/scores; representative numeric states for2 targets only; new feature/protocol comparison REFIT_REQUIRED |
| TASK7_7A…7E |89 targets/direction, plate/loss/alpha/OLS sensitivities | Historical shared folds; intentional variants | HISTORICAL_REFERENCE_ONLY for sensitivity, no automatic paired thesis reuse |
| TASK8_GROUPED |197 treatments/69 genes;89 targets/direction |9 outer/5 inner GroupKFold by perturbation gene; fixed-alpha grouped-plan null but global treatment permutation | DIRECT_REUSE for exact selected historical design; full-target/new-fold/local-selection baseline REFIT_REQUIRED |
| TASK9_TRANSFER | LUAD197/LINCS1140;1347CP/978sharedGE,89 evaluated targets | Source-only median imputation, variance filter, X/y scaling;5 group-aware inner source tuning;fixed-alpha transfer null | Saved external predictions can support RECOMPUTE_METRICS_FROM_SAVED_PREDICTIONS under same scale; no complete main-model state and missing full matched-within controls |
| TASK95_A/B/C | Four-target sensitivities, same source/destination contexts;C selected228 |A historical baseline;B source bounds;C alternative input space | Reference sensitivity;16 main +2smoke numeric linear states forB/C enable exact-space coefficient/inference analysis, not generic all-target model |
| TASK11_* | Annotation/reliability/redundancy/enrichment context | Historical cohorts/backgrounds; no causal claims | Annotation metadata DIRECT_REUSE with lineage check; result summaries HISTORICAL_REFERENCE_ONLY |
| TASK9_MATCHED_WITHIN, FULL_NULL, GE_TO_CP, FULL_TARGETS, TASK7_EXTENDED | Unrun/deferred rows | No completed full experiment | NOT_APPLICABLE; don't invent baselines |

Detailed37-row table also covers PREP_QC, TASK9_PREP/LIFECYCLE, TASK94, TASK5/6 and engineering/reference rows. Dataset/output hashes and exact target IDs remain in original configs and private protocol inventory; [fingerprint table](task0b/BASELINE_FINGERPRINTS.csv) enables exact lookup without duplicating weights.

R² must distinguish pooled OOF vs median outer folds. Main legacy nulls pool target-repeat medians; Task8 uses median-of-repeat target summaries before q99, so thresholds across designs are not identical estimands. Fixed reference null doesn't replay tuned model selection. Existing upstream/global representation choice remains outside CV; future fold-local selection is a methodology change, not a bug fix to historical results.

## Environment

Original Lasso configs: Python3.13.5, NumPy2.2.3, pandas3.0.0, sklearn1.9.1, SciPy1.18.1. Full MLP config: NumPy2.5.4/pandas3.1.0, same Python/sklearn/SciPy. Current destination pins match latter direct packages. Saved outputs do not require rerunning old environment; exact refit parity remains NOT VERIFIED. Don't silently upgrade dependencies to reconcile scores.

## MLP saved-state reconciliation

**Conclusion: INVENTORY_DETECTOR_MISSED_STATE_SCHEMA; STATES_PRESENT_AND_LOCATED.** Task0A “no MLP weights/biases” conclusion was too broad. Actual numeric schema uses top-level `model_states`, each fold has `x_mean`, `x_scale`, `y_mean`, `y_scale`, `activation`, `output_activation`, `coefs`, `intercepts`. Detector searched `coefs_`/`weights` and missed `coefs`; similarly missed scaler names. `restored_best_validation_weights` diagnostic is not the evidence.

Canonical source checkpoints:

- `work/role-b/results/task10-1-full-scale-mlp-2026-12-12/checkpoints/real/CP_to_GE/203379_at.json`:9 outer-fold states,6,517,235 bytes; SHA256 `b137b11079954c3d013f6dd33ecf30bca2951a7bcdbee114b8e9ecf42f228918`.
- `work/role-b/results/task10-1-full-scale-mlp-2026-12-12/checkpoints/real/GE_to_CP/Cells_Texture_SumAverage_ER_10_0.json`:9 states,19,232,843 bytes; SHA256 `da316d7f44b245fee52eecf5d517dfa6b5f8d7097e019cd3903eed77f518ebed`.

Both have hash-identical copies under `task10-1-1-parallelism-optimization/scientific/checkpoints/real/<direction>/`. Four physical records =36 physical fold copies, **18 unique states for2 targets**, not36 independent models. Canonical files total25,750,078 bytes; no copies migrated.

Current targeted inspection: expected hashes match, layer/scaler dimensions/positive scales valid for all18 unique states and their duplicates. `saved_model_state_coverage.csv` agrees2×9; `scientific_verification.json` records historical18-fold verification. `common.py:state_of/reconstruct` explicitly serializes numeric weights/biases and validator compares reconstructed held-out predictions; `verify_science.py` counts actual states. Current numerical inference parity NOT_RUN; do not confuse historical receipt with new verification.

Inference possible for these fold estimators under original feature order/input representation and stored transforms; feature order/training partitions come from bound protocol/fold/data fingerprints, not solely weight arrays. Nonlinear family attribution requires predeclared method; raw MLP weights are not direct feature importance. Optimizer state not present; exact Adam continuation unavailable. Other targets remain prediction/metric checkpoints without complete fitted states.

Correction appended to [Task0A inventory](../docs/migration/TRAINED_MODEL_INVENTORY.md); original audit text preserved. Detailed per-file schema/hash receipts: `.local/task0b/mlp-reconciliation.json`. Full13.30GB scan and unpickle were not repeated.

Private per-experiment detailed audit: `.local/task0b/BASELINE_REUSE_DETAILED.csv` joins all37 original registry rows (population/representation/target selection/preprocessing/folds/tuning/metrics/null/artifact/limitations) to reuse decisions and verified config/environment/state evidence. Unknown family-specific fields stay NOT_VERIFIED; experiment fingerprint is not substituted for dataset fingerprint. This detailed inherited evidence is ignored, not public.
