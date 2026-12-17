# THESIS_TASK_04 — Verification v2

> **Current status — APPROVED (2026-12-17):** User xác nhận ChatGPT independently approved Task4 và bounded corrections v2; Phase1 infrastructure APPROVED. Engineering scope COMPLETE, actual research grants0, Task5 NOT_STARTED, two-worker progress NOT_READY. Initial Task5 smoke có thể dùng one worker sau separately reviewed exact execution records. Xem APPROVAL_AND_PHASE1_MILESTONE.md; các trạng thái chờ review/CHANGES_REQUESTED trong phần lịch sử bên dưới đã được approval này thay thế. Scientific protocol v0.1.0 và producer evidence không đổi.

Bản sửa v2 ngày 2026-12-17: COMPLETE về triển khai bounded corrections, **chờ ChatGPT review**, không tự approve. P2-01/P2-02 và destination identity đã sửa; actual research fits/preprocessing fits/predictions vẫn0. Original496 fits giữ nguyên; supplemental260/260 (252 success,8 injected failures,pending0); cumulative756 (732 success,24 injected failures). Supplemental remaining0; không fit thêm. Task5 NOT_STARTED.

Full regressions trước bước tách approval pins sang fixed JSON:293 local PASS,287 clean PASS/6 optional legacy skips. Final-source selective verification:263 local PASS;257 clean PASS/6 skips,8 deselected ở mỗi run. Có all182 old tests,59 authorization corrections, non-fitting model/contract cases và một nested Ridge-P0 case/tree. Các fitting cases khác không rerun sau thay đổi anchor storage vì budget; producer history và full-run evidence được giữ riêng. Không mô tả selective runs là full final suite.

## Executed regression sequence và scope

| Run | Results | New estimator.fit calls |
|---|---|---:|
| Initial new boundary tests | 56 passed,7.17s | 0 |
| Full local, before final pin storage separation | 293 passed,85.72s | 124 |
| Full independent clean tree, same producer | 287 passed,6 optional legacy skips,101.63s | 124 |
| Final source selective local | 263 passed,8 deselected,45.20s | 6 |
| Final source selective clean | 257 passed,6 optional legacy skips,8 deselected,47.99s | 6 |

Final source có295 collected cases nếu collect toàn suite; full295 fitting run NOT_RUN. Final selected runs giữ toàn182 approved old tests,59 zero-fitting corrections cases,18 non-fitting model cases,3 non-fitting contract cases và one nested Ridge-P0 case. Other state/comparison fits không được chạy lại sau fixed JSON anchor separation. Full previous regressions có complete model/arm/state/source-only coverage và được lưu cùng đúng producer source snapshot. Không làm yếu assertions: toàn Assert AST trong54 Task4 tests cũ giữ nguyên; fixture/API adaptations chỉ bỏ caller-issued partition hashes và thêm explicit transfer contracts. Original182 tests/dependencies giữ byte hashes.

Clean trees initial không .local/_inherited; complete source/test/config/protocol/public migration dependencies được copy, final clean bytes khớp working tree. Sáu skips là optional private legacy reference cases; không corrections case nào skip. Dùng cùng supplemental ledger xuyên mọi phase; không có budget reset trong clean copy.

## Direct boundary evidence

Cả P2-01/P2-02 được tái hiện trước fix với0 estimator.fit calls. P2-01 signed mock research grant từ self digest; P2-02 complete outer-test40 rows mislabeled outer_train đi tới construction sentinel. Sau sửa, direct evidence chấp nhận exact outer/inner fitting contexts; từ chối outer-test, inner validation, reordered rows, wrong fold trước cả fit_transform/construct/fit. Regression tests còn kiểm tra injected outer row, wrong count-matched IDs, level/stage/role, partial source, destination-as-source, content tampering, missing/wrong budget và synthetic-reference scope.

Default approval registry rỗng. Task5–9 self-digest, accepted protocol, missing pin, altered record/schema và mismatched task/data/target/grid/arm/split/execution/budget bị chặn. Positive fixed-file loader/mock pin tests0 fits, không tạo actual research approval. Destination label/order/data/rows/target/source-state/unit/contract/sealed-state mismatches bị từ chối trước reconstruction; positive synthetic transfer/source-only regression giữ S2 NOT_VERIFIED.

## Saved outputs và final state evidence

Original9 states/153 predictions được independently reconstruct sau corrections, exact0 discrepancy, coefficient conversion max error3.55e-15; original code hashes giữ nguyên. Nine full-regression v2 model×arm states giữ pre-anchor-storage producer; final-code nested Ridge states được numeric validate/reconstruct80 heldout rows. Không refit để verify saved outputs.

Existing nested resume test cố ý thay predictions.npz bằng literal tamper sau successful publication/resume. Collector xác nhận completion verification FAIL đúng lý do, mọi artifact khác và hai final model states giữ expected hashes; không restore/rewrite test artifacts. Bundle đánh dấu rõ evidence âm tính này, không trình bày như một currently intact complete result.

## Preservation và hygiene

2,074 immutable file hashes before/after khớp, gồm original496 ledger records/events, original Task4 ZIP/integrity và80 protocol/Task2/Task3 artifacts/ZIPs. Protocol logical hash4d4b921d8275fb2f61d8909e7e83559eff8c98708ff452c14325e75aee34bd36 không đổi; Task2 sciencef28649a63bdf12343c98f667c6851ed8d58e61be5877ffd5bb40b85076cce084; authoritative Task3 sciencedba4912c74731f550c2476c55854a6d8080c8e930321969b869b115e3b5701e7. Không regenerate folds/rebind producer hoặc ghi NCKH.

NCKH67,437 file size/mtime-ns và Git HEAD/status snapshots khớp, exclusions.git/.venv/__pycache__/.idea; không full source content rehash. Branch develop, HEADfcf85b500ea3e391723491324f2372aac301e763; no staged files/commit/push/merge/tag. git diff --check PASS; code/config/test bytes trong final clean manifest khớp current files. Cumulative fit/research counts được kiểm tra trực tiếp từ receipts.

Review ZIPv2 có fixed trust config, corrected source, all public test dependencies, complete test files, phase-specific producer snapshots, old/new fit catalogs, saved-state/partition/approval/negative tamper evidence, preservation, inventory, SHA256 manifest. CRC/all member hashes/Git-ignore và measured storage cap được kiểm tra trong external integrity receipt. Không raw/full research matrices, real research weights, private inherited code, environments hoặc secrets. Actual scientific calibration/parity/full-scale experiments NOT_VERIFIED/NOT_RUN. Task5 two-worker contention còn prerequisite; không phải authorization để triển khai tiếp.
