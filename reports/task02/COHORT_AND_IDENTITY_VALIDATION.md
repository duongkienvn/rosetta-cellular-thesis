# THESIS_TASK_02 — Cohort/identity validation

All identities remain exact strings: no trim/case/dose repair. Raw duplicate headers checked before pandas parsing; raw exact plate/well composites unique in all4 products. Missing treatment/plate/well keys, inconsistent control annotations and conflicting group maps fail. Metadata is read as strings, numeric features explicitly float64.

| Dataset | Retained treatments | Perturbation groups | CP wells | GE wells |
| --- | ---: | ---: | ---: | ---: |
| LUAD |197|69|1768|1576|
| LINCS |1140|511|5628|3343|

These are recomputed observed values, not substitutes for measured counts. Strict finite RepCor>Rand90Perc independently in CP and GE; missing/nonfinite/equality never pass. Final cohort is both-QC AND actual exact-profile overlap, minus exact negcon. Positive-control-like treated constructs are not removed by name/replicate size. QC decisions for every observed treatment, CP-only/GE-only identities, absent-QC/profile matches and exclusions are private JSON; full expected historical cohorts match exactly, not just counts.

LUAD uses x_mutation_status↔allele; CP Metadata_NCBIGeneID checked exactly against approved treatment_gene_mapping NCBIGeneID, one-to-one gene-symbol crosswalk, and matched construct IDs Metadata_broad_sample↔pert_mfc_id. Group identities are perturbation genes, never predicted GE target genes. LINCS uses Metadata_pert_id_dose↔pert_id_dose; CP Metadata_pert_id agrees with raw GE pert_id and historical compound map for every retained row. Dose20/20.0 mismatches remain unmatched outside retained cohort, never normalized silently.

Row order is lexical Unicode treatment order, common across X/y/rows; per-row CP/GE replicate counts stored. Controls validated from exact key plus pert_type/control_type, excluded from cohorts and preserved separately. QC uses reproducibility from both assays: all generalization statements remain QC-conditioned, not prospective unselected-population claims. Detailed private cohort JSON, rows.csv and saved-output-verification evidence accompany review; no full identities published in tracked reports.
