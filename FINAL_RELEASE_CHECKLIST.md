# FINAL RELEASE CHECKLIST — TEXTSENSE

**Đề tài:** Gắn nhãn các đoạn tweet có nội dung tiêu cực (`1` = Tiêu cực, `0` = Không tiêu cực)

## 1. Kiểm tra phương pháp & thực nghiệm
- [x] `01_TRAIN_MODEL/TextSense_Notebook_REVISED.ipynb` giữ nguyên cấu trúc 4 câu, bảng tiêu đề gắn liền nội dung, không ghi đè `TextSense_Notebook.ipynb`.
- [x] Cross Validation sửa sang `StratifiedGroupKFold(n_splits=5)` theo nhóm `near_sig`, fit `TF-IDF` riêng trong từng fold (`CV_FOLD_MATS`), `0` trùng nhóm giữa train và val trong mọi fold.
- [x] Đã chạy thử nghiệm 5 phương án cân bằng dữ liệu (`binary_balancing_comparison.csv`): Không cân bằng + tối ưu ngưỡng Validation (`F1 = 0,9126`, `PR-AUC = 0,9498`) tốt nhất.
- [x] Đã chạy công bằng 5 mô hình đã học + 2 mốc tham chiếu (`binary_model_comparison.csv`), lưu 5 mô hình ứng viên vào `01_TRAIN_MODEL/experiments/candidates/`.
- [x] Đã chọn mô hình theo Validation (`Logistic Regression L1, C=2.0`, `Val F1 = 0,9185` vs `LinearSVC L1, C=1.0`, `Val F1 = 0,9176`), đối chiếu Baseline và chốt giữ `binary_logistic_regression.joblib`.
- [x] Đã chạy đánh giá Test 1 lần (`F1 = 0,9164`, `Precision = 0,9086`, `Recall = 0,9242`, `PR-AUC = 0,9554`, `CM = [[22302, 601], [490, 5977]]`).
- [x] Đã chạy phân tích Domain Shift & thí nghiệm đa miền (`binary_old_vs_multidomain.csv`), áp dụng Quy tắc 6.4 (`adopted_for_deployment = false`).
- [x] Đã loại bỏ các ô mô hình không đủ môi trường chạy (`BiLSTM`, `Transformer`) khỏi `TextSense_Notebook_REVISED.ipynb` để toàn bộ notebook sạch, không còn ô `"Bỏ qua..."`.

## 2. Bảo toàn mô hình & đồng bộ ứng dụng
- [x] Baseline `01_TRAIN_MODEL/outputs/binary_logistic_regression.joblib` giữ nguyên SHA-256 `0b0b70c543b19e5fb560e24cac4267321992c042fc9d2aa3864f9cfcbb325b8a` và threshold `0.3631495085851217`.
- [x] `03_GIAO_DIEN/serve_textsense.py` bỏ fallback ngầm sang `E3`, bỏ ghi đè dự đoán toàn văn bản theo từng vế, sửa tính `confidence` cho `predict_proba`.
- [x] `03_GIAO_DIEN/predict.py` đồng bộ `20/20` mẫu Test và `6/6` câu thô (`v3` & `v4`) với notebook.
- [x] `03_GIAO_DIEN/tests/test_web_sentiment.py` chạy qua toàn bộ (`ALL TESTS PASSED!`).
- [x] `requirements.txt` khớp phiên bản thực tế của `.venv-1` (`Python 3.14.8`, `scikit-learn 1.9.1`).

## 3. Việc người dùng còn phải thực hiện
- [ ] Điền 3 vị trí `[CẦN NGƯỜI DÙNG ĐIỀN: ...]` (nguồn 130 câu `real_world_eval`, công cụ Kaggle, giấy phép 4 bộ dữ liệu).
- [ ] Cập nhật lại `04_BAO_CAO/bao_cao_do_an_TextSense.docx` từ `04_BAO_CAO/bao_cao_do_an_TextSense.md` (khi có `python-docx` / Word).
- [ ] Chạy `git add`, `git commit`, `git push` lên GitHub và kiểm tra deploy Railway.
