# THESIS_TASK_0B — Dataset feasibility audit

Descriptive reads trên local existing datasets; không fit preprocessing, aggregate/freeze thesis datasets hoặc tạo splits mới. Exact personal paths/file inventories ở ignored `.local/task0b/`; public locators relative `ROSETTA_NCKH_ROOT`. Evidence tables: [dimensions](task0b/DATASET_DIMENSIONS.csv), [grouping](task0b/GROUPING_FEASIBILITY.csv), [common spaces](task0b/COMMON_SPACES.csv), [compatibility matrix](task0b/DATASET_COMPATIBILITY_MATRIX.csv).

## Identity và availability

**CDRP-BBBC047-Bray và CDRPBIO-BBBC036-Bray không đồng nghĩa.** Upstream paper dùng bioactive subset; curated S3 có full CDRP047 nhưng listing hiện không có curated CDRPBIO036. Do đó supporting “CDRP-bio” phải trỏ đúng036. [Paper, dataset filtering](https://pmc.ncbi.nlm.nih.gov/articles/PMC10012424/), [upstream dataset/matching documentation](https://github.com/carpenter-singh-lab/2022_Haghighi_NatureMethods#datasets).

Known storage đã kiểm tra: source `data/raw`, `data/processed`, Role B download/matrix locators, destination configured roots và sibling project directories. Chỉ có hai sibling repos; không tìm toàn ổ đĩa hoặc user home. Missing ở đây không chứng minh absent toàn máy.

Public upstream expected pipeline dimensions (documentation, **không measured missing-dataset shapes**): LUAD GE978/normalized CP1569/selected291; LINCS978/1670/119; CDRP-bio977/1570/601; TA-ORF978/1677/63; fullCDRP977/1565/727. These describe processed analysis spaces, not every raw union schema. TA paper/repository reverse-feature counts are not fully reconciled here; obtain profiles and exact loader lineage before a reproduction claim.

| Dataset | Existing local products | Missing / readiness |
| --- | --- | --- |
| LUAD-BBBC041-Caicedo | raw normalized/selected CP, GE gzip CSV; curated CP/GE Parquet; frozen forward/reverse/transfer matrices; QC và gene metadata | Ready cho audit/evaluation design, không tự động prospective readiness |
| LINCS-Pilot1 | Task9 normalized/selected CP và GE gzip CSV; harmonized Parquet; replicate/treatment metadata; manifests | Input missing/extremes và target scale cần policy review |
| CDRPBIO-BBBC036-Bray | Published QC worksheet, public object metadata | No local CP/GE profiles found; scientific readiness BLOCKED |
| TA-ORF-BBBC037-Rohban | Published QC worksheet, public curated/preprocessed object metadata | No local CP/GE profiles found; scientific readiness BLOCKED |
| Full CDRP-BBBC047-Bray, identity clarification | Public curated/preprocessed listings; workbook | Không chọn làm core; không lấy dimensions/QC của bioactive subset gán cho full set |

## Actual measured products, controls và matching

Counts features loại metadata, đo toàn bộ file bằng chunked descriptive reads. “Controls” dưới đây là exact match-key `negcon`, không suy luận mọi positive/vehicle control qua tên compound.

| Product | Wells | Numeric features | negcon wells | Noncontrol treatment IDs | Plates |
| --- | ---: | ---: | ---: | ---: | ---: |
| LUAD CP normalized | 6,144 | 1,783 | 320 | 593 | 16 |
| LUAD CP selected | 6,144 | 291 | 320 | 593 | 16 |
| LUAD GE | 4,232 | 978 | 8 | 528 | 16 |
| LINCS CP normalized | 52,223 | 1,783 | 3,264 | 9,394 | 136 |
| LINCS CP selected | 52,223 | 1,212 union-schema | 3,264 | 9,394 | 136 |
| LINCS GE | 27,837 | 978 | 1,485 | 8,369 | 75 |

Duplicate plate-well pairs: zero trong cả6 products; match keys không missing. Exact noncontrol CP/GE overlap: LUAD525, LINCS6,984. Không case-fold/alias-repair/dose-string-repair. Dose20 key formatting khác giữa assays (`20.0`/`20`) là identity risk ngoài retained cohort; không âm thầm harmonize.

| Existing QC-conditioned product | Rows | CP features | GE targets | Retained wells CP/GE | Replicates min/median/max CP; GE |
| --- | ---: | ---: | ---: | --- | --- |
| LUAD forward | 197 | 291 | 978 | 1,768 /1,576 | 8/8/64; 8/8/8 |
| LUAD reverse representation | 197 | 1,569 | 978 | same cohort | same identities |
| LUAD harmonized transfer | 197 | 1,347 | 978 | same cohort | same identities |
| LINCS harmonized transfer | 1,140 | 1,347 | 978 | 5,628 /3,343 | 2/5/5; 2/3/4 |

Existing matrices được inspect, không tạo cohort mới. GE và LUAD matrices finite; LINCS transfer CP có2,664 nonfinite entries. Raw replicate distributions có large positive-control groups: CP hai compound-dose IDs có1,632 wells, GE maxima844. Những rows đó không nằm retained1140; không gọi raw repeated control-like rows là independent treatments.

Curated LUAD metadata inspection: CP Parquet6144×1792 schema columns gồm1783 CP features,92,052,602 bytes; GE4232×986 gồm978 targets,20,995,093 bytes. Historical code uses upstream normalized/selected CSV and exact original metadata, not an automatic replacement with these curated augmented products. Local file-format/size inventory: `.local/task0b/local-data-files.json`.

LUAD gene alleles, LINCS compound-dose; measured cell line A549 cả hai. GE metadata: LUAD96h, LINCS24h; CP exposure time chưa xác minh từ available columns. LUAD dose sentinel−666 không là dose thực. LINCS retained doses0.04,0.12,0.37,1.11,3.33; GE dose unit `um` cho treated rows. CP dose field không có unit label đủ độc lập để tự chứng minh physical equivalence. Batch identities khác nhau; raw LINCS có5 CP batches. Không thể tách genetic-vs-compound effect khỏi dataset/time/assay effect.

## Missingness, variance và numerical concerns

| Raw product | Missing | Infinite | >5% nonfinite columns | Zero finite variance | Descriptive historical-rule eligible |
| --- | ---: | ---: | ---: | ---: | ---: |
| LUAD CP normalized | 1,023,180 | 184,116 | 214 | 0 | 1,569 |
| LUAD CP selected | 0 | 0 | 0 | 0 | 291 |
| LINCS CP normalized | 138,246 | 0 | 36 | 20 | 1,727 |
| LINCS CP selected | 38,952,246 | 0 | 1,093 | 0 | 119 |

GE products không có missing/infinite/zero-variance columns. Std là sample SD trên finite observations; all-missing columns không tính là zero variance. Historical descriptive eligibility: nonfinite fraction≤.05 và SD≥1e−4, không phải policy mới đã chọn.

Raw CP max finite magnitude LUAD≈2.90e6, LINCS≈2.42e19; raw selected LINCS có7 columns với values>1e6. Điều này không mâu thuẫn Task9.4 về các common/filtered subspaces: phạm vi columns khác nhau. Existing transfer CP max LUAD≈3.87e4, LINCS4e18. Globally selected LINCS union1212 còn119 sau missingness rule; trong228 common selected names chỉ43 qua LINCS missingness criterion. Không tự lấy43 làm frozen thesis inputs.

Historical normalization sử dụng supplied negative-control-normalized products; raw pre-normalization control MAD/scaler arrays chưa có đầy đủ. Source-only model scaling không undo assay normalization hoặc upstream global selection. Full raw eligible1727 không đồng nghĩa paper filtered1670; representation/loader và population phải phân biệt. Published feature dimensions là expected pipeline outputs, không raw file schema. [Upstream profile descriptions](https://github.com/carpenter-singh-lab/2022_Haghighi_NatureMethods#cp-l1000-profile-descriptions).

## Group-aware evaluation

| Retained cohort | Groups | Singletons | Median rows/group | Max | Largest groups |
| --- | ---: | ---: | ---: | ---: | --- |
| LUAD | 69 genes | 39 | 1 | 26 | TP53 26; KEAP1 13; BRAF/EGFR12; KRAS11 |
| LINCS | 511 compounds | 234 | 2 | 5 | Max5 dose rows/compound |

Retained mapping có zero missing/ambiguous group IDs và zero duplicate treatment IDs. Perturbation gene khác GE target gene. LUAD grouped9 outer/5 inner đã có historical evidence; TP53-only fold làm median-fold statistic nhạy với unequal groups. Proposed3/5/9 outer và3/5 inner đều có đủ group counts ở hai retained cohorts; actual balanced partitions, outcome variance và estimability còn phải validate sau approval. Không tạo split mới. Multi-dose rows phải cùng compound group ở cả inner/outer; nếu dùng biological replicate rows sau này cần group cùng treatment trước.

Đọc trực tiếp saved Task8 grouped plan: outer test21–26 rows/1–9 genes, outer training60–68 genes; inner minimum47 training genes và8 validation genes; zero inner/outer group overlap. Đây là verification saved splits, không generation/freeze thesis folds. Receipt: `.local/task0b/historical-group-fold-checks.json`.

QC workbook-only both-pass ID intersections: LUAD197; LINCS1140; TAORF36; full CDRP3; CDRP-bio131. Đây không là verified local dimensions của missing datasets. Workbook GE nonfinite correlations: LINCS48, TAORF23; full CDRP CP216. Legacy strict reader không đọc được mọi worksheet; audit riêng ghi invalid cells và strict comparisons không cho chúng pass, không sửa QC rules. Không freeze imputation/QC cho future thesis.

CDRP-bio compound/dose grouping và TA-ORF gene/ORF crosswalk chưa verify khi profiles thiếu: group counts, singleton distribution, largest groups, missing/ambiguous identities và feasible nested folds đều **NOT_VERIFIED**. Không lấy131/36 QC IDs thay số independent biological groups hoặc mặc định9×5 CV; cần post-acquisition mapping/replicate/outcome-variance audit. Full CDRP3 potential both-pass IDs là cảnh báo feasibility, không là frozen final cohort.

## Cross-dataset compatibility và matched controls

Exact raw normalized CP shared names1,559; historical QC/filter-conditioned common CP1,347; selected common228; GE shared978. Ordered exact lists/hashes giữ `.local/task0b/compatibility-identities.json`, không commit unpublished full selection lists. [Common-space metadata](task0b/COMMON_SPACES.csv).

Pinned upstream probe mapping:978/978 GE targets có unique probe→symbol row, zero duplicate probes, zero ambiguous symbol mappings; functional-annotation coverage975 là câu hỏi khác. L1000 probe-style labels không chứng minh assay là Affymetrix. Target identities aligned không chứng minh equal units. Actual source idmap/path/hash ở private evidence; gene annotation không tự là matched acquisition lineage.

CP family parsing nhận diện compartment/family/channel trong names; common identities không bảo đảm cùng microscope, segmentation, measurement scale hoặc quality. GE current products là supplied processed readouts; batch/reference normalization, 96h-vs24h và perturbation mechanisms khác. Absolute external R² có thể tính nhưng **biological/deployment interpretation BLOCKED** khi measurement/target-scale estimand chưa hòa giải. Không dùng destination GE moments để sửa scale. Candidate secondary diagnostics: rank/Pearson correlation, source-mean-relative errors, prediction dispersion, coverage/failure rate; correlation không chứng minh calibrated level prediction, near-constant targets phải báo undefined. Không tự chọn metric sau khi xem external outcomes.

| Direction | Computational status | Matched controls bắt buộc đề xuất |
| --- | --- | --- |
| Within LUAD | FEASIBLE | Treatment/grouped CV cùng features/targets/policies với transfer representation |
| Within LINCS | CONDITIONALLY_FEASIBLE | Compound/treatment CV cùng input space, fold-local missingness/variance/scaling và target policy |
| LUAD→LINCS | CONDITIONALLY_FEASIBLE; target-scale interpretation gated | Within-LUAD source diagnostic + within-LINCS destination control; compare external on đúng same LINCS evaluation rows, targets, units/metrics |
| LINCS→LUAD | CONDITIONALLY_FEASIBLE; target-scale interpretation gated | Within-LINCS source diagnostic + within-LUAD destination control; compare external on đúng same LUAD rows/targets |

Source within performance không là destination control. Sample sizes197 vs1140 gây learning-curve confound; size-matched source sensitivity là optional, không tự resample ở0B. Local source tuning phải group-aware; destination controls tune chỉ trong their own training folds. Outcome-conditioned cohort QC tiếp tục hạn chế prospective claims dù transformations fold-local.

Tất cả12 ordered pairs của4 intended datasets và4 diagonals nằm [compatibility matrix](task0b/DATASET_COMPATIBILITY_MATRIX.csv). Các pairs có missing profiles: BLOCKED availability, scientific compatibility NOT_VERIFIED; U2OS vs A549/ORF vscompound/time differences chỉ là known metadata risks. Full CDRP là separate naming clarification, không giả thành fifth required execution dataset. Không yêu cầu thực thi mọi pair.
