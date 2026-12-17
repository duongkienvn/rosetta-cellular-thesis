# THESIS_TASK_0B — Missing dataset acquisition plan

**NO LARGE DOWNLOAD trong Task0B.** Chỉ ListObjectsV2/HEAD và AWS `--dryrun`. Sáu proposed file commands đã dry-run thành công; không bỏ `--dryrun` trước future user authorization. Không raw microscopy images, không source-repository writes.

## Verified source/identity

S3 bucket `cellpainting-gallery`, prefix `cpg0003-rosetta/broad/workspace/`. Hai listings curated/preprocessed đều IsTruncated=false, tổng56 object entries (gồm directory markers). Listing XML/metadata receipts ở ignored `.local/task0b/`; [public object manifest](task0b/DOWNLOAD_OBJECTS.csv) ghi exact keys/size/ETag/HEAD status. ETag không tự là SHA256, multipart ETag không phải simple MD5 guarantee.

- Supporting CDRP-bio = **CDRPBIO-BBBC036-Bray**. Full CDRP-BBBC047-Bray là parent chemical collection, không thay thế tương đương. Current curated listing có full CDRP047 CP/GE nhưng không có curated bioactive036; dùng verified preprocessed036 profiles nếu approval.
- TA-ORF-BBBC037-Rohban có cả curated Parquet và normalized/selected/GE gzip CSV. For aligned methodology audit nên cân nhắc three-file preprocessed bundle; curated augmented profiles là alternative đầu vào, không thay cho same normalized representation.

Metadata-only sources: [curated listing](https://cellpainting-gallery.s3.amazonaws.com/?list-type=2&prefix=cpg0003-rosetta%2Fbroad%2Fworkspace%2Fcurated_preprocessed_data%2F&max-keys=1000), [preprocessed listing](https://cellpainting-gallery.s3.amazonaws.com/?list-type=2&prefix=cpg0003-rosetta%2Fbroad%2Fworkspace%2Fpreprocessed_data%2F&max-keys=1000), [upstream documentation](https://github.com/carpenter-singh-lab/2022_Haghighi_NatureMethods), [paper filtering/identity](https://pmc.ncbi.nlm.nih.gov/articles/PMC10012424/).

## Required bundles / storage

| Dataset | Normalized CP | Selected CP | GE primary | Total compressed bytes | Priority |
| --- | ---: | ---: | ---: | ---: | --- |
| CDRPBIO-BBBC036-Bray |298,314,116|112,143,618|24,681,738|435,139,472|SUPPORTING, medium cost; workbook potential both-QC131 |
| TA-ORF-BBBC037-Rohban |26,199,482|1,049,962|1,997,663|29,247,107|SUPPORTING, low download cost; workbook potential both-QC36 |

Combined464,386,579 bytes (~464.39MB decimal). Optional TA curated augmented CP29,992,505 +GE4,400,312 =34,392,817 bytes. Avoid downloading both representations without purpose. Full CDRP curated CP2,372,611,804 +GE606,047,452≈2.98GB, not proposed core acquisition. Listing exposes TA GE QNORM/ZSPCQNORM alternatives; do not pick a target scale based on model scores. Their scientific role remains NOT_VERIFIED pending source-protocol review.

Compressed object sizes above are verified; decompressed working storage UNKNOWN. Reserve2–5×compressed plus~5GiB scratch/processed headroom as a planning heuristic, not measured expansion ratio. Current workspace free space~145GiB makes this bundle possible; competing jobs/future checkpoints still need budget checks. Prefer chunked reads and don't persist duplicate decompressed CSV without need.

## Exact commands, dry-run only

The following commands were executed with `--dryrun` and successful exit. Source objects also returned HEAD200 with matching Content-Length. Destination paths are relative to thesis root and ignored under data/raw; no downloads were executed.

```powershell
aws s3 cp --no-sign-request --dryrun s3://cellpainting-gallery/cpg0003-rosetta/broad/workspace/preprocessed_data/CDRPBIO-BBBC036-Bray/CellPainting/replicate_level_cp_normalized.csv.gz ./data/raw/rosetta_upstream/CDRPBIO-BBBC036-Bray/CellPainting/replicate_level_cp_normalized.csv.gz
aws s3 cp --no-sign-request --dryrun s3://cellpainting-gallery/cpg0003-rosetta/broad/workspace/preprocessed_data/CDRPBIO-BBBC036-Bray/CellPainting/replicate_level_cp_normalized_variable_selected.csv.gz ./data/raw/rosetta_upstream/CDRPBIO-BBBC036-Bray/CellPainting/replicate_level_cp_normalized_variable_selected.csv.gz
aws s3 cp --no-sign-request --dryrun s3://cellpainting-gallery/cpg0003-rosetta/broad/workspace/preprocessed_data/CDRPBIO-BBBC036-Bray/L1000/replicate_level_l1k.csv.gz ./data/raw/rosetta_upstream/CDRPBIO-BBBC036-Bray/L1000/replicate_level_l1k.csv.gz
aws s3 cp --no-sign-request --dryrun s3://cellpainting-gallery/cpg0003-rosetta/broad/workspace/preprocessed_data/TA-ORF-BBBC037-Rohban/CellPainting/replicate_level_cp_normalized.csv.gz ./data/raw/rosetta_upstream/TA-ORF-BBBC037-Rohban/CellPainting/replicate_level_cp_normalized.csv.gz
aws s3 cp --no-sign-request --dryrun s3://cellpainting-gallery/cpg0003-rosetta/broad/workspace/preprocessed_data/TA-ORF-BBBC037-Rohban/CellPainting/replicate_level_cp_normalized_variable_selected.csv.gz ./data/raw/rosetta_upstream/TA-ORF-BBBC037-Rohban/CellPainting/replicate_level_cp_normalized_variable_selected.csv.gz
aws s3 cp --no-sign-request --dryrun s3://cellpainting-gallery/cpg0003-rosetta/broad/workspace/preprocessed_data/TA-ORF-BBBC037-Rohban/L1000/replicate_level_l1k.csv.gz ./data/raw/rosetta_upstream/TA-ORF-BBBC037-Rohban/L1000/replicate_level_l1k.csv.gz
```

After separate authorization, remove only `--dryrun` to perform the approved specific downloads. Record fresh HEAD/ETag/date/local SHA256 and bytes; current object version IDs are not established from listings. Never broad-sync entire Rosetta/curated/full CDRP by default.

## Metadata, QC, lineage và permissions

Published `RepCorrDF-f232059.xlsx` and pinned idmap metadata already exist locally. Future tasks should use a verified authorized public copy or read-only existing file; record source URL, commit, SHA256 and sheet names. Pinned QC URL: `https://raw.githubusercontent.com/carpenter-singh-lab/2022_Haghighi_NatureMethods/f23205944e17f47d7e8959be71f4b7d25075b191/results/RepCor/RepCorrDF.xlsx`; idmap at same commit `/idmap.xlsx`. These URLs are inherited verified locators; current remote HEAD for them was not separately requested in0B. Local QC hash/provenance checked; do not substitute cached README counts for actual post-download cohort audit.

Need treatment keys, control types, U2OS cell metadata, compound/gene IDs, dose/time fields, plates, normalization lineage, feature/probe mappings and QC filtering verification before scientific readiness. Workbook IDs alone cannot give grouping distributions/replicates/current matrix dimensions. Read metadata embedded in profiles first; any missing ancillary files require source-referenced acquisition, not guessed keys.

Public Gallery data license declaration is CC0; authors source code BSD-3-Clause. [Gallery license](https://github.com/broadinstitute/cellpainting-gallery/blob/main/LICENSE), [authors license declaration](https://github.com/carpenter-singh-lab/2022_Haghighi_NatureMethods#license). These declarations don't authorize republishing collaborative local NCKH changes/results; keep that separate. Cite original datasets/paper, retain attribution, verify object lineage before redistribution.

## Approval requested for a later task, not action taken now

Task0C review should choose whether131/36 potential QC cohorts justify supporting scope, confirm036 identity and necessary representation, authorize the464.39MB bundle or smaller subset, destination-owned storage and post-acquisition audit. All downloads remain pending. No Task0C implementation or model fitting authorized by this plan.
