# Task 0A verification

Ngày: 17/12/2026. Chỉ non-training checks; không fit estimator, chạy permutations, tải data hoặc sửa source.

## Commands thực tế và results

| Command / check | Result |
| --- | --- |
| `Get-Location`; `git rev-parse --show-toplevel`; `git branch --show-current`; `git rev-parse HEAD`; `git status --porcelain=v1`; `git remote -v` | Destination identity đúng |
| `git --no-optional-locks -C ../gene-rna-protein ...` với rev-parse/branch/status/remote | Source branch_b, expected HEAD; no mutation command |
| Local sibling/parent discovery, filtered `rg`, Get-Content và Python AST/document reads | Local artifacts actual, không dùng remote clone |
| `python -m venv .venv` | PASS, isolated destination Python 3.13.5 |
| `.venv/Scripts/python -m pip install -e ".[dev]"` | PASS, source/global environment không sửa |
| `.venv/Scripts/python -m pytest -q` | PASS: 9 tests, 3.42s trong final post-manifest run |
| `.venv/Scripts/python -m rosetta_thesis --help` | PASS, CLI chỉ help/inventory |
| `.venv/Scripts/python -m rosetta_thesis --inventory` | LUAD upstream/frozen, LINCS-Pilot1, QC, metadata AVAILABLE; CDRP-bio/TA-ORF missing trong configured locations |
| `.venv/Scripts/python -m compileall -q src tests scripts` | PASS, destination bytecode only |
| `.venv/Scripts/python -m pip check` | PASS, no broken requirements |
| Python `pip freeze` filtered editable path → requirements-snapshot.txt | PASS, no machine path in snapshot |
| `.venv/Scripts/python .local/task0a/verify.py` | 11 modules import; 113 functions/classes identical AST after import normalization; 18 complete linear-state schemas (16 main + 2 smoke); no migrated hash failures |
| `python scripts/inventory_models.py --source ../gene-rna-protein` | Read-only full JSON inventory; report and local metadata |
| `python scripts/summarize_model_inventory.py` | Experiment/run storage totals, state categories, reuse/retrain boundaries |
| `git check-ignore` trên private references, inherited modules, local config, environment, raw data, predictions/checkpoints | PASS, all representative local-only paths ignored |
| `git ls-files --cached --others --exclude-standard` + Python size/path/credential-pattern scan | PASS tại scan: no personal absolute paths, binary/large artifacts hoặc credential matches |
| `git diff --cached --stat` | Empty: no staging |

## Scientific utility checks

Nine tests cover read-only stream/path escape rejection; atomic checkpoint roundtrip/no-overwrite/tampering; deterministic R²; nested fold exact coverage and isolation with malicious fold rejection; Lasso/MLP defaults/model construction without fitting; strict QC/exact matching/tiny mean aggregation; original/adapted hashes; synthetic empirical linear q99+0.2 strict decision.

113 function/class ASTs giữ nguyên sau normalize import statements. Raw AST comparison khác ở lazy relative import trong parallel finalizer; không che sự khác biệt này. REPO anchor thay đổi filesystem semantics. Import/hash/AST/synthetic checks không chứng minh numerical training parity.

## Source preservation evidence

`.local/task0a/source-status-before.txt` và `source-status-after.txt` byte-identical. Source HEAD/branch không đổi. Baseline 67,387 source files trong branch_b, Role B, data và relevant context: no size/mtime changes; original migrated source SHA256 không mismatch. Không claim hash toàn bộ multi-GB raw datasets hoặc .git/IDE bytes. Source `.venv` và nested branch_b `.venv` chỉ đọc metadata; không execute/install vào chúng.

Source root environment isolated; nested branch_b environment có `include-system-site-packages=true`, vì vậy installed metadata không chứng minh mọi historical runtime giống destination. Historical NumPy/pandas variation được canonical context ghi nhận. New environment snapshot chỉ đại diện Task0A destination.

## Failures đã sửa và NOT_RUN

Trong execution: một long shell documentation command bị execution policy chặn; viết bằng apply_patch thành công. Một patch trùng delete/add target bị tool từ chối trước mutation; đã sửa. Hai helper snippets lỗi syntax/console encoding trước check hoàn tất; đã sửa/đọc lại. Initial raw-AST equality không pass do relative import adaptation; normalized comparison pass và giữ rõ giới hạn. Initial inventory quá chậm được dừng ở process do task tạo, tối ưu key lookup và chạy lại; không dừng experiment source.

NOT_RUN: historical training suites, estimator fit, new research predictions, inference numerical parity, model/permutation refit, full-scale runs, dataset download, full feasibility audit và public publication. Lý do: ngoài authorized Task0A hoặc không cần để verify initialization. Source model checkpoints không bị rewrite.

## Readiness và remaining blockers

Technical foundation/import/configuration/data lookup hoạt động; source preserved theo evidence nêu trên. Public redistribution của inherited content bị chặn đến khi rights verified; materials đã quarantine nên không chặn local review. CDRP-bio/TA-ORF availability và runnable grouped/transfer/biology adaptation deferred. Stop sau Task0A, review handoff trước Task0B.

Public TOML configuration parsing PASS; setuptools SOURCES.txt không chứa _inherited hoặc references/private. Final pytest output lưu `.local/task0a/pytest-final.txt`.

Final inventory: 67,372 files / 13,298,423,091 bytes; zero JSON parse errors. 18 numeric linear schemas pass (16 main, 2 smoke). Archive central directory inventory: 3 ZIP/NPZ, zero serialized estimator members; 22 Parquet metadata schemas read. No new predictions/fitting. Legacy atomic JSON exclusive-publication check nâng tổng tests lên 9. Pytest temporary fixtures được cấu hình trong ignored `.local/pytest`.

Final Git candidate scan: 31 files, 327,537 bytes tại thời điểm scan; zero personal-path/credential/binary/large-file findings. Cached diff empty. Giữ rõ giới hạn: pattern scan không phải chứng minh tuyệt đối không secrets.
