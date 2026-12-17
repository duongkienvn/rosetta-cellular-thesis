# Rosetta Cellular Thesis

Independent graduation thesis on **Generalization & Robust Cross-modal Prediction**. Primary direction: Cell Painting morphology (CP) → L1000 gene expression (GE). GE → CP requires additional scientific motivation.

Working title: *Investigating the Generalizability and Robustness of Machine Learning Models for Gene Expression Prediction from Cellular Morphological Profiles*. The title is provisional.

Small cohorts, correlated predictors and distribution shifts motivate multi-dataset prediction, unseen genes/compounds, cross-dataset transfer, regularized regression, numerical stability, robustness and stable predictive associations. These are proposed directions. Task 0A runs no thesis model and freezes no new scientific protocol.

## Collaborative foundation

This repository has independent Git history. It inherits collaborative Role B foundations from [gene-rna-protein](https://github.com/nhanta/gene-rna-protein): preparation, Lasso/scikit-learn MLP, nested evaluation, null calibration, selected grouped/external studies and biological interpretation. Collective research is not claimed as individual contribution. New work currently consists of infrastructure and migration verification.

All inherited local materials are **PUBLICATION_PERMISSION_NOT_VERIFIED**. Original references live in ignored `references/private/nckh/`; adapted modules in ignored `src/rosetta_thesis/_inherited/`, excluded from distributions. The public checkout does not redistribute these materials. No license grant is asserted for inherited code/results or datasets.

## Architecture

```text
configs/                     task declaration and local configuration template
data/manifests/              external data locators, no dataset copies
src/rosetta_thesis/           paths, provenance and read-only availability CLI
src/rosetta_thesis/_inherited/ ignored adapted legacy dependency closure
tests/                       non-training verification
references/nckh/             reference provenance manifest
references/private/nckh/     ignored originals
docs/migration/              audit, manifest, model inventory and verification
docs/research-context/       sanitized context
planning/                    standalone task handoff
scripts/                     read-only model artifact inventory
experiments/ results/ reports/ figures/ thesis/  documented output ownership
```

## Setup and usage

Use Python 3.13. Direct dependency pins match source installed metadata inspected at migration time; this does not establish historical run equivalence. The transitive snapshot contains no personal editable path.

```powershell
python -m venv .venv
.venv/Scripts/python -m pip install -c requirements-snapshot.txt -e ".[dev]"
Copy-Item configs/local.example.toml configs/local.toml
```

Fill ignored TOML with machine-local paths, or set `ROSETTA_NCKH_ROOT` to the existing source checkout and `ROSETTA_DATA_ROOT` to its data directory. Environment variables take precedence. See [data policy](data/README.md). Inputs remain read-only; outputs belong to destination storage. No dataset download command runs automatically.

```powershell
.venv/Scripts/python -m rosetta_thesis --help
.venv/Scripts/python -m rosetta_thesis --inventory
.venv/Scripts/python -m pytest -q tests/test_infrastructure.py tests/test_review_corrections.py tests/test_task04_authorization_corrections.py
```

A public clone can use the infrastructure independently; private legacy tests skip when unpublished modules are absent. Authorized local users can import `rosetta_thesis._inherited.cp_to_ge_lasso` from the editable checkout with explicit input paths. Do not run legacy training entry points in Task 0A.

## Workflow and current status

**Phase1 research infrastructure APPROVED (2026-12-17).** User confirmed independent ChatGPT approval of Task4 and bounded corrections v2. Task1–4 engineering is complete: independent contracts, validated dataset/target manifests, deterministic evaluation/preprocessing and guarded scalar model/persistence engine. See [approval and milestone record](reports/task04/APPROVAL_AND_PHASE1_MILESTONE.md) and [Task4 handoff](planning/THESIS_TASK_04_HANDOFF.md).

No actual research execution grants are active; the reviewed approval registry stays empty. Task5 requires separately reviewed exact smoke records and has not started. Two-worker progress remains NOT_READY; an initially approved smoke may use one worker as a conservative execution-only restriction. Scientific protocol v0.1.0 is unchanged. Synthetic fitting budgets are exhausted for the reviewed corrections; use non-fitting checks, not an unrestricted model-test rerun.

The Task01/Task0A notes below describe historical foundation checks.

Task01 infrastructure implemented for review: typed contracts, destination guards, versioned fingerprints, exclusive artifact manifests, owner-safe locks/resume and structured events. No model training or dataset/panel/fold materialization. See [Task01 handoff](planning/THESIS_TASK_01_HANDOFF.md) and [contract/threat-model documentation](reports/task01/DATA_AND_ARTIFACT_CONTRACTS.md).

Review corrections: job artifacts now require a complete `RunIdentity` and artifact manifest schema2; schema1 manifests are rejected without migration. Portable artifact names reject slash/case aliases and reserved completion names. Model contracts accept only canonical `Lasso`, `Ridge`, `ElasticNet` identifiers. See [correction evidence](reports/task01/REVIEW_CORRECTIONS.md).

```powershell
.venv/Scripts/python -m rosetta_thesis --validate-config configs/experiments/task01.toml
.venv/Scripts/python -m pytest -q tests/test_infrastructure.py tests/test_review_corrections.py tests/test_task04_authorization_corrections.py
```

Fresh public checkout: after installing pytest, run `python -m pytest -q tests/test_infrastructure.py tests/test_review_corrections.py` for the independent standard-library runtime checks. No private directories or manual `.local` creation are needed. Test setup creates a unique destination-owned `.local/pytest-*` directory; it does not clean unrelated directories. Full foundation verification also needs the project's scientific dependencies. `python -m pytest -q -m legacy_reference` explicitly selects optional historical checks; they skip when private references are absent. Full public suite reports those skips separately.

Independent runtime uses the Python standard library; the scientific dependencies remain pinned for later tasks and historical foundation tests. Protocol approval and execution authorization are separate. Output guards are application-level checks, not an OS sandbox. No ambiguous lock is automatically stolen or deleted.

Task 0A initializes the foundation and verifies non-training utilities. No new scientific results or approved thesis evaluation protocol. Later work follows reviewed protocol → smoke → pilot → approved full scale, with provenance/configuration/folds/seeds/environment and preserved negative results. Saved-output verification differs from refitting.

Start with [Task 0A handoff](planning/THESIS_TASK_0A_HANDOFF.md), [migration report](docs/migration/MIGRATION_REPORT.md), [verification](docs/migration/TASK_0A_VERIFICATION.md) and [trained-model inventory](docs/migration/TRAINED_MODEL_INVENTORY.md). Source attribution and artifact locators: [reference manifest](references/nckh/REFERENCE_MANIFEST.json).

Foundational citation recorded by NCKH: Haghighi et al., Nature Methods (2022), DOI `10.1038/s41592-022-01667-0`. Verify upstream/data terms before redistribution.
