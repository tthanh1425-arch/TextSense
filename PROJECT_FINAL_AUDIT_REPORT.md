# PROJECT FINAL AUDIT REPORT — TEXTSENSE

**Đề tài:** *Gắn nhãn các đoạn tweet có nội dung tiêu cực* (`1` = Tiêu cực, `0` = Không tiêu cực).  
**Mô hình triển khai khóa:** `01_TRAIN_MODEL/outputs/binary_logistic_regression.joblib` (`SHA-256: 0b0b70c543b19e5fb560e24cac4267321992c042fc9d2aa3864f9cfcbb325b8a`, `threshold = 0.3631495085851217`).

---

## 1. Tổng quan kiểm toán
- **Phạm vi quét:** Toàn bộ `222` tệp trong repository (không tính `.git`, `.venv-1`, `.venv_dl`, `__pycache__`), được lập danh mục tại `PROJECT_INVENTORY.md`.
- **Nguyên tắc bảo toàn:** Không huấn luyện lại mô hình khóa, không chạy lại CV/Grid Search/RF/MLP/RoBERTa, không xóa dữ liệu gốc hay bản lưu trữ lịch sử, không `git commit`/`git push`/triển khai Railway.

## 2. Các lỗi đã phát hiện và xử lý

| Mức độ | Vị trí | Nguyên nhân / Vấn đề | Cách sửa | Kiểm tra sau sửa |
|---|---|---|---|---|
| **High** | `SUBMISSION_FINAL` Cell 52 (`dbo.TrainingRuns`) | Truyền `test_metrics['balanced_accuracy']` vào cột `MacroF1` | Đổi sang `float(f1_score(y_te, test_preds, average='macro', zero_division=0))` | AST: OK; đối chiếu mã nguồn xác nhận đúng |
| **High** | `SUBMISSION_FINAL` Cells 0, 12, 16, 17 & `bao_cao_do_an_TextSense_FINAL.{md,docx}` | Mô tả SQL `Q1–Q5` chưa khớp mã nguồn thực tế (`Q1` SQL kiểm tra `dbo.Tweets`, `Q1–Q5` tính bằng `pandas`) | Ghi rõ `Q1–Q5` thực hiện bằng `pandas`, SQL Server là lưu trữ tùy chọn và kiểm tra bổ sung `Q1` theo từng `Source` (`tong_so_mau`, `so_tieu_cuc`) | Đồng bộ giữa Notebook, Báo cáo và Changelog |
| **High** | `02_DATA/README_DATA.md` | Ghi sai `sentiment140_test.csv` (`359` mẫu) dùng nhãn emoticon và thiếu `sentiment140_test_full.csv` (`498`) | Sửa đúng nguồn gốc: `359` là tập con không Neutral của bộ `498` mẫu thủ công (`testdata.manual.2009.06.14.csv`) | Đọc kiểm tra xác nhận khớp `SENTIMENT140_SOURCE_AUDIT_FINAL.md` |
| **High** | `MANUAL_RUN_GUIDE.md` | Trỏ sai notebook (`_REVISED` / `_FINAL`), còn nhắc `real_world_eval` và lệnh test cũ | Cập nhật trỏ đúng `TextSense_Notebook_SUBMISSION_FINAL.ipynb`, `Appendix`, bỏ `real_world_eval`, sửa lệnh chạy `test_web_sentiment.py` | Kiểm tra chéo đường dẫn và tên tệp |
| **High** | Toàn dự án (`SUBMISSION_FINAL`, `Appendix`, báo cáo, `docs/`, biểu đồ) | Dùng `PR-AUC` cho `average_precision_score`; chú thích PR Cell 45 ghi đạt AP tại ngưỡng; `Q4` trùng `Q2a`; bảng RoBERTa/S140 dư cột | Chuẩn hóa `Average Precision (AP)` / `AP (PR-AUC)`, sửa chú thích PR Cell 45, chuyển `Q4` & `Tập C` sang Phụ lục, rút gọn bảng RoBERTa/S140 và ghi rõ `Tập B` là tập con của `Tập A` | Tái tạo 4 PNG (`fig_3_1`, `fig_3_3`, `fig_s140_comparison`, `fig_s140_pr_roc`), kiểm tra `bare_PR_AUC` = `0` |
| **Medium** | `Appendix` Cell 9–15 | Nhóm lỗi heuristic đặt tên mang tính khẳng định nguyên nhân (`Phủ định / Đảo nghĩa`, ...); các cell `A.1–A.4` thiếu guard chạy độc lập | Đổi tên trung tính (`Có từ phủ định (heuristic)`, `Văn bản dài (từ 25 từ)`, `Điểm số gần ngưỡng`, `Nhóm khác / chưa phân loại`) và thêm guard `ROOT`/`OUTPUT` | `AST: OK`, `missing_display_outputs= []` |
| **Medium** | `bao_cao_do_an_TextSense_FINAL.docx` | Thiếu ảnh giao diện web thật, khổ Letter, còn backtick `` ` ``, đánh số hình nhảy cóc (`1.1 -> 1.3`) | Chụp 2 ảnh thật từ `http://127.0.0.1:8502` (`ui_single_analysis.png`, `ui_batch_analysis.png`), xuất khổ A4 (`210×297 mm`), bỏ toàn bộ markdown thô, đánh số `Hình 1–9` | Kiểm tra DOCX: `A4 210.0x297.0 mm`, `backticks=0`, `double_stars=0`, `inline_shapes=9`, `tables=4` |

## 3. Nội dung chuyển sang Phụ lục / Lưu trữ
- **Chuyển sang `TextSense_Appendix_Exploratory_Experiments.ipynb`:** `SUSPECT_TERMS_EN` (`A.1`), phân nhóm lỗi mô tả tự động (`A.2`), bảng `Q4` từ chung hai lớp (`A.3`), kết quả lịch sử `Sentiment140 Tập C` (`A.4`), và toàn bộ nhánh thăm dò đa miền (`Sentiment140 Train`).
- **Giữ lại trong khu vực lưu trữ lịch sử (`PROJECT_INVENTORY.md` mục 10):** Các bản notebook cũ (`TextSense_Notebook*.ipynb`), `_archive/`, `archive/synthetic_ai_generated/`, `AUDIT_REPORT.md`, `CHANGELOG.md`, `04_BAO_CAO/bao_cao_do_an_TextSense.{md,docx}`.

## 4. Kết quả kiểm tra xác minh
- **Notebook JSON/AST & Output:** `TextSense_Notebook_SUBMISSION_FINAL.ipynb` (`55` ô) và `TextSense_Appendix_Exploratory_Experiments.ipynb` (`16` ô) đều `AST: OK`, không có cell `display()`/`luu_hinh_bao_cao()` bị thiếu output (`missing_display_outputs= []`), không còn biến chưa định nghĩa trong notebook chính.
- **Mô hình khóa:** `01_TRAIN_MODEL/outputs/binary_logistic_regression.joblib` giữ nguyên `SHA-256 = 0b0b70c543b19e5fb560e24cac4267321992c042fc9d2aa3864f9cfcbb325b8a`.
- **Ứng dụng web:** `.\.venv-1\Scripts\python.exe 03_GIAO_DIEN\tests\test_web_sentiment.py` đạt `ALL TESTS PASSED!`.
- **DOCX A4:** `04_BAO_CAO/bao_cao_do_an_TextSense_FINAL.docx` (`1.360.773 bytes`), `210.0 x 297.0 mm`, `0` backtick, `0` `**`, `9` hình (`Hình 1–9`), `4` bảng.

## 5. Việc người dùng tự thực hiện (nếu cần)
1. Nếu muốn kiểm tra chạy lại toàn bộ notebook trên máy cá nhân, làm theo `MANUAL_RUN_GUIDE.md` (không bắt buộc chạy lại phần CV/RF/MLP nếu dùng kết quả đã khóa).
2. Xác nhận thông tin giấy phép nguồn Kaggle `cosmos98` / Sentiment140 nếu định công bố rộng rãi ngoài phạm vi đồ án.
3. Chủ động thực hiện `git add`, `git commit`, `git push` (và triển khai Railway nếu cần).
