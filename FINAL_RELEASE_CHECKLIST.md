# FINAL RELEASE CHECKLIST — TEXTSENSE SUBMISSION

**Đề tài:** Gắn nhãn các đoạn tweet có nội dung tiêu cực (`1` = Tiêu cực, `0` = Không tiêu cực)

- [x] `01_TRAIN_MODEL/TextSense_Notebook_SUBMISSION_FINAL.ipynb` (`55` ô, `AST: OK`) gọn sạch theo 4 câu, đã nạp đầy đủ output bảng/biểu đồ từ kết quả thực tế (Cells 36, 42, 47, 49), sửa `MacroF1` SQL (Cell 52), chuẩn hóa `Average Precision (AP)`, làm rõ `Q1–Q5` bằng `pandas` (SQL `Q1` tùy chọn), chuyển `Q4` sang Phụ lục.
- [x] `01_TRAIN_MODEL/TextSense_Appendix_Exploratory_Experiments.ipynb` (`16` ô, `AST: OK`) lưu riêng thí nghiệm thăm dò đa miền (`Rule 6.4` dùng Validation, `DEPLOY_MULTIDOMAIN = False`, đã nạp output Cell 6), `SUSPECT_TERMS_EN`, phân nhóm lỗi mô tả tự động (đổi tên trung tính), bảng `Q4`, bảng 3 lớp và Tập C lịch sử.
- [x] Không còn dữ liệu AI tạo (`real_world_eval`) trong toàn bộ kết quả nghiên cứu chính thức; bản sao lưu kiểm toán lưu tại `archive/synthetic_ai_generated/`.
- [x] Cross Validation dùng `5-fold StratifiedGroupKFold` (`near_sig`, fit `TF-IDF` trong fold) cho LR/LinearSVC/NB; RF & MLP ghi rõ `Validation grid search` theo ngân sách CPU.
- [x] Đã tích hợp đầy đủ `Pre-trained Twitter-RoBERTa (without project-specific fine-tuning)` (`Validation 29.356`, `Sentiment140 498/359` với ngưỡng Validation `0,4790`, `Test 29.370`).
- [x] Baseline `01_TRAIN_MODEL/outputs/binary_logistic_regression.joblib` giữ nguyên SHA-256 `0b0b70c543b19e5fb560e24cac4267321992c042fc9d2aa3864f9cfcbb325b8a` và threshold `0.3631495085851217`.
- [x] `01_TRAIN_MODEL/model_card.json` đầy đủ thông tin Baseline, RoBERTa và thí nghiệm đa miền.
- [x] `03_GIAO_DIEN/tests/test_web_sentiment.py` chạy đạt `ALL TESTS PASSED!`.
- [x] `04_BAO_CAO/bao_cao_do_an_TextSense_FINAL.md` & `.docx` (khổ A4, không ký hiệu Markdown thô, đánh số tuần tự `Hình 1–9` kèm 2 ảnh giao diện web thực tế) đồng bộ hoàn toàn, không placeholder.
- [x] Bộ tài liệu `README.md`, `02_DATA/README_DATA.md`, `docs/{DATA_DICTIONARY,MODEL_CARD,LIMITATIONS,DEFENSE_QA}.md`, `CHANGELOG_FINAL.md` hoàn chỉnh.
