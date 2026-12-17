# Artifact and publication policy

Trackable after rights verification: independent source, tests, templates, reviewed protocols, small summary tables, scientific reports, figures and provenance manifests. Every scientific output needs experiment ID/configuration, input hashes, feature order, folds, seeds, environment and original evidence locators. Negative results must be retained.

Local-only: `.venv/`, `.local/`, `configs/local.toml`, `.env*`, `references/private/`, `_inherited/`, raw/processed data, full predictions, checkpoints, weights, logs, temporary outputs and locks. The inherited package is excluded from setuptools discovery. Do not build/publish an archive containing ignored private files.

Results are not ignored wholesale: put full predictions under `results/<experiment>/predictions/`, checkpoints under `checkpoints/`, runtime outputs under `runtime/`. Small approved summaries may remain alongside them. Check `git status`, `git check-ignore`, prospective file sizes and publication rights before staging. No stage/commit/push is authorized in Task0A.

Large canonical archives remain external read-only references rooted at ROSETTA_NCKH_ROOT. Manifests contain relative locators and hashes, never personal absolute paths or credentials. A hash identifies bytes, not ownership permission. Do not add an inherited-code license without verified grant.
