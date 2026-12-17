# THESIS_TASK_0B — Research scope draft

Ngày audit: 17/12/2026. Branch `develop`, base `9814bd632b2cd33e8453d990d533b76bd04bcbb5`. **Đề xuất để review, không phải frozen protocol.** Không training, search, permutations hoặc Task0C implementation.

## Working title và motivation

“Nghiên cứu khả năng tổng quát hóa và độ tin cậy của các mô hình học máy dự đoán biểu hiện gen từ hồ sơ kiểu hình tế bào”. Tên chưa đăng ký chính thức. Primary CP → GE; reverse GE → CP chỉ là optional extension có justification.

Foundation là collaborative Role B của Rosetta Cellular; 12 authorized scopes hoàn tất không phải 12 thesis experiments. Đồ án cần lượng hóa độ bền của dự đoán qua treatment, perturbation-group và dataset shifts, với regularization và numerical validation rõ ràng. Không yêu cầu một model mới thắng Lasso.

Generalization không là topic hoàn toàn mới: nghiên cứu gốc đã xem xét transfer và limitations. Đóng góp đề xuất nằm ở controlled comparisons, fair matched controls, regularized model/stability analysis và reproducible evidence. [Haghighi et al., Nature Methods 19, 1550–1557 (2022), DOI 10.1038/s41592-022-01667-0](https://pmc.ncbi.nlm.nih.gov/articles/PMC10012424/).

## Refined questions và hypotheses

| RQ | Câu hỏi khả thi | Hypothesis có thể bác bỏ | Giới hạn |
| --- | --- | --- | --- |
| RQ1 | Predictability khác nhau ra sao giữa LUAD và LINCS dưới cùng evaluation definitions? | Performance distribution khác theo cohort/representation | Genetic vs chemical, GE time 96h vs24h và assay/domain confounding; không quy nguyên nhân cho perturbation type |
| RQ2 | Treatment holdout, unseen perturbation-group và external transfer khác nhau bao nhiêu? | Grouped/external evaluation có thể khó hơn treatment CV | Không bảo đảm monotonic decline từng target; group-aware uncertainty và matched controls cần thiết |
| RQ3 | Lasso, Ridge và Elastic Net khác nhau về accuracy, failure rate và coefficient stability thế nào? | L2/mixed regularization có thể giảm variance của predictions/coefficients | Không hứa cải thiện; coefficient density và correlated features làm attribution khác nhau |
| RQ4 | Representation/missingness/extremes ảnh hưởng sensitivity của kết luận ra sao? | Những policy source-only có thể đổi numerical stability và transfer behavior | Chưa chứng minh raw MAD là nguyên nhân; không tự chọn policy dựa external outcomes |
| RQ5 | Targets và CP feature families nào có predictive association bền qua điều kiện được audit? | Một subset associations có consistent direction/rank/coverage | Chỉ descriptive robustness; không causal; comparisons cần cùng target/feature space và uncertainty |

RQ1 thu hẹp ở hai datasets core. RQ2 cần báo riêng within-source, within-destination và external; raw external R² chỉ diagnostic khi target units chưa hòa giải. RQ5 làm supporting analysis trên predeclared panel và saved states đủ coverage; không mở rộng thành pathway discovery toàn bộ.

## Minimum defensible scope

1. LUAD + LINCS, CP → GE; performance-blind selected-target panel mới (ví dụ32, sau đó89 nếu budget cho phép), không mặc định dùng success-selected historical89.
2. Lasso/Ridge/Elastic Net với comparable inputs, folds, targets, tuning objective và preprocessing policy; treatment vs perturbation-gene/compound-group evaluation.
3. Matched within-dataset controls trong chung feature space trước khi diễn giải LUAD↔LINCS transfer. Numeric external prediction diagnostic có thể giữ ngay cả khi absolute GE-scale comparability không được xác minh; kết luận deployment bị giới hạn.
4. Một bounded numerical robustness sensitivity, finite checks và explicit failure reporting. Không benchmark batch correction độc lập thuộc Role A.
5. Associations/stability từ linear states theo feature families, không bắt buộc fit cả978 targets hoặc mới MLP mọi dataset.

Nếu target scale vẫn unresolved, minimum thesis vẫn defensible với within/grouped comparison + transfer failure analysis; không tuyên bố cross-dataset GE-level accuracy đã validated. Nếu LINCS preprocessing chưa giải quyết được, cần review scope revision trước execution thay vì âm thầm loại data hoặc đổi scale.

## Priorities và expansion

| Tier | Nội dung | Điều kiện |
| --- | --- | --- |
| CORE | LUAD/LINCS CP→GE; regularized regression comparison; treatment/grouped; matched controls; bounded transfer/numerical audit; scientific validation | Target panel, fold counts, representation, estimand và budget được Task0C review |
| SUPPORTING | Stable target/family associations, repeatability/redundancy context; bounded PLS comparator | Chỉ sau core chạy ổn; không chọn target bằng test scores |
| SUPPORTING có gate | CDRPBIO-BBBC036-Bray và TA-ORF-BBBC037-Rohban | Download approval, identity/schema/QC audit; workbook-only potential matched IDs lần lượt131 và36, không là measured ready cohorts |
| OPTIONAL | Full978 targets cho linear models; representative MLP hoặc wider MLP nếu đủ budget; GE→CP | Không tự động authorize; representative MLP states hiện chỉ hai targets |
| OPTIONAL / defer | Regularized CCA, advanced domain adaptation | CCA cần formulation predictive/source-only rõ; sklearn CCA không tự là regularized CCA |
| OUT_OF_SCOPE | Role A independent batch correction; Role C MoA fusion; causal mechanisms; microscopy reprocessing; full CDRP default download | Không cần cho minimum thesis; full CDRP workbook có chỉ3 both-QC IDs |

Expanded scope: tăng target panel lên978 cho selected regularized comparisons, thêm một supporting dataset sau approval, kiểm tra state-based coefficient/family stability across folds/representations. Không đồng thời yêu cầu full MLP × mọi datasets × mọi protocols × retuned nulls.

## Success criteria và confounders

Success: traceable comparisons, group leakage audit, calibrated uncertainty đúng estimand, negative results đầy đủ, numerical failures minh bạch, persistence/reconstruction checks và tách inherited/new results. Model mới kém Lasso vẫn là valid finding.

Confounders: outcome-conditioned QC; inherited global feature selection; plate/normalization history; dose recoding; allele dependence; unequal groups; target correlation; target-unit mismatch; GE96h vs24h; unknown CP timing; historical version drift. Không claim robust methods chắc chắn tốt hơn hoặc exact paper reproduction.

Task0C cần quyết định target selection rule, primary endpoint, group-aware uncertainty, control pairing, source-only representation, scale policy, null purpose/budget và persistence coverage trước pilots. Chưa chốt các quyết định đó ở Task0B.
