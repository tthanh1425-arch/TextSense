# BÁO CÁO KIỂM TOÁN DỰ ÁN TEXTSENSE (CẬP NHẬT SAU NGHIỆM THU)

**Đề tài:** Gắn nhãn các đoạn tweet có nội dung tiêu cực (`1` = Tiêu cực, `0` = Không tiêu cực).

## 1. Tóm tắt kiểm toán & khắc phục

| STT | Vị trí | Vấn đề | Mức độ | Trạng thái sau nghiệm thu |
|---:|---|---|---|---|
| 1 | `TextSense_Notebook.ipynb` (Cell 29, 31) | Rò rỉ `TF-IDF` fit trên toàn Train trước 5-fold CV; `StratifiedKFold` không nhóm `near_sig`. | **Critical** | **Đã sửa & Đã chạy** trong `TextSense_Notebook_REVISED.ipynb` (`StratifiedGroupKFold` + `CV_FOLD_MATS`, 0 trùng nhóm). |
| 2 | `03_GIAO_DIEN/serve_textsense.py` (dòng 54–56) | Fallback ngầm sang `experiments/E3/model.joblib`. | **Critical** | **Đã sửa & Đã kiểm thử** (`ALL TESTS PASSED!`). |
| 3 | `03_GIAO_DIEN/serve_textsense.py` (dòng 838–846) | Quy tắc từng vế (`has_negative_part`) ghi đè dự đoán toàn văn bản. | **Critical** | **Đã sửa & Đã kiểm thử** (`final_code = code`). |
| 4 | `TextSense_Notebook.ipynb` (Cell 31, 37, 43) | `LinearSVC` thiếu `L1`; kết luận hard-code; L1/L2 không cùng `C`. | **High** | **Đã sửa & Đã chạy** (`LR L1 Val F1 = 0,9185` vs `LinearSVC L1 Val F1 = 0,9176`). |
| 5 | `TextSense_Notebook.ipynb` (Cell 6, 49–51) & `predict.py` | Lệch `v3` vs `v4` ở câu thô có dấu nháy cong `’`. | **High** | **Đã sửa & Đã kiểm thử** (`20/20` mẫu Test + `6/6` câu thô `v3` & `v4` khớp tuyệt đối). |
| 6 | `TextSense_Notebook.ipynb` (Cell 40) | `RuntimeError` khi lệch `sklearn` & nguy cơ ghi đè tệp khóa. | **High** | **Đã sửa & Đã chạy** (lưu ứng viên vào `experiments/candidates/`, bản cuối vào `binary_final_model.joblib`, giữ nguyên Baseline). |
| 7 | `serve_textsense.py` & `predict.py` | Tính `confidence` sai bản chất cho `predict_proba`. | **Medium** | **Đã sửa & Đã kiểm thử** (dùng xác suất trực tiếp từ `predict_proba`). |
| 8 | `TextSense_Notebook.ipynb` (Cell 30, 50–54) | Thiếu bảng thử nghiệm cân bằng; phần đa miền thiếu quy tắc hòa `r` & đánh giá ngưỡng riêng trên Test. | **Medium** | **Đã sửa & Đã chạy** (`binary_balancing_comparison.csv`, `binary_old_vs_multidomain.csv`). |
| 9 | `TextSense_Notebook.ipynb` (Cell 17, 19) | Thiếu bảng bigram (`Q2b`), chưa chú thích biến thể `smoothed log-odds`, hard-code `(>80%)`. | **Medium** | **Đã sửa & Đã chạy** (`q2_top15_bigrams_tieu_cuc.csv`). |
| 10 | `TextSense_Notebook.ipynb` (Cell 41, 59) | Tiêu đề tách bảng; tên `"Tổng số cảnh báo tái lập"`; thiếu ghi chú tỷ lệ lớp `22%` vs `49%`. | **Low** | **Đã sửa & Đã chạy** (`Số lỗi kiểm toán: 0`). |

## 2. Trạng thái bảo toàn Baseline
- **Tệp Baseline:** `01_TRAIN_MODEL/outputs/binary_logistic_regression.joblib`
- **SHA-256:** `0b0b70c543b19e5fb560e24cac4267321992c042fc9d2aa3864f9cfcbb325b8a` (không đổi).
- **Threshold:** `0.3631495085851217` (không đổi).
- **Lý do giữ Baseline làm mô hình triển khai:** Sau khi sửa rò rỉ CV (`StratifiedGroupKFold` + fit TF-IDF trong fold) và thử nghiệm cả `LinearSVC` L1/L2, `Logistic Regression (L1, C=2.0)` vẫn đạt `Val F1 = 0,9185` cao nhất bảng xếp hạng.

---

## 3. Đợt kiểm toán nội dung cuối (`TextSense_Notebook_FINAL_v2.ipynb`)
- **Critical 1 (Quy tắc 6.4 dùng Test):** Đã bỏ `new_te_pol_f1` và `test_metrics['f1_1']` khỏi Cell 6.4; tính lại hoàn toàn trên Validation (`old_va_pol_f1 = 0,9185`, `new_va_pol_f1 = 0,8659`, `diff = -0,0526`, `rule_64_b = False`, `DEPLOY_MULTIDOMAIN = False`). Chuyển đánh giá các mức `r` và biến thể ngưỡng trên Test ở Cell 6.5 thành phân tích hậu nghiệm (post-hoc).
- **Critical 2 (Ngưỡng RoBERTa trên Sentiment140):** Đã kiểm chứng lại trực tiếp từ raw scores `s140_test_scores.npy` với ngưỡng Validation `0,478956` (`0,4790`): `F1 = 0,8731`, `Precision = 0,9658`, `Recall = 0,7966`, `PR-AUC = 0,9591`, `ROC-AUC = 0,9621`, `CM = [[177, 5], [36, 141]]`; đổi tên khóa trong `full_results.json` thành `sentiment140_test_locked_val_thr`.
- **Critical 3 (Biến `_r` chưa định nghĩa ở Cell 23):** Đã xóa 2 dòng `_r['clean_text']...` sót lại; bổ sung kiểm tra `near_sig` trên `s140_test_df` và đặt `assert` sau toàn bộ phép kiểm tra.
- **Đồng bộ khác:** Sửa mô tả CV tách bạch nhóm 5-fold CV (LR, LinearSVC, NB) vs nhóm Validation grid (RF 3 cấu hình, MLP 3 cấu hình `max_iter=25`); bỏ tuyên bố `"Mở Test duy nhất 1 lần"`; sửa lặp `sentiment140_test.csv`; bỏ nhận định Transformer cần GPU; cập nhật hướng phát triển và xuất lại `bao_cao_do_an_TextSense.docx`.
