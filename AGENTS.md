# Persistent thesis instructions

This is an independent individual graduation thesis repository, not the collaborative NCKH repository. Direction: Generalization & Robust Cross-modal Prediction. Primary CP → GE; secondary GE → CP requires scientific motivation. The working title is provisional. Use THESIS_TASK_0A/0B/... namespaces; never call this NCKH Task 13. Twelve bounded NCKH Role B scopes form inherited collaborative foundations, not new personal thesis results.

## Research boundaries

- Respect Role A batch-correction and Role C MoA-fusion ownership. Do not assume their work was performed by Role B.
- Predictive association does not establish biological causality. Negative results remain research results. Exact paper reproduction requires explicit evidence.
- Thesis-specific evaluation protocols are not frozen in Task 0A. Document scientific decisions before implementation.
- Prevent leakage: fit transformations on fitting partitions according to the frozen protocol; never select hyperparameters or pilot targets using test performance.
- Distinguish treatment-level, gene/compound-grouped and external evaluations. Distinguish pooled OOF R² from median-fold R², positive R² from null-calibrated predictability, and empirical null cutoffs from formal FDR.
- Preserve legacy hyperparameters, alpha grids, seeds, folds, scaling, target populations, QC and missing-value policies. Document necessary adaptations; never claim numerical parity from imports or synthetic checks.
- Legacy MLP native early-stop subsets share scaler statistics with that fit's training partition; do not silently rewrite this behavior or claim perfect internal holdout isolation.

## Execution and artifacts

- Smoke before pilot; pilot before full scale. Estimate workload before expensive execution. Full-scale runs require explicit user approval. Task 0A permits no training or permutations.
- Every experiment needs a unique ID, configuration, dataset/file provenance, fold plan, seeds, environment, warnings, failures and original artifact locators for headline metrics.
- Preserve negative outcomes. Never overwrite canonical outputs or alter a frozen scientific configuration to resume. Validate checkpoint identities/integrity before reuse; result checkpoints are not necessarily fitted estimators.
- Use explicit read-only external inputs via ROSETTA_NCKH_ROOT/ROSETTA_DATA_ROOT or ignored configs/local.toml. No source writes, symlinks or junctions; all new outputs belong to destination-owned storage.
- Review relevant unit/scientific tests, leakage audits, numerical checks and output integrity. Distinguish saved-output verification from model refitting. State NOT_RUN or NOT VERIFIED when appropriate; never claim tests passed without executing them.

## Git and publication

- NCKH source is strictly READ-ONLY: no edit/delete/move/checkout/reset/stash/clean/fetch/pull/commit/push.
- Do not stage, commit or push unless requested. Do not add a license to inherited code without verified rights.
- Inherited materials with uncertain rights belong only in ignored references/private/ or src/rosetta_thesis/_inherited/. They must not enter distributions or public publication. PUBLICATION_PERMISSION_NOT_VERIFIED is not publication approval.
- Never expose credentials, personal absolute paths, raw datasets, full predictions, checkpoints or large weights in Git. Small authorized reports/configurations/summary tables may be tracked; results are not ignored wholesale.
- Attribute collaborative foundations separately from new individual work. See docs/migration and references/nckh/REFERENCE_MANIFEST.json.

## Workflow

Only execute the authorized task. Do not start the next task automatically. Report concrete blockers and unverified assumptions.

- After every authorized thesis task, create a standalone Vietnamese handoff retaining English technical terminology and a private review bundle ZIP under `.local/review-bundles/`.
- Each bundle must include a standalone master review document, supporting reports, lightweight scientific evidence, verification results and a SHA256 manifest. Keep private evidence, bundles and ZIP archives Git-ignored; exclude raw datasets, full checkpoints, model weights, environments and secrets.
- Stop after every authorized task for user/ChatGPT review. Do not approve the research scope or start the next task automatically.
- Commit/push only after user/ChatGPT approval and an explicit user request to commit/push. Review candidate files, publication hygiene, tests and staged diff first.
- Work on `develop`. Merge into `main` only at explicitly approved milestones; never merge automatically after completing a task.
