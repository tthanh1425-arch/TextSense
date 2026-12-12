# NHẬT KÝ THAY ĐỔI (CHANGELOG)

## Các tệp đã sửa hoặc tạo mới

### 1. `01_TRAIN_MODEL/TextSense_Notebook_REVISED.ipynb` (tạo bản chỉnh sửa mới; giữ nguyên `TextSense_Notebook.ipynb`)
- **Cell 3:** Thêm import `StratifiedGroupKFold` và `IPython.display.Markdown`.
- **Cell 6:** Nhập `normalize_text as normalize_text_v4`, `PREPROCESSING_VERSION as PREPROCESSING_VERSION_V4` từ `01_TRAIN_MODEL/preprocessing.py` cho nhánh đa miền; giữ nguyên `normalize_text` (`textsense_clean_v3_context`) cho mô hình khóa.
- **Cell 7:** Mở rộng `token_key` và `near_duplicate_signature` nhận tham số `norm_fn` để nhánh đa miền dùng thống nhất `v4`.
- **Cell 17 & 19 (Câu 1 — Phân tích từ ngữ):**
  - Ghi chú rõ `compute_smoothed_log_odds` dùng biến thể tự thiết kế (`alpha_w = 0.01*(c1+c0) + 1.0`).
  - Bổ sung bảng `Q2b` (top 15 bigram lớp Tiêu cực) và xuất `q2_top15_bigrams_tieu_cuc.csv`.
  - Dùng `display(Markdown(...))` để tiêu đề luôn gắn liền với bảng.
  - Tính động số từ đạt `>= 80%` và trung vị ở `suspect_df` thay cho chuỗi hard-code `(>80%)`.
- **Cell 29 (Chọn TF-IDF):** Chuyển từ `StratifiedKFold` fit ngoài fold sang `StratifiedGroupKFold(n_splits=5)` theo `groups = train_df['near_sig']`, fit `TfidfVectorizer` riêng bên trong từng fold.
- **Cell 30 (Quy tắc chọn & Cân bằng lớp):** Bổ sung giải thích 3 phương án cân bằng (`None`, `class_weight='balanced'`, tối ưu ngưỡng Validation) và lý do không dùng SMOTE trên TF-IDF thưa 40.000 chiều.
- **Cell 31–33 (5-fold CV & Huấn luyện mô hình):**
  - `eval_cv_and_val` dùng `StratifiedGroupKFold` trên `groups_tr` và `Pipeline([('tfidf', build_vectorizer(BEST_TFIDF_CFG)), ('clf', ...)])` để fit TF-IDF riêng trong từng fold.
  - Bổ sung `penalty in ('l1', 'l2')` cho `LinearSVC` trên cùng 5 giá trị `C` `(0.1, 0.5, 1.0, 2.0, 5.0)`.
  - Ghi nhận `n_iter_` và `loss_curve_` cho `MLPClassifier`, ghi rõ ngân sách thử nghiệm của RF và MLP.
- **Cell 37 (Xếp hạng & Chọn mô hình chính):** Xóa chuỗi hard-code `"Dẫn đầu tuyệt đối"`, sinh kết luận từ biến và Paired Bootstrap 95% CI; ưu tiên `Logistic Regression` khi hòa thống kê với `LinearSVC` vì có `predict_proba`.
- **Cell 40 (Bảo vệ mô hình khóa):** Đổi `RuntimeError` lệch phiên bản `scikit-learn` thành cảnh báo tiếng Việt kèm lệnh cài `requirements.txt`; nhánh `else` ghi ra `binary_logistic_regression_retrained.joblib` thay vì ghi đè `binary_logistic_regression.joblib`.
- **Cell 41–43 (Ngoài miền, L1 vs L2, Trình bày):** Dùng `display(Markdown(...))` liền trên từng bảng; đồng bộ kiểm chứng L1/L2 từ bản ghi 5-fold CV trên cùng 5 giá trị `C`; thêm ghi chú chênh lệch tỷ lệ lớp (`22%` vs `49%`) và ngân sách RF/MLP.
- **Cell 49–52 (Nhánh đa miền):** Dùng thống nhất `normalize_text_v4` (`preprocessing.py`); thêm quy tắc xử lý hòa `r` (`<0,002` ưu tiên `r` nhỏ hơn); tách bước kiểm định Quy tắc 6.4 + lưu mô hình (`PREPROCESSING_VERSION_V4`) khỏi bước đánh giá cuối; đánh giá thêm ngưỡng riêng từng miền và cả 3 mức `r` trên Test (sau khi khóa).
- **Cell 55–56 (Kiểm tra web & Kiểm toán):** Bổ sung 6 câu thô có dấu nháy cong/viết tắt để kiểm tra đồng bộ `v3` và `v4` với `predict.py`; đổi `"Tổng số cảnh báo tái lập"` thành `"Số lỗi kiểm toán"`.
- **Ảnh hưởng đến mô hình khóa:** **Không** (không huấn luyện lại, không ghi đè, SHA-256 và ngưỡng giữ nguyên).

### 2. `03_GIAO_DIEN/serve_textsense.py`
- Xóa fallback ngầm sang `01_TRAIN_MODEL/experiments/E3/model.joblib`; chỉ dùng `OUTPUT / 'binary_logistic_regression.joblib'` và báo lỗi `503` rõ ràng nếu thiếu tệp.
- Bỏ quy tắc `if code == 1 or has_negative_part:` để phân tích từng vế không tự ý ghi đè dự đoán toàn văn bản.
- Sửa tính `confidence` để dùng trực tiếp xác suất lớp dự đoán khi `score_type == 'predict_proba'`.
- **Ảnh hưởng đến mô hình khóa:** **Không**.

### 3. `03_GIAO_DIEN/predict.py`
- Bổ sung `'score_type': score_type` vào từng phần tử kết quả trả về cho `serve_textsense.py`.
- **Ảnh hưởng đến mô hình khóa:** **Không**.

### 4. `03_GIAO_DIEN/tests/test_web_sentiment.py`
- Cập nhật `test_notebook_and_app_normalize_and_threshold_parity` để hỗ trợ cả `predict_proba` (khớp với `binary_logistic_regression.joblib`) và `decision_function`.
- Cập nhật `test_classification_rule_clause_breakdown_does_not_override_whole_text` cho đúng quy tắc không ghi đè dự đoán toàn văn bản.
- **Ảnh hưởng đến mô hình khóa:** **Không**.

### 5. `requirements.txt`
- Bổ sung `matplotlib==3.11.2` và ghi chú `pyodbc==5.5.0` tùy chọn theo đúng môi trường `.venv-1` (Python `3.14.8`).
- **Ảnh hưởng đến mô hình khóa:** **Không**.

---

### 6. `01_TRAIN_MODEL/TextSense_Notebook_FINAL_v2.ipynb` (tạo từ `TextSense_Notebook_FINAL.ipynb`, giữ nguyên bản cũ)
- **Cell 0 & 39:** Thay tuyên bố `"Mở Test duy nhất 1 lần"` bằng mô tả đúng rằng Test dùng để đánh giá/phân tích hậu nghiệm và không phải holdout hoàn toàn độc lập.
- **Cell 4 & 22:** Xóa lặp tên `sentiment140_test.csv`.
- **Cell 23:** Xóa 2 dòng `_r` thừa chưa định nghĩa; bổ sung `near_sig_overlap_with_s140_test` và đặt `assert` sau toàn bộ phép kiểm tra.
- **Cell 30 & 42:** Tách bạch rõ nhóm 5-fold `StratifiedGroupKFold` CV (`LR, LinearSVC, NB`) vs nhóm `Validation grid` (`RF 3 cấu hình`, `MLP 3 cấu hình, max_iter=25`); sửa ghi chú phần cứng (RoBERTa đã chạy trên PyTorch CPU 16 luồng, GPU chỉ tăng tốc); cập nhật mục `Hướng phát triển`.
- **Cell 46 (RoBERTa):** Đổi khóa đọc từ `sentiment140_test_opt_thr` sang `sentiment140_test_locked_val_thr` (ngưỡng Validation `0,4790`).
- **Cell 49, 53, 54 (Đa miền):** Sửa Quy tắc 6.4 dùng 100% Validation (`old_va_pol_f1 = 0,9185` vs `new_va_pol_f1 = 0,8659`, `rule_64_b = False`), chuyển Cell 6.5 sang đánh giá hậu nghiệm (post-hoc).
- **Ảnh hưởng đến mô hình khóa:** **Không** (`0b0b70c543b19e5fb560e24cac4267321992c042fc9d2aa3864f9cfcbb325b8a`, `threshold = 0.3631495085851217`).
