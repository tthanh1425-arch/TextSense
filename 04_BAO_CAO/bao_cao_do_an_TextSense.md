# BÁO CÁO ĐỒ ÁN: GẮN NHÃN CÁC ĐOẠN TWEET CÓ NỘI DUNG TIÊU CỰC (TEXTSENSE)

**Đề tài:** *Gắn nhãn các đoạn tweet có nội dung tiêu cực*  
**Bài toán:** Binary Sentiment Classification (`1` = **Tiêu cực**, `0` = **Không tiêu cực**).  
**Notebook chính thức:** `01_TRAIN_MODEL/TextSense_Notebook_SUBMISSION.ipynb` (Phụ lục thăm dò: `01_TRAIN_MODEL/TextSense_Appendix_Exploratory_Experiments.ipynb`)  
**Mô hình triển khai chính:** `01_TRAIN_MODEL/outputs/binary_logistic_regression.joblib` (`SHA-256: 0b0b70c543b19e5fb560e24cac4267321992c042fc9d2aa3864f9cfcbb325b8a`)

---

## 1. GIỚI THIỆU

Đề tài **TextSense — Gắn nhãn các đoạn tweet có nội dung tiêu cực** giải quyết bài toán phân loại cảm xúc nhị phân (*Binary Sentiment Classification*) trên bình luận tiếng Anh: lớp `1` đại diện cho nội dung mang sắc thái **Tiêu cực**, lớp `0` đại diện cho nội dung **Không tiêu cực** (gộp Trung tính và Tích cực). Đây không phải bài toán phát hiện ngôn từ thù ghét (*Hate Speech*), độc hại (*Toxicity*) hay xúc phạm theo nhóm; danh sách từ kiểm tra `SUSPECT_TERMS_EN` chỉ phục vụ phân tích đặc trưng văn bản, không phải định nghĩa nhãn của mô hình.

Báo cáo trình bày đầy đủ bốn phần theo yêu cầu đồ án: (1) thu thập, làm sạch và phân tích dữ liệu; (2) thiết kế mô hình, chống rò rỉ và thử nghiệm cân bằng dữ liệu; (3) so sánh các mô hình đã học và thực nghiệm mở rộng với `Pre-trained Twitter-RoBERTa (without project-specific fine-tuning)`; (4) xây dựng ứng dụng web sử dụng mô hình được chọn.

---

## 2. THU THẬP VÀ PHÂN TÍCH DỮ LIỆU (CÂU 1 – 2,0 ĐIỂM)

### 2.1. Nguồn dữ liệu và bản chất nhãn proxy
- **Dữ liệu chính:** `Twitter_Data.csv` và `Reddit_Data.csv` (bộ dữ liệu Kaggle `cosmos98`). Nhãn gốc 3 lớp `{-1, 0, +1}` được ánh xạ về nhị phân: `-1` (Tiêu cực) → `1`; `0` (Trung tính) và `+1` (Tích cực) → `0`.
- **Bản chất nhãn proxy:** Nhãn gốc được sinh tự động bằng công cụ từ điển cảm xúc, không phải nhãn do con người kiểm duyệt độc lập. Do đó, điểm số cao trên tập Validation/Test phản ánh mức độ khớp với quy ước nhãn của bộ dữ liệu, không đồng nghĩa với độ chính xác tuyệt đối đối với cảm xúc con người. Công cụ từ điển cụ thể và điều khoản tái phân phối đầy đủ của nguồn Kaggle chưa được công bố kèm tệp CSV (ghi nhận ở mục Giới hạn nghiên cứu).
- **Dữ liệu ngoài miền:** `sentiment140_test.csv` (`359` mẫu đã tiền xử lý) và bản gốc khôi phục từ Stanford `sentiment140_test_full.csv` (`498` mẫu gốc gồm `177` Negative, `139` Neutral, `182` Positive — do tác giả bộ Sentiment140 gán nhãn thủ công; không phải dữ liệu do nhóm tự thu thập). Tập `sentiment140_train.csv` (`1.523.975` dòng) có nhãn sinh tự động từ biểu tượng cảm xúc.

### 2.2. Làm sạch, chia tách chống rò rỉ và thống kê mô tả
- Sau khi loại bỏ giá trị thiếu, văn bản rỗng/quá ngắn (`< 3` ký tự), nhãn mâu thuẫn trên cùng `token_key` và bản sao trùng lặp, dữ liệu sạch còn **195.898 dòng** (`22,02%` Tiêu cực, `77,98%` Không tiêu cực).
- **Chia dữ liệu `70 / 15 / 15` theo nhóm `near_sig`:** Bảo đảm `0` trùng `token_key` và `0` trùng `near_sig` giữa `Train` (**137.172**), `Validation` (**29.356**), `Test` (**29.370**), cũng như với `sentiment140_test.csv` (`359`).
- **Phân tích đặc trưng văn bản & SQL Server tùy chọn (`Q1–Q5`):** Notebook hỗ trợ `USE_SQL_SERVER = False` (mặc định chạy bằng `pandas`, khớp tuyệt đối với SQL). Phân tích unigram (`Q2`), top 15 bigram (`Q2b`), biến thể `smoothed log-odds + z-score` (`Q3`, `alpha_w = 0,01*(c1+c0) + 1,0`) và danh sách kiểm tra `SUSPECT_TERMS_EN` giúp phân biệt từ tần suất cao chung ở cả hai lớp (như `modi`, `not`) với các từ có khả năng phân biệt lớp Tiêu cực.

---

## 3. THIẾT KẾ MÔ HÌNH VÀ CÂN BẰNG DỮ LIỆU (CÂU 2 – 3,0 ĐIỂM)

### 3.1. Chuẩn hóa văn bản và phòng tránh rò rỉ Cross Validation
- **Tiền xử lý:** Mô hình chính dùng `textsense_clean_v3_context` (NFKC, loại tiền tố `RT @user:`, loại URL, chuẩn hóa viết tắt, tách dấu câu), đồng bộ tuyệt đối giữa notebook và `03_GIAO_DIEN/predict.py`.
- **Chống rò rỉ trong Cross Validation:** Sử dụng **5-fold `StratifiedGroupKFold`** theo nhóm `near_sig` (`0` trùng nhóm giữa train/val trong từng fold) và chỉ **fit `TF-IDF` riêng bên trong từng fold** (`CV_FOLD_MATS`).
- **Biểu diễn đặc trưng được chọn qua 5-fold CV (`Average Precision`):** `word_plus_char_wb_40k` (`word (1,2)` 20.000 chiều + `char_wb (2,5)` 20.000 chiều; `CV AP = 0,9017 ± 0,0038`), vượt trội so với `word_40k_sublinear` (`0,8837`), `word_40k_rawtf` (`0,8814`) và `word_100k_sublinear` (`0,8772`).

### 3.2. Thực nghiệm 5 phương án cân bằng dữ liệu
Thử nghiệm trên cấu hình cố định **`Logistic Regression L1, C = 1.0`** (cân bằng hoàn toàn bên trong `Train`, đánh giá trên `Validation`; không dùng SMOTE vì nội suy trên ma trận TF-IDF thưa 40.000 chiều làm mất tính thưa và sai lệch ngữ nghĩa tần suất từ):

| Phương án cân bằng | Số mẫu Train | Ngưỡng Val | F1 (Val) | Precision | Recall | PR-AUC |
|---|---:|---:|---:|---:|---:|---:|
| **Không cân bằng + Tối ưu ngưỡng Val** | 137.172 | 0,3534 | **0,9126** | 0,8960 | 0,9299 | 0,9498 |
| Random Oversampling (1:1 trong Train) + Tối ưu ngưỡng Val | 213.960 | 0,5708 | 0,9116 | 0,8888 | 0,9356 | **0,9501** |
| `class_weight='balanced'` + Tối ưu ngưỡng Val | 137.172 | 0,6287 | 0,9105 | 0,8939 | 0,9277 | 0,9475 |
| Không cân bằng (ngưỡng mặc định 0,5) | 137.172 | 0,5000 | 0,8907 | **0,9266** | 0,8574 | 0,9498 |
| Random Undersampling (1:1 trong Train) + Tối ưu ngưỡng Val | 60.384 | 0,5550 | 0,8889 | 0,8496 | 0,9320 | 0,9288 |

**Kết luận:** Giữ phân bố tự nhiên (`class_weight=None`) kết hợp **tối ưu ngưỡng trên Validation** đạt `F1 = 0,9126` cao nhất và nhanh nhất (`5,65s`); Random Oversampling có `PR-AUC` nhỉnh hơn chút (`0,9501`) nhưng tốn gấp đôi thời gian và phát sinh bản sao.

---

## 4. SO SÁNH VÀ LỰA CHỌN MÔ HÌNH (CÂU 3 – 3,0 ĐIỂM)

### 4.1. Bảng so sánh 5 mô hình đã học và 2 mốc tham chiếu (29.356 mẫu Validation)
*(Lưu ý về ngân sách tinh chỉnh: `Logistic Regression`, `LinearSVC` và `Naive Bayes` tối ưu `Average Precision` bằng 5-fold `StratifiedGroupKFold` CV và báo cáo `F1 CV` tại ngưỡng mặc định; `Random Forest` [3 cấu hình] và `MLP` [3 cấu hình, `early_stopping=True`, `max_iter=25`] tinh chỉnh theo lưới `Validation` do giới hạn thời gian CPU.)*

| Mô hình | Phương pháp tối ưu | F1 CV ± SD | F1 Val | Precision | Recall | PR-AUC | Threshold |
|---|---|---|---:|---:|---:|---:|---:|
| **Logistic Regression** | 5-fold StratifiedGroupKFold CV (AP) | 0,8950 ± 0,0033 | **0,9185** | **0,9082** | **0,9291** | 0,9539 | 0,3631 |
| Linear SVM (`LinearSVC`) | 5-fold StratifiedGroupKFold CV (AP) | **0,9020 ± 0,0021** | 0,9176 | 0,9073 | 0,9282 | **0,9545** | -0,1678 |
| MLP (`ANN`) | Validation grid (3 cấu hình, max_iter=25) | — | 0,8503 | 0,8407 | 0,8601 | 0,9228 | 0,3589 |
| Random Forest | Validation grid (3 cấu hình) | — | 0,7142 | 0,6582 | 0,7807 | 0,7632 | 0,2703 |
| Naive Bayes (`MultinomialNB`) | 5-fold StratifiedGroupKFold CV (AP) | 0,6580 ± 0,0052 | 0,6741 | 0,6443 | 0,7068 | 0,7375 | 0,3858 |
| VADER (lexicon) | Từ điển cố định | — | 0,5028 | 0,4251 | 0,6154 | 0,4282 | 0,0000 |
| Majority (all 0) | Mốc lớp đa số | — | 0,0000 | 0,0000 | 0,0000 | 0,2205 | 0,0000 |

- **Lựa chọn mô hình triển khai:** `Logistic Regression` (`l1_ratio=1.0`, `C=2.0`, `class_weight=None`) dẫn đầu `F1 Validation` (`0,9185`), hòa thống kê với `LinearSVC L1` (`0,9176`, chênh `+0,0009`, Paired Bootstrap 95% CI `[-0,0020; +0,0036]`), nhưng có xác suất `predict_proba` trực tiếp và khớp tuyệt đối với Baseline `binary_logistic_regression.joblib` (`SHA-256: 0b0b70c5...`, `threshold = 0,3631495085851217`).

### 4.2. Đánh giá hậu nghiệm trên Test cùng miền (29.370 mẫu)
- **Logistic Regression (`threshold = 0,3631`):** `F1 = 0,9164`, `Precision = 0,9086`, `Recall = 0,9242`, `PR-AUC = 0,9554`, `ROC-AUC = 0,9823`, ma trận nhầm lẫn `[[22302, 601], [490, 5977]]`.
- *(Tập Test được sử dụng để đánh giá và phân tích hậu nghiệm trong quá trình nghiên cứu. Do đã từng được tiếp xúc trong các thí nghiệm trước, tập này không được xem là holdout hoàn toàn độc lập.)*

### 4.3. Thực nghiệm mở rộng: Pre-trained Twitter-RoBERTa (without project-specific fine-tuning)
- **Cấu hình:** `cardiffnlp/twitter-roberta-base-sentiment-latest` chạy trực tiếp trên môi trường riêng `.venv_dl` (`Python 3.12`, `PyTorch 2.15.0+cpu`, `transformers 5.27.1`, 16 luồng CPU, không cần GPU; RAM đỉnh ~1,1–1,3 GB). Ánh xạ từ `id2label={0: 'negative', 1: 'neutral', 2: 'positive'}`: `Negative → 1`, `Neutral/Positive → 0`.

| Giai đoạn | n | Ngưỡng | F1 | Precision | Recall | PR-AUC | ROC-AUC | Thời gian (s) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Pilot (Validation con) | 1.000 | 0,3363 | 0,5335 | 0,3964 | 0,8156 | 0,5061 | 0,7689 | 65,99 |
| **Validation đầy đủ** | 29.356 | 0,4790 | **0,4935** | 0,3844 | 0,6892 | 0,4538 | 0,7521 | 1.691,80 |
| **Sentiment140 (ngoài miền)** | 359 | 0,4790 | **0,8731** | 0,9658 | 0,7966 | 0,9591 | 0,9621 | 14,90 |
| **Test đầy đủ** | 29.370 | 0,4790 | **0,4937** | 0,3854 | 0,6867 | 0,4544 | 0,7538 | 1.470,37 |

- Ma trận nhầm lẫn của RoBERTa trên `sentiment140_test.csv` (`359` mẫu tiền xử lý sẵn, ngưỡng Validation `0,4790`): `[[177, 5], [36, 141]]` (`F1 = 0,8731`, so với Baseline LR `F1 = 0,5627`). Trên Test (`29.370` mẫu): `[[15822, 7081], [2026, 4441]]`.

### 4.4. Thực nghiệm mở rộng trên bộ Sentiment140 đầy đủ (498 vs 359 mẫu & phân tích 3 lớp)
Khôi phục `testdata.manual.2009.06.14.csv` từ Stanford (`498` mẫu gốc, `0` trùng lặp và `0` rò rỉ `token_key`/`near_sig` với bộ chính `195.898` dòng) xác nhận `sentiment140_test.csv` (`359` mẫu) là tập con sau khi loại bỏ `139` mẫu `Neutral (2)`. Đánh giá trực tiếp trên câu thô gốc (khóa ngưỡng Validation `LR = 0,3631`, `RoBERTa = 0,4790`):

| Mô hình | Tập dữ liệu | N | Accuracy | Precision | Recall | F1 | Macro F1 | PR-AUC | ROC-AUC |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Logistic Regression (Baseline) | Tập A: 498 mẫu (đầy đủ) | 498 | 0,7510 | 0,7732 | 0,4237 | 0,5474 | 0,6879 | 0,6659 | 0,7291 |
| **Pre-trained Twitter-RoBERTa** | Tập A: 498 mẫu (đầy đủ) | 498 | **0,9137** | **0,9408** | **0,8079** | **0,8693** | **0,9024** | **0,9437** | **0,9649** |
| Logistic Regression (Baseline) | Tập B: 359 mẫu (không Neutral) | 359 | 0,6797 | 0,8523 | 0,4237 | 0,5660 | 0,6561 | 0,8120 | 0,8129 |
| **Pre-trained Twitter-RoBERTa** | Tập B: 359 mẫu (không Neutral) | 359 | **0,8914** | **0,9662** | **0,8079** | **0,8800** | **0,8904** | **0,9710** | **0,9741** |

- **Paired Bootstrap 95% CI (`n = 1.000`, `seed = 42`):** Hiệu F1 (`RoBERTa − LR`) trên Tập A (498) là **`+0,3239`** (`[0,2604; 0,3889]`), trên Tập B (359) là **`+0,3151`** (`[0,2482; 0,3830]`), đều có ý nghĩa thống kê.
- **Phân tích 3 lớp của RoBERTa trên 498 mẫu:** `Negative (0)` `F1 = 0,8761`, `Neutral (2)` `F1 = 0,8403` (`Recall = 87,05%`, chỉ `4/139` nhầm sang Negative), `Positive (4)` `F1 = 0,8806` (`Macro F1 = 0,8657`, `Weighted F1 = 0,8678`, `CM = [[145, 17, 15], [4, 121, 14], [5, 11, 166]]`). Không đánh giá 3 lớp bằng Logistic Regression nhị phân vì khác cấu trúc đầu ra.
- **Diễn giải:** Không kết luận RoBERTa tốt hơn Logistic Regression. Trên bài toán chính, RoBERTa đạt thấp hơn nhiều (`0,4935` vs `0,9185`), nên giữ Logistic Regression làm mô hình triển khai. Khác biệt giữa bộ chính và Sentiment140 có thể liên quan đến cả **Domain Shift** lẫn **Label Shift / Label Semantics** (chưa tách biệt nhân quả).
- **Tóm tắt phụ lục đa miền:** Thí nghiệm trộn `sentiment140_train.csv` (`r = 0,2`) làm Validation `political` giảm từ `0,9185` xuống `0,8659` (`-0,0526`), không đạt Quy tắc 6.4 (`adopted_for_deployment = false`); chi tiết xem `TextSense_Appendix_Exploratory_Experiments.ipynb`.

---

## 5. XÂY DỰNG ỨNG DỤNG (CÂU 4 – 2,0 ĐIỂM)

- **Kiến trúc (`03_GIAO_DIEN/`):** Python HTTP server (`serve_textsense.py`), module suy luận (`predict.py`), SQL Server tùy chọn (`database.py`, không bắt buộc khi chạy ứng dụng), giao diện web (`web/`).
- **Đảm bảo tính đúng đắn triển khai:** Chỉ nạp đúng `binary_logistic_regression.joblib` (`threshold = 0,3631495085851217`), không fallback ngầm sang mô hình `E3`, không để phân tích từng vế tự ghi đè dự đoán toàn văn bản, tính `confidence` trực tiếp từ xác suất `predict_proba`, và đồng bộ chuẩn hóa `v3`/`v4` với notebook.
- **Kết quả kiểm thử:** Toàn bộ `03_GIAO_DIEN/tests/test_web_sentiment.py` (đơn vị, HTTP single/clause/CSV/XLSX/export, đồng bộ `predict.py`, mock SQL Server) đạt **`ALL TESTS PASSED!`**.

---

## 6. KẾT LUẬN VÀ GIỚI HẠN NGHIÊN CỨU

1. **Kết luận chính:** `Logistic Regression (L1, C=2.0, TF-IDF word+char 40.000 chiều)` là mô hình phù hợp nhất để triển khai cho bài toán chính (`Val F1 = 0,9185`, `Test F1 = 0,9164`, `PR-AUC = 0,9554`).
2. **Giới hạn nghiên cứu:** (a) Nhãn Twitter/Reddit là nhãn proxy từ điển; (b) `sentiment140_train.csv` dùng nhãn emoticon, còn `sentiment140_test_full.csv` (498 mẫu) do tác giả Sentiment140 gán nhãn thủ công nhưng không phải dữ liệu do nhóm tự thu thập; (c) Chưa có tập tweet thực tế do nhóm tự thu thập và con người gán nhãn độc lập (dữ liệu AI tạo trước đây đã bị loại bỏ hoàn toàn); (d) Tập `Test` không phải holdout hoàn toàn độc lập; (e) RF và MLP tinh chỉnh với ngân sách nhỏ hơn LR/SVM/NB; (f) Công cụ từ điển Kaggle và điều khoản giấy phép gốc chưa được xác minh đầy đủ.
3. **Hướng phát triển:** Fine-tune Transformer trên dữ liệu đề tài, thử nghiệm BiLSTM khi có lý do khoa học, thu thập tweet thực tế có nhãn người độc lập, tạo tập holdout mới, đánh giá domain adaptation và hiệu chỉnh xác suất.

---

## 7. TÀI LIỆU THAM KHẢO

1. Kaggle Dataset `cosmos98`: *Twitter and Reddit Sentimental Analysis Dataset* (`Twitter_Data.csv`, `Reddit_Data.csv`).
2. Go, A., Bhayani, R., & Huang, L. (2009). *Twitter Sentiment Classification using Distant Supervision* (`Sentiment140`).
3. Barbieri, F., Camacho-Collados, J., Espinosa Anke, L., & Neves, L. (2020). *TweetEval: Unified Benchmark and Comparative Evaluation for Tweet Classification* (`cardiffnlp/twitter-roberta-base-sentiment-latest`).
4. Hutto, C., & Gilbert, E. (2014). *VADER: A Parsimonious Rule-Based Model for Sentiment Analysis of Social Media Text*.
5. Pedregosa, F., et al. (2011). *Scikit-learn: Machine Learning in Python*. JMLR 12, 2825–2830.
