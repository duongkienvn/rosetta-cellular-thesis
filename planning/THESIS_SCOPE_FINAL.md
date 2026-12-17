# THESIS_TASK_0C — Final proposed technical scope

## Approval record — method contract v0.1.0

User đã xác nhận ChatGPT review và **APPROVED** scientific scope, protocol design, computational policy, roadmap16 tasks và34 scientific design decisions. **Method contract ACCEPTED tại v0.1.0; Phase0 COMPLETE, không cần Task0D.** Đây là ghi nhận approval do user cung cấp, không phải agent tự phê duyệt.

Actual thesis dataset fingerprints, selected target identities và fold assignments **chưa materialize**. Future conditional gates chưa được coi là resolved; diagnostic-pilot-driven amendments vẫn phải được review, version và lock trước locked89 evaluation. Không có authorization mặc định cho implementation, training, downloads hoặc full-scale experiments; các future tasks cần explicit authorization. Supervisor registration/title approval vẫn provisional. Historical private review bundle/evidence giữ nguyên trạng như snapshot trước approval.

**ACCEPTED_METHOD_CONTRACT v0.1.0.** Task0A/0B/0C review approved; future research execution chưa được authorize. Branch develop, base c93f17c29a108272dbd801247818f7ed8e05b737. Tên đăng ký với supervisor vẫn provisional:

“Nghiên cứu khả năng tổng quát hóa và độ tin cậy của các mô hình học máy dự đoán biểu hiện gen từ hồ sơ kiểu hình tế bào”.

## Research identity và independent contributions

Primary CP→GE, LUAD-BBBC041-Caicedo và LINCS-Pilot1; scalar Lasso/Ridge/Elastic Net. Independent contribution được đề xuất: paired treatment/grouped/transfer-control design; explicit target-scale gate; source-only numerical ablations; comparable coefficient/family stability; independent reproducible implementation và reconstructable fitted states. Đây là applied empirical/methodological contribution, không claim generalization là topic mới hoặc thuật toán mới.

Inherited collaborative NCKH:12 completed authorized scopes, full LUAD Lasso/MLP, selected grouped/external pilots, numerical audit và biological context. Các results này vẫn historical evidence, không tự trở thành individual thesis results. Exact historical reuse giữ nguyên protocols; primary thesis protocol thay đổi phải fit lại trong later authorized tasks.

## Final proposed RQs và acceptance

| RQ | Motivation / hypothesis | Primary experiment / endpoint | Supporting evidence / acceptance | Allowed / prohibited conclusions; confounders |
| --- | --- | --- | --- | --- |
| RQ1 within-dataset | Correlated high-dimensional CP có predictive information; mức độ khác theo cohort | E1, primary P0 common-space treatment CV; per-target pooled OOF R² và median across panel | GE/CP identity, finite/failure coverage, dummy-source-mean errors; report mọi core model/case, không yêu cầu R² positive | Conditional predictability trong QC-conditioned cohort; không gán genetic/drug/cell-line mechanism từ hai datasets |
| RQ2 unseen perturbation | Shared gene alleles/doses có thể làm treatment CV optimistic cho unseen groups | E2 matched E1/E2 target/model/protocol; gap R²_L1−R²_L2 | Zero inner/outer group overlap, group-weighted sensitivity, shared outcomes; decline không bắt buộc từng target | Generalization to held-out genes/compounds conditional on QC; không unconditional prospective claim |
| RQ3 regularization | L2/mixed penalties có thể đổi accuracy/failure/coefficient stability | Ridge−Lasso và EN−Lasso paired pooled R², E1/E2 | 8 prespecified dataset×level×contrast cells, coefficient cosine/sign/family summaries; negative differences vẫn valid | Không chọn winner bằng một favorable target; dense/sparse support không equivalent discovery |
| RQ4 transfer/numerics | Dataset/time/scale/extremes có thể giới hạn transfer; safeguards không bảo đảm giúp | E3 bidirectional source-only transfer vs matched destination controls; external supplied-unit R² diagnostic + prespecified correlations/failure/dispersion; E4 P1/P2−P0 | Scale gate logged trước external score inspection; same evaluation rows/targets, one-factor ablations; unresolved gate vẫn deliver documented limitation | Không calibrated GE-level/causal claim khi units chưa reconciled; no destination outcome recalibration; sample-size confounding retained |
| RQ5 stable associations | Correlated features có thể đổi coefficients nhưng family signal có thể ổn định hơn | E5 outer/source-state analysis: support coverage, sign/cosine, normalized family L2 contributions | Frozen family parser, filtered-vs-zero masks, standardized/original-unit conversion, no family chosen by test scores | Descriptive predictive associations; không causal mechanism, unique biomarker hoặc independent replication |

Expected evidence: configuration/input/fold/target digests, predictions/errors, selection diagnostics, warning/failure registry, fitted-state reconstruction receipts, paired tables với denominators/units và scientific claims matrix. Acceptance scientific quality khác positive finding.

## Execution tiers và completion

**Tier A — minimum scientific core:** smoke2, diagnostic pilot32, protocol-lock gate rồi target-disjoint core89; E1/E2 trên2datasets×3models; E3 both directions với destination controls reuse matched E1/E2 outputs; E4 hai single-factor numerical ablations trên deterministic32-core-target subset; E5 coefficient stability cho saved real outer states. Source-only transfer có thể kết thúc bằng bounded diagnostic failures/scale limitation nếu gates không pass, không buộc đạt calibrated external prediction. E4 có thể abort với valid failure evidence, nhưng không âm thầm skip.

Minimum complete khi Tasks1–10,15–16 trong master plan được review/accepted: inputs/protocol locked, matched comparisons attempted/reported với coverage gates, all negative/failure results retained, scale gate conclusion explicit, state/identity checks pass và integrated handoff. Nếu primary within/grouped validity không pass, dừng để scope revision; không tự gọi failed infrastructure là scientific completion.

**Tier B — targeted expansion:** full978-target linear **Level2 only initially**, hoặc supporting benchmarks CDRPBIO-BBBC036-Bray/TA-ORF-BBBC037-Rohban sau acquisition/readiness gate, hoặc extra family interpretation. Completion bounded bằng explicitly approved comparison subset, target-origin labels, same verification standards; không mandate mọi expansion. Supporting availability không block core.

**Tier C — optional:** representative new MLP/PLS, sample-size sensitivity, diagnostic nulls, broader state coverage. Chỉ qua individual scientific/budget approval. Regularized CCA, advanced adaptation và new GE→CP không mandatory; không có authorization mặc định.

Out of scope: full CDRP047/images, RoleA independent batch-correction benchmark, RoleC MoA fusion, causal discovery. Success không phụ thuộc model mới thắng Lasso. Đồ án vẫn có narrative đầy đủ từ within/grouped performance, uncertainty, stability và transfer limitations.

## Unresolved facts và approval boundaries

Measured Task0B: LUAD197/69groups; LINCS1140/511groups; GE96h/24h, CP timing NOT_VERIFIED; 978 common GE identities,1559 raw normalized common CP names,1347 historical transfer features. GE SD ratio median1.5525321493755126, range0.4138367263567856–6.120194288884065 là descriptive moments, không phép scale correction. QC eligibility dùng cả modalities, supplied normalization/global feature selection có transductive limits. Actual usable supporting populations chưa biết;131/36 là workbook-only potential IDs.

Task0C method contract và34 design decisions đã accepted v0.1.0; actual dataset/target/split fingerprints phải materialize later. Future amendments cần review/version; diagnostic-pilot-driven amendments cần new version + approval trước locked evaluation. Xem [protocol](THESIS_EXPERIMENT_PROTOCOL.md), [decision log](THESIS_DECISION_LOG.md), [roadmap](THESIS_MASTER_PLAN.md).
