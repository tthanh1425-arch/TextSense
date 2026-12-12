# BÁO CÁO ĐỒ ÁN: GẮN NHÃN CÁC ĐOẠN TWEET CÓ NỘI DUNG TIÊU CỰC (TEXTSENSE)

**Đề tài:** *Gắn nhãn các đoạn tweet có nội dung tiêu cực*  
**Bài toán:** Binary Sentiment Classification (`1` = **Tiêu cực**, `0` = **Không tiêu cực**).  
**Notebook chính thức:** `01_TRAIN_MODEL/TextSense_Notebook.ipynb`  
**Mô hình triển khai chính:** `01_TRAIN_MODEL/outputs/binary_logistic_regression.joblib` (`SHA-256: 0b0b70c543b19e5fb560e24cac4267321992c042fc9d2aa3864f9cfcbb325b8a`)

---

## 1. GIỚI THIỆU

Đề tài **TextSense — Gắn nhãn các đoạn tweet có nội dung tiêu cực** giải quyết bài toán phân loại cảm xúc nhị phân (*Binary Sentiment Classification*) trên bình luận mạng xã hội tiếng Anh (Twitter và Reddit): lớp `1` đại diện cho nội dung mang sắc thái **Tiêu cực**, lớp `0` đại diện cho nội dung **Không tiêu cực** (gộp Trung tính và Tích cực). Đây không phải bài toán phát hiện ngôn từ thù ghét (*Hate Speech*), độc hại (*Toxicity*) hay xúc phạm theo nhóm.

Báo cáo trình bày đầy đủ bốn phần theo yêu cầu đồ án: (1) thu thập, làm sạch và phân tích dữ liệu; (2) thiết kế mô hình, chống rò rỉ và thử nghiệm cân bằng dữ liệu; (3) so sánh các mô hình đã học và thực nghiệm mở rộng với `Pre-trained Twitter-RoBERTa (without project-specific fine-tuning)`; (4) xây dựng ứng dụng web sử dụng mô hình được chọn.

---

## 2. THU THẬP VÀ PHÂN TÍCH DỮ LIỆU (CÂU 1 – 2,0 ĐIỂM)

### 2.1. Nguồn dữ liệu và bản chất nhãn proxy
- **Dữ liệu chính:** `Twitter_Data.csv` (cột `clean_text`) và `Reddit_Data.csv` (cột `clean_comment`) từ bộ Kaggle `cosmos98` — dữ liệu nguồn đã được làm sạch sẵn cột văn bản, không phải dữ liệu tweet thô do nhóm trực tiếp thu thập. Nhãn gốc 3 lớp `{-1, 0, +1}` được ánh xạ về nhị phân: `-1` (Tiêu cực) → `1`; `0` (Trung tính) và `+1` (Tích cực) → `0`.
- **Bản chất nhãn proxy:** Nhãn gốc được sinh tự động bằng công cụ từ điển cảm xúc, không phải nhãn do con người kiểm duyệt độc lập. Do đó, điểm số cao trên tập Validation/Test phản ánh mức độ khớp với quy ước nhãn của bộ dữ liệu, không đồng nghĩa với độ chính xác tuyệt đối đối với cảm xúc con người. Công cụ từ điển cụ thể và điều khoản tái phân phối đầy đủ của nguồn Kaggle chưa được công bố kèm tệp CSV (ghi nhận ở mục Giới hạn nghiên cứu).
- **Dữ liệu ngoài miền:** `sentiment140_test.csv` (`359` mẫu đã tiền xử lý) và bản gốc khôi phục từ Stanford `sentiment140_test_full.csv` (`498` mẫu gốc gồm `177` Negative, `139` Neutral, `182` Positive — do tác giả bộ Sentiment140 gán nhãn thủ công; không phải dữ liệu do nhóm tự thu thập). Tệp `sentiment140_train.csv` hiện có trong dự án gồm `1.523.975` dòng sau quá trình chuẩn bị dữ liệu (nhãn tự động từ biểu tượng cảm xúc; chưa xác minh được đầy đủ nguyên nhân chênh lệch `76.025` dòng so với `1.600.000` mẫu của bộ dữ liệu gốc).

### 2.2. Làm sạch, chia tách chống rò rỉ và thống kê mô tả
- Sau khi loại bỏ giá trị thiếu, văn bản rỗng/quá ngắn (`< 3` ký tự), nhãn mâu thuẫn trên cùng `token_key` và bản sao trùng lặp, dữ liệu sạch còn **195.898 dòng** (`22,02%` Tiêu cực, `77,98%` Không tiêu cực).
- **Chia dữ liệu `70 / 15 / 15` theo nhóm `near_sig`:** Bảo đảm `0` trùng `token_key` và `0` trùng `near_sig` giữa `Train` (**137.172**), `Validation` (**29.356**), `Test` (**29.370**), cũng như với `sentiment140_test.csv` (`359`) và `sentiment140_test_full.csv` (`498`).
- **Phân tích đặc trưng văn bản & SQL Server tùy chọn (`Q1–Q5`):** Toàn bộ phân tích `Q1–Q5` được thực hiện bằng `pandas`. Khi bật `USE_SQL_SERVER = True`, SQL Server đóng vai trò lưu trữ tùy chọn và chạy truy vấn `Q1` theo từng nguồn (`tong_so_mau`, `so_tieu_cuc`) để kiểm tra bổ sung (không tuyên bố đối chiếu tương đương toàn bộ `Q1–Q5` qua SQL).
- **Đặc điểm chung của văn bản tiêu cực (rút trực tiếp từ `Q2a`, `Q2b`, `Q3`, `Q5`):** Ở tần suất thô (`Q2a`, `Q2b` — với bigram tạo trên chuỗi token đã lọc `[a-z0-9]+` dài `2–100`, không mặc định là hai từ liền nhau trong văn bản thô), lớp Tiêu cực bị chi phối bởi từ chức năng và chủ đề chính trị chung (`the`, `modi`, `and`, `not`, `do not`, `narendra modi`, `can not`). Khi tách độ đặc trưng bằng biến thể `smoothed log-odds + z-score` tham khảo Monroe et al. (2008) (`Q3`, tính trên từ vựng có tổng tần suất tối thiểu `min_total = 20`, tham số làm mượt tự thiết kế `alpha_w = 0,01*(c1+c0) + 1,0`; `z-score` chỉ phản ánh mức liên kết từ vựng, không phải bằng chứng quan hệ nhân quả), các từ liên kết mạnh với lớp Tiêu cực gồm `poor` (`z = 53,60`), `hate` (`z = 52,52`), `fake` (`z = 45,50`), `bad` (`z = 39,31`), `wrong` (`z = 38,92`), `failed` (`z = 38,36`). Theo độ dài (`Q5`), tỷ lệ nhãn Tiêu cực tăng dần ở các bình luận dài trên cả hai nguồn: từ `8,85%` (`<= 8 từ`) lên `29,13%` (`>= 21 từ`) trên Twitter và từ `12,48%` lên `30,36%` trên Reddit.

---

## 3. THIẾT KẾ MÔ HÌNH VÀ CÂN BẰNG DỮ LIỆU (CÂU 2 – 3,0 ĐIỂM)

### 3.1. Chuẩn hóa văn bản và phòng tránh rò rỉ Cross Validation
- **Tiền xử lý:** Mô hình chính dùng `textsense_clean_v3_context` (NFKC, loại tiền tố `RT @user:`, loại URL, chuẩn hóa viết tắt, tách dấu câu), đồng bộ chuẩn hóa và dự đoán trên các mẫu kiểm thử giữa notebook và `03_GIAO_DIEN/predict.py`.
- **Chống rò rỉ trong Cross Validation:** Sử dụng **5-fold `StratifiedGroupKFold`** theo nhóm `near_sig` (`0` trùng nhóm giữa train/val trong từng fold) và chỉ **fit `TF-IDF` riêng bên trong từng fold** (`CV_FOLD_MATS`).
- **Biểu diễn đặc trưng được chọn qua 5-fold CV (`Average Precision`):** `word_plus_char_wb_40k` (`word (1,2)` 20.000 chiều + `char_wb (2,5)` 20.000 chiều; `CV AP = 0,9017 ± 0,0038`), vượt trội so với `word_40k_sublinear` (`0,8837`), `word_40k_rawtf` (`0,8814`) và `word_100k_sublinear` (`0,8772`).

### 3.2. So sánh chiến lược xử lý mất cân bằng lớp và lựa chọn ngưỡng phân loại
Thử nghiệm trên cấu hình cố định **`Logistic Regression L1, C = 1.0`** (cân bằng hoàn toàn bên trong `Train`, đánh giá trên `Validation`; không dùng SMOTE vì chưa có thực nghiệm đánh giá nội suy tuyến tính trên ma trận TF-IDF thưa 40.000 chiều trong phạm vi đồ án):

| Phương án cân bằng | Số mẫu | Ngưỡng | F1 Val | Precision | Recall | Average Precision (AP) |
|---|---:|---:|---:|---:|---:|---:|
| **Không cân bằng + Tối ưu ngưỡng** | 137.172 | 0,3534 | **0,9126** | 0,8960 | 0,9299 | 0,9498 |
| Random Oversampling (1:1) | 213.960 | 0,5708 | 0,9116 | 0,8888 | 0,9356 | **0,9501** |
| class_weight balanced | 137.172 | 0,6287 | 0,9105 | 0,8939 | 0,9277 | 0,9475 |
| Không cân bằng (ngưỡng 0,5) | 137.172 | 0,5000 | 0,8907 | **0,9266** | 0,8574 | 0,9498 |
| Random Undersampling (1:1) | 60.384 | 0,5550 | 0,8889 | 0,8496 | 0,9320 | 0,9288 |

**Kết luận:** Phân biệt rõ tối ưu ngưỡng phân loại (`class_weight=None`, giữ phân bố mẫu tự nhiên, đạt `F1 = 0,9126`, `5,65s`), thay đổi trọng số hàm mất mát (`class_weight balanced`, `0,9105`, `8,99s`) và lấy mẫu lại (`Random Undersampling` nhanh nhất `2,62s` nhưng `F1 = 0,8889`; `Random Oversampling` có `AP = 0,9501` nhưng tốn `11,82s` và phát sinh bản sao).

---

## 4. SO SÁNH VÀ LỰA CHỌN MÔ HÌNH (CÂU 3 – 3,0 ĐIỂM)

### 4.1. Bảng so sánh 5 mô hình đã học và 2 mốc tham chiếu (29.356 mẫu Validation)
**Phương pháp tối ưu và ngân sách tinh chỉnh:**
- **Nhóm 5-fold `StratifiedGroupKFold` CV (`Average Precision`):** `Logistic Regression` (`tol=1e-2, max_iter=150`; ứng viên `L1 C=2,0` dừng tại `n_iter_=[7]`), `Linear SVM (LinearSVC)` (`L1: tol=1e-1, max_iter=120`, ứng viên `C=1,0` dừng tại `n_iter_=34`; `L2: tol=5e-3, max_iter=1000` — ngân sách hội tụ khác nhau giữa L1 và L2; việc dừng trước `max_iter` chỉ cho thấy đạt tiêu chí dừng theo `tol`, không đồng nghĩa chứng minh nghiệm tối ưu toàn cục nghiêm ngặt) và `Naive Bayes`.
- **Nhóm tinh chỉnh trên lưới `Validation` (giới hạn thời gian CPU):** `MLP (ANN)` (`3` cấu hình, `early_stopping=True` dùng tập kiểm tra nội bộ ngẫu nhiên 10% chưa kiểm soát `near_sig`, `max_iter=25`) và `Random Forest` (`3` cấu hình).
- **Mốc tham chiếu:** `VADER` đánh giá trên văn bản đã chuẩn hóa cho TF-IDF (không phản ánh hiệu năng VADER trên tweet thô); `Majority` dự đoán cố định lớp `0`.

| Mô hình | F1 CV ± SD | F1 Val | Precision | Recall | Average Precision (AP) | Ngưỡng |
|---|---:|---:|---:|---:|---:|---:|
| **Logistic Regression** | 0,8950 ± 0,0033 | **0,9185** | **0,9082** | **0,9291** | 0,9539 | 0,3631 |
| Linear SVM (`LinearSVC`) | **0,9020 ± 0,0021** | 0,9176 | 0,9073 | 0,9282 | **0,9545** | -0,1678* |
| MLP (`ANN`) | — | 0,8503 | 0,8407 | 0,8601 | 0,9228 | 0,3589 |
| Random Forest | — | 0,7142 | 0,6582 | 0,7807 | 0,7632 | 0,2703 |
| Naive Bayes (`MultinomialNB`) | 0,6580 ± 0,0052 | 0,6741 | 0,6443 | 0,7068 | 0,7375 | 0,3858 |
| VADER (lexicon) | — | 0,5028 | 0,4251 | 0,6154 | 0,4282 | 0,0000 |
| Majority (all 0) | — | 0,0000 | 0,0000 | 0,0000 | 0,2205 | — |

*Lưu ý: Ngưỡng `-0,1678` của `LinearSVC` là ngưỡng trên `decision_function`, không phải xác suất như `Logistic Regression`.*

- **Lựa chọn mô hình triển khai:** Dù `LinearSVC` đạt `F1 CV` (`0,9020` vs `0,8950`) và `Average Precision (AP)` (`0,9545` vs `0,9539`) cao hơn, `Logistic Regression` ứng viên (`l1_ratio=1.0`, `C=2.0`, `class_weight=None`) có `F1 Validation` sau chọn ngưỡng cao hơn nhẹ (`0,9185` vs `0,9176`), thời gian tinh chỉnh + fit mô hình cuối thấp hơn (`277,95s` vs `455,75s`, tính gồm toàn bộ 5-fold CV trên lưới siêu tham số và fit mô hình cuối), cung cấp xác suất `predict_proba` trực tiếp, và có cùng cấu hình siêu tham số/ngưỡng với Baseline triển khai `binary_logistic_regression.joblib` (`SHA-256: 0b0b70c5...`, `threshold = 0,3631495085851217`). *Lưu ý phân biệt phép kiểm thử:* bài kiểm thử `20` mẫu Test + `6` câu thô trong Cell 55 kiểm chứng **tính đồng bộ giữa notebook (`locked_pipeline`) và ứng dụng web (`03_GIAO_DIEN/predict.py`)**, không dùng để chứng minh sự tương đương tuyệt đối giữa mô hình ứng viên và Baseline triển khai. `Paired Bootstrap 95% CI` trên Validation (`[-0,0020; +0,0036]`) chứa `0`, chưa có bằng chứng rõ về khác biệt trên mẫu Validation (lấy mẫu theo từng quan sát, không phải bằng chứng tương đương thống kê hay kiểm định xác nhận độc lập). Trong phạm vi các cấu hình đã thử trên 5-fold CV, phạt L1 đạt cao hơn L2 (`LR L1 C=2,0`: `CV AP = 0,9477`, `Val F1 = 0,9185`, giữ `4.766/40.000` hệ số khác `0` so với `LR L2 C=5,0`: `CV AP = 0,9222`, `Val F1 = 0,8720`). Thời gian suy luận `0,0011 ms/câu` là thời gian phân loại trên ma trận TF-IDF đã có sẵn, không phải tốc độ toàn ứng dụng.

### 4.2. Đánh giá hậu nghiệm trên Test cùng miền (29.370 mẫu)
- **Logistic Regression (`threshold = 0,3631`):** `F1 = 0,9164`, `Precision = 0,9086`, `Recall = 0,9242`, `Average Precision (AP) = 0,9554`, `ROC-AUC = 0,9823`, ma trận nhầm lẫn `[[22302, 601], [490, 5977]]`.
- *(Tập Test được sử dụng để đánh giá và phân tích hậu nghiệm trong quá trình nghiên cứu. Do đã từng được tiếp xúc trong các thí nghiệm trước, tập này không được xem là holdout hoàn toàn độc lập.)*

### 4.3. Thực nghiệm mở rộng: Pre-trained Twitter-RoBERTa (without project-specific fine-tuning)
- **Cấu hình:** [`cardiffnlp/twitter-roberta-base-sentiment-latest`](https://huggingface.co/cardiffnlp/twitter-roberta-base-sentiment-latest) chạy trên môi trường `.venv_dl` (`Python 3.12`, `PyTorch 2.15.0+cpu`, 16 luồng CPU, không cần GPU; kiểm tra tài nguyên pilot `1.000` mẫu hết `65,99s`, RAM đỉnh `~1,1–1,3 GB`). Ánh xạ từ `id2label={0: 'negative', 1: 'neutral', 2: 'positive'}`: `Negative → 1`, `Neutral/Positive → 0`. (Ghi chú lịch sử Tập C `359` câu tiền xử lý sẵn: LR `F1 = 0,5627`, RoBERTa `F1 = 0,8731`.)

| Giai đoạn (miền chính) | n | Ngưỡng | F1 | Precision | Recall | Average Precision (AP) | ROC-AUC | Thời gian (s) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Validation đầy đủ** | 29.356 | 0,4790 | **0,4935** | 0,3844 | 0,6892 | 0,4538 | 0,7521 | 1.691,80 |
| **Test đầy đủ** | 29.370 | 0,4790 | **0,4937** | 0,3854 | 0,6867 | 0,4544 | 0,7538 | 1.470,37 |

- Trên Test (`29.370` mẫu, ngưỡng Validation `0,4790`), ma trận nhầm lẫn của RoBERTa là `[[15822, 7081], [2026, 4441]]`.

### 4.4. Thực nghiệm mở rộng trên bộ Sentiment140 đầy đủ (498 vs 359 mẫu & phân tích 3 lớp)
Khôi phục `testdata.manual.2009.06.14.csv` từ Stanford (`498` mẫu gốc, `0` trùng lặp và `0` rò rỉ `token_key`/`near_sig` với bộ chính `195.898` dòng) cho thấy Tập B là `359` câu thô được lọc từ `498` câu của Tập A (sau khi loại bỏ `139` mẫu `Neutral (2)`); còn `sentiment140_test.csv` là Tập C đã qua tiền xử lý, tương ứng về nhãn với Tập B nhưng không hoàn toàn giống văn bản thô. Đánh giá trực tiếp trên câu thô gốc (khóa ngưỡng Validation `LR = 0,3631`, `RoBERTa = 0,4790`):

| Mô hình | Tập dữ liệu | N | Precision | Recall | F1 | Average Precision (AP) |
|---|---|---:|---:|---:|---:|---:|
| Logistic Regression (Baseline) | Tập A (498 đầy đủ) | 498 | 0,7732 | 0,4237 | 0,5474 | 0,6659 |
| **Pre-trained Twitter-RoBERTa** | Tập A (498 đầy đủ) | 498 | **0,9408** | **0,8079** | **0,8693** | **0,9437** |
| Logistic Regression (Baseline) | Tập B (359, con Tập A) | 359 | 0,8523 | 0,4237 | 0,5660 | 0,8120 |
| **Pre-trained Twitter-RoBERTa** | Tập B (359, con Tập A) | 359 | **0,9662** | **0,8079** | **0,8800** | **0,9710** |

*(Các chỉ số bổ sung trên Tập A / Tập B: Accuracy lần lượt `0,7510` vs `0,9137` trên Tập A và `0,6797` vs `0,8914` trên Tập B; ROC-AUC lần lượt `0,7291` vs `0,9649` trên Tập A và `0,8129` vs `0,9741` trên Tập B.)*

- **Paired Bootstrap 95% CI (`n = 1.000`, `seed = 42`, lấy mẫu theo từng quan sát trên các mẫu đang có, không suy rộng cho toàn bộ tweet thực tế):** Chênh lệch F1 quan sát (`RoBERTa − LR`) trên Tập A (498 câu thô) là **`+0,3219`** (Bootstrap 95% CI `[0,2604; 0,3889]`; F1 quan sát: LR `0,5474` `[0,4715; 0,6117]`, RoBERTa `0,8693` `[0,8267; 0,9049]`), trên Tập B (359 câu thô) là **`+0,3140`** (Bootstrap 95% CI `[0,2482; 0,3830]`; F1 quan sát: LR `0,5660` `[0,4905; 0,6327]`, RoBERTa `0,8800` `[0,8362; 0,9145]`). Không gộp Tập B (câu thô) với Tập C (359 câu tiền xử lý sẵn).
- **Phân tích 3 lớp của RoBERTa trên 498 mẫu:** `Negative (0)` `F1 = 0,8761`, `Neutral (2)` `F1 = 0,8403` (`Recall = 87,05%`, chỉ `4/139` nhầm sang Negative), `Positive (4)` `F1 = 0,8806` (`Macro F1 = 0,8657`, `Weighted F1 = 0,8678`, `CM = [[145, 17, 15], [4, 121, 14], [5, 11, 166]]`). Không đánh giá 3 lớp bằng Logistic Regression nhị phân vì khác cấu trúc đầu ra.
- **Diễn giải theo từng miền, bản chất nhãn proxy và lý do không triển khai Twitter-RoBERTa:** Không kết luận chung Twitter-RoBERTa tốt hơn Logistic Regression. Sự đảo chiều hiệu năng giữa Logistic Regression và Twitter-RoBERTa trên miền chính (LR ứng viên `0,9185` vs RoBERTa `0,4935` trên Validation) và Sentiment140 (LR Baseline khóa `0,5474` vs RoBERTa `0,8693` trên Tập A) cho thấy khả năng khác biệt đáng kể giữa quy ước nhãn proxy và nhãn cảm xúc thủ công: Logistic Regression có thể học các đặc trưng liên quan đến cơ chế tạo nhãn tự động, nhưng chưa thể tách biệt ảnh hưởng của **Domain Shift**, **Label Shift** và **Label Semantics**. Không chọn Twitter-RoBERTa làm mô hình triển khai vì `F1 Validation` trên bài toán chính thấp hơn, chi phí suy luận CPU cao hơn đáng kể và mô hình truyền thống tích hợp web thuận tiện hơn (Twitter-RoBERTa vẫn có giá trị khi đánh giá ngoài miền).
- **Thực nghiệm mở rộng đa miền:** Thí nghiệm trộn `sentiment140_train.csv` với tỷ lệ `r = 0,2` (trong đó `r` là tỷ lệ số mẫu `general` bổ sung so với số mẫu `political` Train: `27.434 / 137.172 = 0,2000`; quy tắc chọn từ lưới Validation `r ∈ {0,1; 0,2; 0,4}` là tối đa `F1 Val gộp`, và nếu chênh lệch giữa các cấu hình dẫn đầu dưới `0,002` thì ưu tiên `r` nhỏ hơn để giữ miền chính trị) đạt điều kiện A trên `Val general` (`0,7519` vs `0,4566`, chênh lệch F1 quan sát `+0,2953`, Bootstrap mean `+0,2954`, 95% CI ủng hộ) và điều kiện C trên `Val gộp` (`0,8097 >= 0,7330`, ghi nhận lịch sử trên `41.657` mẫu trong `multidomain_experiment.py`; artifact CSV lưu riêng chỉ có `29.356` mẫu `Validation political` từ `validation.csv`, không tách file `Validation general`), nhưng không đạt điều kiện B (`Val political` giảm từ `0,9185` xuống `0,8659`, vượt ngưỡng `-0,01`), nên `DEPLOY_MULTIDOMAIN = False` (tái lập qua `01_TRAIN_MODEL/experiments/multidomain_experiment.py`). Đối chiếu hậu nghiệm trên Test (`binary_old_vs_multidomain.csv`, 95% CI): `Test political` giảm từ `0,9164 [0,9116; 0,9211]` xuống `0,8628 [0,8565; 0,8689]`, trong khi `Test general` tăng từ `0,4336 [0,4214; 0,4474]` lên `0,7469 [0,7381; 0,7550]`.

---

## 5. XÂY DỰNG ỨNG DỤNG (CÂU 4 – 2,0 ĐIỂM)

- **Phạm vi ứng dụng:** TextSense là ứng dụng phân loại cảm xúc tiếng Anh phù hợp nhất với miền văn bản Twitter/Reddit tương đồng dữ liệu huấn luyện và quy ước nhãn của bộ dữ liệu chính; không giới thiệu như một hệ thống nhận diện chính xác mọi tweet tiêu cực ngoài miền.
- **Kiến trúc (`03_GIAO_DIEN/`):** Python HTTP server (`serve_textsense.py`), module suy luận (`predict.py`), SQL Server tùy chọn (`database.py`, không bắt buộc khi chạy ứng dụng), giao diện web (`web/`).
- **Tính năng phục vụ người dùng:** Phân tích đơn câu và giải thích theo từng vế câu, tải lên tệp `CSV/XLSX` hàng loạt (tối đa `100 MB` / `300.000` dòng), xuất báo cáo `CSV/XLSX`, thống kê và lịch sử phiên (khi kết nối SQL Server tùy chọn), cùng 3 bảng màu giao diện trực quan.
- **Đảm bảo tính đúng đắn triển khai:** Chỉ nạp đúng `binary_logistic_regression.joblib` (`threshold = 0,3631495085851217`), không fallback ngầm sang mô hình `E3`, không để phân tích từng vế tự ghi đè dự đoán toàn văn bản, tính `confidence` trực tiếp từ xác suất `predict_proba` theo phân bố huấn luyện (chưa qua hiệu chỉnh/calibration, nên không phải xác suất dự đoán đúng đã được xác nhận trên mọi miền dữ liệu), và đồng bộ chuẩn hóa `v3`/`v4` với notebook.
- **Kết quả kiểm thử:** Toàn bộ `03_GIAO_DIEN/tests/test_web_sentiment.py` (đơn vị, HTTP single/clause/CSV/XLSX/export, đồng bộ `predict.py`, mock SQL Server) đạt **`ALL TESTS PASSED!`**.

---

## 6. KẾT LUẬN VÀ GIỚI HẠN NGHIÊN CỨU

1. **Kết luận chính:** `Logistic Regression (L1, C=2.0, TF-IDF word+char 40.000 chiều)` là mô hình phù hợp nhất để triển khai cho bài toán chính (`Val F1 = 0,9185`, `Test F1 = 0,9164`, `Average Precision (AP) = 0,9554`).
2. **Giới hạn nghiên cứu:** (a) Nhãn Twitter/Reddit là nhãn proxy từ điển; (b) `sentiment140_train.csv` dùng nhãn emoticon, còn `sentiment140_test_full.csv` (`498` mẫu) là tập tweet thực tế do tác giả Sentiment140 gán nhãn thủ công, đáp ứng phương án sử dụng bộ dữ liệu kiểm thử được đề bài cho phép nhưng `498` mẫu không đại diện cho toàn bộ tweet thực tế; (c) Tập `Test` không phải holdout hoàn toàn độc lập; (d) RF và MLP tinh chỉnh với ngân sách nhỏ hơn LR/SVM/NB; (e) Công cụ từ điển Kaggle và điều khoản giấy phép gốc chưa được xác minh đầy đủ.
3. **Hướng phát triển:** Thu thập thêm tập tweet mới và gán nhãn độc lập bởi nhiều người; fine-tune Transformer trên dữ liệu đề tài; thử nghiệm BiLSTM khi có lý do khoa học; tạo tập holdout mới; đánh giá domain adaptation và hiệu chỉnh xác suất (`calibration`).

---

## 7. TÀI LIỆU THAM KHẢO

1. Kaggle Dataset `cosmos98`: *Twitter and Reddit Sentimental Analysis Dataset* (`Twitter_Data.csv`, `Reddit_Data.csv`).
2. Go, A., Bhayani, R., & Huang, L. (2009). *Twitter Sentiment Classification using Distant Supervision* (`Sentiment140`).
3. Barbieri, F., Camacho-Collados, J., Espinosa Anke, L., & Neves, L. (2020). *TweetEval: Unified Benchmark and Comparative Evaluation for Tweet Classification* (`cardiffnlp/twitter-roberta-base-sentiment-latest`).
4. Hutto, C., & Gilbert, E. (2014). *VADER: A Parsimonious Rule-Based Model for Sentiment Analysis of Social Media Text*.
5. Monroe, B. L., Colaresi, M. P., & Quinn, K. M. (2008). *Fightin' Words: Lexical Feature Selection and Evaluation for Identifying the Content of Political Conflict*. Political Analysis, 16(4), 372–403.
6. Pedregosa, F., et al. (2011). *Scikit-learn: Machine Learning in Python*. JMLR 12, 2825–2830.
