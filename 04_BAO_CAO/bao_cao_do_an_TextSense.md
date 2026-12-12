# BÁO CÁO ĐỒ ÁN: GẮN NHÃN CÁC ĐOẠN TWEET CÓ NỘI DUNG TIÊU CỰC (TEXTSENSE)

**Đề tài:** *Gắn nhãn các đoạn tweet có nội dung tiêu cực*  
**Bài toán:** Phân loại nhị phân văn bản tiếng Anh (`1` = **Tiêu cực**, `0` = **Không tiêu cực**).  
**Notebook chính thức:** `01_TRAIN_MODEL/TextSense_Notebook_FINAL.ipynb`  
**Mô hình triển khai chính:** `01_TRAIN_MODEL/outputs/binary_logistic_regression.joblib` (`SHA-256: 0b0b70c543b19e5fb560e24cac4267321992c042fc9d2aa3864f9cfcbb325b8a`)

---

## CHƯƠNG 1. THU THẬP, PHÂN TÍCH VÀ THỐNG KÊ DỮ LIỆU (CÂU 1 – 2,0 ĐIỂM)

### 1.1. Nguồn dữ liệu và bản chất nhãn proxy
- **Dữ liệu chính:** `Twitter_Data.csv` và `Reddit_Data.csv` (bộ dữ liệu Kaggle `cosmos98`; `[CẦN NGƯỜI DÙNG ĐIỀN: xác nhận công cụ từ điển cụ thể trên trang Kaggle và giấy phép tái phân phối]`).
- **Quy ước ánh xạ nhãn:** Nhãn gốc 3 lớp `{-1, 0, +1}` được ánh xạ về nhị phân: `-1` (Tiêu cực) → `1`; `0` (Trung tính) và `+1` (Tích cực) → `0`. Việc gộp lớp Trung tính và Tích cực phản ánh đúng bài toán phát hiện riêng nội dung tiêu cực.
- **Lưu ý về nhãn proxy:** Nhãn gốc của Twitter/Reddit được sinh tự động bằng công cụ từ điển cảm xúc, không phải nhãn do con người kiểm duyệt từng câu. Do đó, điểm cao trên tập Validation/Test chứng minh mô hình khớp tốt với quy ước gán nhãn của công cụ đó.

### 1.2. Làm sạch, chia tách chống rò rỉ và thống kê mô tả
- Sau khi loại bỏ giá trị thiếu, văn bản rỗng/quá ngắn (`< 3` ký tự), nhãn mâu thuẫn trên cùng `token_key` và bản sao trùng lặp, dữ liệu sạch còn **195.898 dòng** (~`22,02%` nhãn `1` Tiêu cực, ~`77,98%` nhãn `0` Không tiêu cực).
- **Chia dữ liệu `70 / 15 / 15` theo nhóm `near_sig`:** Bảo đảm không có nhóm câu gần-trùng (`near_sig`) hoặc `token_key` xuất hiện đồng thời ở hai tập:
  - `Train`: **137.172** dòng
  - `Validation`: **29.356** dòng
  - `Test`: **29.370** dòng
  - Trùng lặp giữa mọi cặp tập và với `sentiment140_test.csv`: **0**.
- **Truy vấn SQL Server tùy chọn (`Q1–Q5`):** Notebook hỗ trợ `USE_SQL_SERVER = False` (mặc định, chạy bằng `pandas` cho kết quả khớp tuyệt đối với nhánh SQL Server).
- **Phân tích từ ngữ đặc trưng:** Bổ sung thống kê unigram (`Q2`), top 15 bigram (`Q2b`), biến thể `smoothed log-odds + z-score` (`Q3`, ghi chú rõ là biến thể `alpha_w = 0,01*(c1+c0) + 1,0`) và danh sách kiểm tra `SUSPECT_TERMS_EN` (không có giá trị `NaN`, chỉ mang tính tham khảo).

---

## CHƯƠNG 2. THIẾT KẾ MÔ HÌNH VÀ THỬ NGHIỆM CÂN BẰNG DỮ LIỆU (CÂU 2 – 3,0 ĐIỂM)

### 2.1. Chuẩn hóa văn bản và phòng tránh rò rỉ Cross Validation
- **Tiền xử lý:** Mô hình chính sử dụng `textsense_clean_v3_context` (NFKC, loại tiền tố `RT @user:`, loại URL, chuẩn hóa viết tắt tiếng Anh, tách dấu câu), đồng bộ tuyệt đối giữa notebook và `03_GIAO_DIEN/predict.py`. Nhánh thử nghiệm đa miền dùng `textsense_clean_v4` từ `01_TRAIN_MODEL/preprocessing.py`.
- **Sửa rò rỉ Cross Validation:** Sử dụng **5-fold `StratifiedGroupKFold`** theo nhóm `near_sig` (`0` trùng nhóm giữa train/val trong từng fold) và chỉ **fit `TF-IDF` riêng bên trong từng fold** (`CV_FOLD_MATS`), không fit trước trên toàn bộ `Train`.
- **Biểu diễn đặc trưng được chọn qua 5-fold CV:** `word_plus_char_wb_40k` (`word (1,2)` 20.000 chiều + `char_wb (2,5)` 20.000 chiều; `CV AP = 0,9017 ± 0,0038`), vượt trội so với `word_40k_sublinear` (`0,8837`), `word_40k_rawtf` (`0,8814`) và `word_100k_sublinear` (`0,8772`).

### 2.2. Thực nghiệm 5 phương án cân bằng dữ liệu
Do mất cân bằng lớp (`~77,98%` lớp `0` / `~22,02%` lớp `1`), nhóm thực nghiệm 5 phương án trên cấu hình cố định **`Logistic Regression L1, C = 1.0`** (cân bằng hoàn toàn bên trong `Train`, đánh giá trên `Validation`; không dùng SMOTE vì nội suy trên ma trận TF-IDF thưa 40.000 chiều làm mất tính thưa và sai lệch ngữ nghĩa tần suất từ):

| Phương án cân bằng | Số mẫu Train | Ngưỡng Val | F1 (Val) | Precision | Recall | PR-AUC |
|---|---:|---:|---:|---:|---:|---:|
| **Không cân bằng + Tối ưu ngưỡng Val** | 137.172 | 0,3534 | **0,9126** | 0,8960 | 0,9299 | 0,9498 |
| Random Oversampling (1:1 trong Train) + Tối ưu ngưỡng Val | 213.960 | 0,5708 | 0,9116 | 0,8888 | 0,9356 | **0,9501** |
| `class_weight='balanced'` + Tối ưu ngưỡng Val | 137.172 | 0,6287 | 0,9105 | 0,8939 | 0,9277 | 0,9475 |
| Không cân bằng (ngưỡng mặc định 0,5) | 137.172 | 0,5000 | 0,8907 | **0,9266** | 0,8574 | 0,9498 |
| Random Undersampling (1:1 trong Train) + Tối ưu ngưỡng Val | 60.384 | 0,5550 | 0,8889 | 0,8496 | 0,9320 | 0,9288 |

**Kết luận cân bằng:** Giữ phân bố tự nhiên (`class_weight=None`) kết hợp **tối ưu ngưỡng trên Validation** đạt `F1 = 0,9126` cao nhất và nhanh nhất (`5,65s`).

---

## CHƯƠNG 3. SO SÁNH MÔ HÌNH, THỰC NGHIỆM ROBERTA VÀ LỰA CHỌN CUỐI (CÂU 3 – 3,0 ĐIỂM)

### 3.1. Bảng so sánh 5 mô hình đã học và 2 mốc tham chiếu (trên cùng 29.356 mẫu Validation)

| Mô hình | Nhóm | Train rows | F1 CV ± SD | F1 Val | Precision | Recall | PR-AUC | Ngưỡng | Train (s) | Suy luận (ms/câu) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Logistic Regression** | Đã học | 137.172 | 0,8950 ± 0,0033 | **0,9185** | **0,9082** | **0,9291** | 0,9539 | 0,3631 | 277,95 | 0,0011 |
| Linear SVM (`LinearSVC`) | Đã học | 137.172 | **0,9020 ± 0,0021** | 0,9176 | 0,9073 | 0,9282 | **0,9545** | -0,1678 | 455,75 | 0,0010 |
| MLP (`ANN`) | Đã học | 137.172 | Lưới Val | 0,8503 | 0,8407 | 0,8601 | 0,9228 | 0,3589 | 615,89 | 0,0129 |
| Random Forest | Đã học | 137.172 | Lưới Val | 0,7142 | 0,6582 | 0,7807 | 0,7632 | 0,2703 | 241,38 | 0,0236 |
| Naive Bayes (`MultinomialNB`) | Đã học | 137.172 | 0,6580 ± 0,0052 | 0,6741 | 0,6443 | 0,7068 | 0,7375 | 0,3858 | 13,93 | 0,0018 |
| VADER (lexicon) | Mốc tham chiếu | 0 | — | 0,5028 | 0,4251 | 0,6154 | 0,4282 | 0,0000 | 0,00 | 0,0865 |
| Majority (all 0) | Mốc tham chiếu | 0 | — | 0,0000 | 0,0000 | 0,0000 | 0,2205 | 0,0000 | 0,00 | 0,0000 |

- **Lựa chọn mô hình triển khai:** `Logistic Regression` (`l1_ratio=1.0, C=2.0, class_weight=None`) dẫn đầu về `F1 Validation` (`0,9185`), hòa thống kê với `LinearSVC L1` (`0,9176`, chênh `+0,0009`, Paired Bootstrap 95% CI `[-0,0020; +0,0036]`) nhưng cho xác suất trực tiếp (`predict_proba`) và khớp hoàn toàn với Baseline `01_TRAIN_MODEL/outputs/binary_logistic_regression.joblib` (`SHA-256: 0b0b70c5...`, `threshold = 0,3631495085851217`). Tệp `binary_final_model.joblib` có cùng cấu hình, ngưỡng và đầu ra dự đoán tương đương tuyệt đối (`max_diff = 0,0`).

### 3.2. Kết quả trên tập Test cùng miền (29.370 mẫu)
- **Logistic Regression (`threshold = 0,3631`):** `F1 = 0,9164`, `Precision = 0,9086`, `Recall = 0,9242`, `PR-AUC = 0,9554`, `ROC-AUC = 0,9823`, ma trận nhầm lẫn `[[22302, 601], [490, 5977]]`.
- *(Lưu ý: Tập Test đã từng được tiếp xúc trong các thí nghiệm trước đây nên không phải holdout hoàn toàn chưa từng mở; không dùng Test để chọn mô hình hay siêu tham số.)*

### 3.3. Thực nghiệm mở rộng: Pre-trained Twitter-RoBERTa (without project-specific fine-tuning)
- **Cấu hình:** `cardiffnlp/twitter-roberta-base-sentiment-latest` chạy trên môi trường riêng `.venv_dl` (`Python 3.12`, `PyTorch 2.15.0+cpu`, `transformers 5.27.1`, 16 luồng CPU, không GPU NVIDIA), không tinh chỉnh trên dữ liệu đề tài. Ánh xạ từ `id2label={0: 'negative', 1: 'neutral', 2: 'positive'}`: `Negative → 1`, `Neutral/Positive → 0`.
- **Kết quả theo từng giai đoạn (RAM đỉnh ~1,1–1,3 GB):**

| Giai đoạn | n | Ngưỡng | F1 | Precision | Recall | PR-AUC | ROC-AUC | Thời gian (s) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Pilot (Validation con) | 1.000 | 0,3363 | 0,5335 | 0,3964 | 0,8156 | 0,5061 | 0,7689 | 65,99 |
| **Validation đầy đủ** | 29.356 | 0,4790 | **0,4935** | 0,3844 | 0,6892 | 0,4538 | 0,7521 | 1.691,80 |
| **Sentiment140 (ngoài miền)** | 359 | 0,4790 | **0,8731** | 0,9658 | 0,7966 | 0,9591 | 0,9621 | 14,90 |
| **Test đầy đủ** | 29.370 | 0,4790 | **0,4937** | 0,3854 | 0,6867 | 0,4544 | 0,7538 | 1.470,37 |

- Ma trận nhầm lẫn của RoBERTa trên Test (`29.370` mẫu): `[[15822, 7081], [2026, 4441]]`.
- **So sánh với Baseline Logistic Regression trên `sentiment140_test.csv` (`359` mẫu):** RoBERTa đạt `F1 = 0,8731` trong khi Logistic Regression đạt `F1 = 0,5627` (`Recall = 0,4181`, `PR-AUC = 0,8085`). Lưu ý rằng `sentiment140_test.csv` lấy từ bộ Sentiment140 với nhãn suy ra từ biểu tượng cảm xúc, không phải nhãn do con người kiểm duyệt thủ công và không phải dữ liệu do nhóm tự thu thập (`[CẦN NGƯỜI DÙNG ĐIỀN: xác nhận nguồn gốc và giấy phép Sentiment140]`).
- **Diễn giải khoa học:** Không kết luận RoBERTa tốt hơn Logistic Regression. Trên bài toán chính, RoBERTa đạt thấp hơn nhiều (`0,4935` vs `0,9185`), nên giữ Logistic Regression làm mô hình triển khai. Sự đảo chiều giữa bộ chính và Sentiment140 phản ánh sự kết hợp của **Domain Shift** (miền chính trị Ấn Độ vs tweet tổng quát) và **Label Shift / Label Semantics** (nhãn proxy từ điển vs nhãn biểu tượng cảm xúc); chưa có thiết kế kiểm soát để tách riêng mức đóng góp của từng yếu tố.

### 3.4. Thí nghiệm đa miền bổ sung (Sentiment140 vào Train)
- Đưa một phần `sentiment140_train.csv` (`r = 0,2`) vào huấn luyện giúp `F1` trên `Test general` tăng từ `0,4336` lên `0,7469`, nhưng làm `F1` trên `Test political` giảm từ `0,9164` xuống `0,8628` (vượt mức cho phép `0,01` của Quy tắc 6.4). Do đó mô hình đa miền giữ vai trò thí nghiệm (`adopted_for_deployment = false`).

---

## CHƯƠNG 4. XÂY DỰNG ỨNG DỤNG VÀ KIỂM THỬ (CÂU 4 – 2,0 ĐIỂM)

- **Kiến trúc ứng dụng (`03_GIAO_DIEN/`):** Python HTTP server (`serve_textsense.py`), module suy luận (`predict.py`), kết nối SQL Server tùy chọn (`database.py`, không bắt buộc khi chạy ứng dụng), giao diện web (`web/`).
- **Các lỗi nghiêm trọng đã khắc phục trong ứng dụng:**
  1. Xóa cơ chế fallback ngầm sang mô hình `E3`; kiểm tra nghiêm ngặt `01_TRAIN_MODEL/outputs/binary_logistic_regression.joblib` và báo lỗi `503` tiếng Việt rõ ràng nếu thiếu tệp.
  2. Bỏ quy tắc phân tích từng vế (`has_negative_part`) tự ý ghi đè dự đoán toàn văn bản; giữ phân tích vế chỉ để giải thích bổ sung.
  3. Bổ sung `score_type` vào `predict.py` để `serve_textsense.py` tính `confidence` trực tiếp từ xác suất `predict_proba` thay vì công thức sigmoid của `decision_function`.
- **Kết quả kiểm thử:** Toàn bộ bộ kiểm thử `03_GIAO_DIEN/tests/test_web_sentiment.py` (đơn vị, HTTP single/clause/CSV/XLSX/export, đồng bộ `20/20` mẫu Test và `6/6` câu thô `v3`/`v4` với `predict.py`, mock SQL Server) đều đạt **`ALL TESTS PASSED!`**.

---

## CHƯƠNG 5. GIỚI HẠN NGHIÊN CỨU VÀ HƯỚNG PHÁT TRIỂN

1. **Nhãn proxy từ điển:** Nhãn gốc của Twitter/Reddit không phải nhãn do con người gán độc lập (`[CẦN NGƯỜI DÙNG ĐIỀN: công cụ cụ thể và giấy phép Kaggle]`).
2. **Nhãn Sentiment140:** Suy ra từ biểu tượng cảm xúc, không phải nhãn con người kiểm duyệt thủ công.
3. **Thiếu tập tweet thực tế tự thu thập:** Tập tổng hợp do AI tạo trước đây đã bị loại bỏ khỏi kết quả chính thức; hiện chưa có bộ tweet thực tế do nhóm tự thu thập và con người gán nhãn độc lập.
4. **Đánh giá độc lập tuyệt đối:** Tập `Test` (`29.370` mẫu) đã từng được tiếp xúc trong các thí nghiệm trước; cần một tập holdout mới hoàn toàn chưa từng mở để đánh giá độc lập tuyệt đối trong các bước phát triển tiếp theo.
