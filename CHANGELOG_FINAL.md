# CHANGELOG FINAL — TEXTSENSE SUBMISSION

## Các thay đổi trong đợt chuẩn hóa cuối cùng để nộp giảng viên

1. **Tạo notebook nộp chính thức gọn sạch & phụ lục riêng:**
   - Tạo `01_TRAIN_MODEL/TextSense_Notebook_SUBMISSION.ipynb` (`54` ô, `32` ô code, `AST: OK`) theo đúng cấu trúc 4 câu của đề bài.
   - Tách thí nghiệm thăm dò đa miền dài sang `01_TRAIN_MODEL/TextSense_Appendix_Exploratory_Experiments.ipynb` (`7` ô, `5` ô code, `AST: OK`) và giữ tóm tắt ngắn gọn ở mục 3.6 của notebook chính.
   - Giữ nguyên toàn bộ các bản cũ (`TextSense_Notebook.ipynb`, `TextSense_Notebook_REVISED.ipynb`, `TextSense_Notebook_FINAL.ipynb`, `TextSense_Notebook_FINAL_v2.ipynb`).

2. **Sửa lỗi kỹ thuật & đồng bộ output:**
   - **Cell 23:** Xác thực lại `leakage_report` (`token_key` và `near_sig` trên Train/Val/Test và `sentiment140_test.csv`, tất cả đều = `0`) và cập nhật output khớp thực tế.
   - **Cell 37:** Chuẩn hóa bảng so sánh mô hình tách bạch rõ phương pháp tối ưu (`5-fold StratifiedGroupKFold CV (AP)` cho LR/LinearSVC/NB vs `Validation grid search` cho RF/MLP).
   - **Cell 40:** Xóa kết luận sai `"Mô hình khóa đạt hiệu năng ổn định trên cả hai nguồn dữ liệu độc lập"`, thay bằng nhận định đúng về đánh giá chéo nguồn bổ sung.
   - **Loại bỏ placeholder:** Xóa toàn bộ `[CẦN NGƯỜI DÙNG ĐIỀN]` khỏi notebook nộp, báo cáo Markdown và báo cáo DOCX; chuyển thành trình bày học thuật trung thực trong mục Giới hạn nghiên cứu.

3. **Hoàn thiện bộ tài liệu bàn giao & bảo vệ:**
   - Cập nhật `README.md`, `02_DATA/README_DATA.md`, `docs/DATA_DICTIONARY.md`, `docs/MODEL_CARD.md`, `docs/LIMITATIONS.md`, `docs/DEFENSE_QA.md` (18 câu hỏi bảo vệ), `FINAL_RELEASE_CHECKLIST.md`.
   - Chuẩn hóa `04_BAO_CAO/bao_cao_do_an_TextSense.md` (7 chương) và xuất lại `04_BAO_CAO/bao_cao_do_an_TextSense.docx` (`247.203` bytes).

4. **Bảo toàn mô hình khóa:**
   - `01_TRAIN_MODEL/outputs/binary_logistic_regression.joblib` giữ nguyên (`SHA-256: 0b0b70c543b19e5fb560e24cac4267321992c042fc9d2aa3864f9cfcbb325b8a`, `threshold = 0.3631495085851217`).

---

## Cập nhật chuẩn hóa cuối (`SUBMISSION_FINAL`)
- Tạo `01_TRAIN_MODEL/TextSense_Notebook_SUBMISSION_FINAL.ipynb`, `04_BAO_CAO/bao_cao_do_an_TextSense_FINAL.{md,docx}`, `SENTIMENT140_SOURCE_AUDIT_FINAL.md`, `SENTIMENT140_EXPANDED_REPORT_FINAL.md`.
- Chuẩn hóa nguồn gốc nhãn: `498` mẫu (`sentiment140_test_full.csv`) do tác giả Sentiment140 gán nhãn thủ công; `359` mẫu (`sentiment140_test.csv`) là tập con không Neutral đã tiền xử lý sẵn (khớp nhãn `100%`, khớp văn bản sau chuẩn hóa `358/359`), kế thừa nhãn thủ công; `sentiment140_train.csv` (`1.523.975` dòng) dùng nhãn emoticon và ghi rõ chưa xác minh đầy đủ nguyên nhân chênh `76.025` dòng so với `1.600.000`.
- Chuẩn hóa Bootstrap 95% CI: tách bạch `F1 quan sát` (`0,5474` vs `0,8693` trên 498; `0,5660` vs `0,8800` trên 359 thô) và `chênh lệch F1 quan sát` (`+0,3219` / `+0,3140`) khỏi `Bootstrap mean` (`0,3239` / `0,3151`) và `95% CI` (`[0,2604; 0,3889]` / `[0,2482; 0,3830]`).
- Hoàn thiện kiểm toán cuối cho `TextSense_Notebook_SUBMISSION_FINAL.ipynb` (`55` ô) và `TextSense_Appendix_Exploratory_Experiments.ipynb` (`16` ô): sửa `MacroF1` khi ghi SQL `dbo.TrainingRuns` (`Cell 52`), làm rõ `Q1–Q5` phân tích bằng `pandas` và SQL `Q1` là kiểm tra bổ sung theo từng nguồn, chuẩn hóa thuật ngữ `Average Precision (AP)` và chú thích đường cong PR (`Cell 45`), sửa mục lục `Cell 0`, chuyển `Q4` và Tập C sang Phụ lục, đổi tên trung tính cho các nhóm lỗi mô tả tự động (`Appendix Cell 11`), rút gọn bảng RoBERTa/Sentiment140 và ghi rõ Tập B là tập con của Tập A, bổ sung 2 ảnh chụp giao diện web thực tế (`ui_single_analysis.png`, `ui_batch_analysis.png`), đánh số lại tuần tự `Hình 1–9`, và xuất `bao_cao_do_an_TextSense_FINAL.docx` khổ A4 không còn ký hiệu Markdown thô.
