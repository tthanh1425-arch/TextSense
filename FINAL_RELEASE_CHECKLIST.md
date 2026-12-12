# FINAL RELEASE CHECKLIST — TEXTSENSE

**Đề tài:** Gắn nhãn các đoạn tweet có nội dung tiêu cực (`1` = Tiêu cực, `0` = Không tiêu cực)

## 1. Kiểm tra phương pháp & dữ liệu
- [x] `01_TRAIN_MODEL/TextSense_Notebook_FINAL.ipynb` giữ nguyên cấu trúc 4 câu, không ghi đè `TextSense_Notebook.ipynb` hay `TextSense_Notebook_REVISED.ipynb`.
- [x] Loại bỏ hoàn toàn tập `real_world_eval_tweets.csv` (dữ liệu tổng hợp AI tạo) khỏi mọi kết quả nghiên cứu chính thức; sao lưu tại `archive/synthetic_ai_generated/AI_GENERATED_SYNTHETIC_DATA_NOT_FOR_EVALUATION.csv`.
- [x] Đánh giá ngoài miền sử dụng `sentiment140_test.csv` (`359` mẫu, nhãn từ biểu tượng cảm xúc — ghi rõ không phải nhãn con người kiểm duyệt và không phải dữ liệu tự thu thập).
- [x] Cross Validation sử dụng `StratifiedGroupKFold(n_splits=5)` theo nhóm `near_sig`, fit `TF-IDF` riêng trong từng fold (`CV_FOLD_MATS`), `0` trùng nhóm.
- [x] Đã chạy thử nghiệm 5 phương án cân bằng dữ liệu (`binary_balancing_comparison.csv`) trên `Logistic Regression L1, C=1.0`.
- [x] Đã chạy công bằng 5 mô hình đã học + 2 mốc tham chiếu (`binary_model_comparison.csv`).
- [x] Đã tích hợp đầy đủ kết quả `Pre-trained Twitter-RoBERTa (without project-specific fine-tuning)` (`Pilot 1.000`, `Validation 29.356`, `Sentiment140 359`, `Test 29.370`) trong mục `3.5b`, `ROBERTA_REPORT.md`, và báo cáo Word.

## 2. Bảo toàn mô hình & đồng bộ ứng dụng
- [x] Baseline `01_TRAIN_MODEL/outputs/binary_logistic_regression.joblib` giữ nguyên SHA-256 `0b0b70c543b19e5fb560e24cac4267321992c042fc9d2aa3864f9cfcbb325b8a` và threshold `0.3631495085851217`.
- [x] `03_GIAO_DIEN/serve_textsense.py` bỏ fallback ngầm sang `E3`, bỏ ghi đè theo từng vế, sửa `confidence` cho `predict_proba`.
- [x] `03_GIAO_DIEN/predict.py` đồng bộ `20/20` mẫu Test và `6/6` câu thô (`v3` & `v4`) với notebook.
- [x] `03_GIAO_DIEN/tests/test_web_sentiment.py` chạy qua toàn bộ (`ALL TESTS PASSED!`).
- [x] Đã xuất báo cáo Word cuối cùng tại `04_BAO_CAO/bao_cao_do_an_TextSense.docx`.

## 3. Việc người dùng còn phải thực hiện
- [ ] Xác nhận các chỗ `[CẦN NGƯỜI DÙNG ĐIỀN]` (công cụ Kaggle, giấy phép Kaggle & Sentiment140, nguồn tweet thật nếu bổ sung sau).
- [ ] Chạy `git add`, `git commit`, `git push` lên GitHub và kiểm tra triển khai Railway.
