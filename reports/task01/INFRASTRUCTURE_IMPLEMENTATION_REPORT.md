# THESIS_TASK_01 — Infrastructure implementation

Ngày 17/12/2026. **COMPLETE trong authorized infrastructure scope; chờ user/ChatGPT review.** Không tự approve Task1 hoặc mở Task2.

Review v2: bounded corrections implemented for full job identity binding (artifact schema2), canonical artifact-path uniqueness/reserved names, strict approved model IDs/mappings, clean checkout pytest scratch and optional legacy marking. Added `tests/conftest.py`, `tests/test_review_corrections.py`, updated `pyproject.toml`; original foundation test source unchanged. See REVIEW_CORRECTIONS.md and current VERIFICATION.md. Wheel build/content/import verification now PASS with setuptools82.0.1 installed only in destination .venv; original failed-build evidence remains historical in v1 ZIP.

Baseline: develop, clean working tree, HEAD `ca7da956d926b994c4f899247a515dbeb18fdabc`. Annotated tag object v0.1.0 `82de2ba0ccb4b5719318a9b563612ae523979164` dereference đúng HEAD. Không stage/commit/push/merge.

Audit đã đọc AGENTS/README, accepted scope/protocol/compute policy/master plan/decision log, machine-readable proposal/specifications, Task0A migration/verification/artifact policy và Task0B handoff/technical readiness. Existing path/provenance APIs được reuse; 9 foundation tests giữ nguyên. Không đọc/copy historical implementation để tạo mới tracked modules; attribution/collaborative foundations vẫn theo migration manifest.

| Files | Implementation / dependency |
| --- | --- |
| `src/rosetta_thesis/paths.py` (modified) | Explicit relative paths; destination roots; source/read-only overlap rejection; existing ancestor checks; reject symlink/junction/reparse writes; local config validation |
| `provenance.py` (modified) | Existing SHA/checkpoint APIs preserved; actual checkpoint writer routes qua guarded atomic publication |
| `fingerprints.py` | Independent canonical encoding/schema-separated SHA256, ordered identity hashing; stdlib |
| `contracts.py` | Independent typed dataclasses cho data/target/experiment/run/job/model-state/result/failure/provenance/scientific bindings |
| `artifacts.py` | Guarded temp writes, exclusive hard-link publication, immutable completion manifest, integrity/resume verification, publication events |
| `lifecycle.py` | Token/process-instance owner checks, exclusive gates, heartbeat, safe release và fingerprint-safe saved-output resume |
| `config.py`, `events.py` | Strict execution/local settings, accepted protocol pin; structured allowlisted private event records |
| `__main__.py` (modified) | Thêm `--validate-config`; existing help/inventory retained |
| `configs/experiments/task01.toml` | Public infrastructure-only declaration, 0 fits / 3600 seconds / 100MiB |
| `tests/test_infrastructure.py` | Synthetic deterministic non-training path/fingerprint/artifact/lock/contract/config/independence tests |
| `README.md` (modified), `reports/task01/*.md`, `planning/THESIS_TASK_01_HANDOFF.md` | Usage, threat model, evidence, handoff |

Dependency/attribution map: new runtime modules chỉ depend Python standard library và sibling independent modules. `paths→config→contracts/fingerprints`; `provenance→paths` và lazy `artifacts`; `artifacts→contracts/fingerprints/provenance`, lazy lifecycle/events; `lifecycle→artifacts/contracts/fingerprints`, lazy events; `events→artifacts/contracts/lifecycle`; CLI→paths/config. Lazy imports tránh circular initialization trong event emission. No new runtime dependency; build-only setuptools82.0.1 installed in existing destination .venv for v2 packaging verification. No global/source environment change. Existing project scientific pins unchanged. Foundation tests vẫn tham chiếu private legacy modules chỉ để verify historical foundations; independent runtime/test suite không cần chúng.

Scientific source: accepted Task0C method specification do cá nhân thesis triển khai; collaborative NCKH 12 Role B scopes chỉ inherited foundations, Role A/C ownership không thay đổi. Existing migrated materials vẫn PUBLICATION_PERMISSION_NOT_VERIFIED và ignored/excluded; không cấp license hoặc redistribution permission mới.

Threat model: cooperative processes trong destination-owned local filesystem, với authoritative caller-supplied output/read-only roots. Default checkpoint API lấy read-only roots từ env/local TOML; direct PathGuard caller phải liệt kê **tất cả** input roots. Invalid configured roots fail closed. Output roots không được contain/be contained by read-only root. Existing ancestors được resolve/check, reparse points rejected kể cả links ở trong authorized tree; absolute/traversal/ADS/device-name injection bị chặn ở relative interfaces. Absolute paths chỉ được chấp nhận trong explicit PathGuard authority API sau containment validation. Không thay permissions/attributes hoặc tạo links vào NCKH. Test junction duy nhất nối hai synthetic scratch directories, tháo junction sau test.

Limitations: application-level checks không là OS sandbox. Malicious concurrent filesystem/ACL mutation có TOCTOU window giữa check và open/link; không chứng minh source bất khả ghi từ external processes. Không support active hostile writers/network-FS/power-loss durability. Canonical artifacts immutable theo API nhưng không chmod; expected manifest digest phải được giữ trusted. Unicode không normalize. Contracts không implement scientific dataframe/array semantics, fold leakage checks, numeric state reconstruction, actual model fitting/inference hay optimizer resume. Tasks2/3/4/5 sở hữu những việc đó; không giả model implementation.

Readiness: infrastructure interfaces/test evidence sẵn cho review Task1 và future separately authorized Task2. Actual data lineage/units/control metadata, fingerprints, target universe và scale gates vẫn phải revalidate/materialize trong đúng task. Không blocker infrastructure còn biết; research readiness không được tự approved.
