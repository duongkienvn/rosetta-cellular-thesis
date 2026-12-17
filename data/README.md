# External data access

`ROSETTA_NCKH_ROOT` anchors source-relative locators in `manifests/datasets.json`. `ROSETTA_DATA_ROOT` optionally anchors data-relative paths via `input_path(relative, kind="data")`. Environment variables override ignored `configs/local.toml`; template: `configs/local.example.toml`.

Inputs remain external and read-only. `open_input` exposes binary read access only. `output_path` resolves paths/junctions and confines outputs to destination data/results/reports/figures. No links are created. Arbitrary Python APIs cannot be made read-only by a path helper: future runners must honor this policy. Never pass NCKH as output to legacy functions.

LUAD profiles/frozen matrices, LINCS-Pilot1 downloads, replicate-QC workbook and treatment metadata were found. CDRP-bio and TA-ORF were not found under inspected data/Role B storage; absence elsewhere is not established. No full feasibility/licensing audit or dataset download occurred.

Original acquisition instructions: local-only `references/private/nckh/data/DATA.md`, `DOWNLOAD_PLAN.md`; full download/provenance manifests remain at original NCKH locations. Verify terms/checksums before a separately authorized download. New matrices belong to ignored `data/processed/`. Approved small manifests/summaries may be tracked.
