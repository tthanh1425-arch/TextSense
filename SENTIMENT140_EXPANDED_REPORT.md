# BÁO CÁO MỞ RỘNG THỰC NGHIỆM SENTIMENT140 (498 MẪU ĐẦY ĐỦ & ĐA MIỀN)

## 1. Khôi phục và đối chiếu dữ liệu (`498` vs `359` mẫu)
- Đã khôi phục tệp gốc `testdata.manual.2009.06.14.csv` từ Stanford (`https://cs.stanford.edu/people/alecmgo/trainingandtestdata.zip`), lưu tại `01_TRAIN_MODEL/data/external/sentiment140_test_full.csv` (**không ghi đè** `sentiment140_test.csv`).
- **Phân bố nhãn gốc (498 mẫu, do tác giả Sentiment140 gán nhãn thủ công):** `0` (Negative) = `177`, `2` (Neutral) = `139`, `4` (Positive) = `182`. Ánh xạ nhị phân TextSense: `1` (Tiêu cực) = `177` (`35,54%`), `0` (Không tiêu cực) = `321` (`64,46%`).
- **Xác minh 359 mẫu:** Khi lọc bỏ đúng `139` mẫu `Neutral (2)`, còn lại `359` mẫu khớp **100% nhãn** với `sentiment140_test.csv` (`0` trùng lặp, `0` rò rỉ `token_key`/`near_sig` với bộ chính `195.898` dòng).

---

## 2. Đánh giá nhị phân: Logistic Regression (Baseline) vs Pre-trained Twitter-RoBERTa
*(Cả hai mô hình dùng ngưỡng đã khóa trước: LR `0.3631495085851217`, `v3_context`; RoBERTa `0.4789559543132782`, không tinh chỉnh trên Sentiment140.)*

| Mô hình | Tập dữ liệu | N | Accuracy | Precision | Recall | F1 | Macro F1 | PR-AUC | ROC-AUC |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Logistic Regression (Baseline) | **Tập A: 498 mẫu (đầy đủ)** | 498 | 0,7510 | 0,7732 | 0,4237 | 0,5474 | 0,6879 | 0,6659 | 0,7291 |
| **Pre-trained Twitter-RoBERTa** | **Tập A: 498 mẫu (đầy đủ)** | 498 | **0,9137** | **0,9408** | **0,8079** | **0,8693** | **0,9024** | **0,9437** | **0,9649** |
| Logistic Regression (Baseline) | **Tập B: 359 mẫu (không Neutral)** | 359 | 0,6797 | 0,8523 | 0,4237 | 0,5660 | 0,6561 | 0,8120 | 0,8129 |
| **Pre-trained Twitter-RoBERTa** | **Tập B: 359 mẫu (không Neutral)** | 359 | **0,8914** | **0,9662** | **0,8079** | **0,8800** | **0,8904** | **0,9710** | **0,9741** |

*(Lưu ý: Trên `sentiment140_test.csv` 359 mẫu đã tiền xử lý sẵn trước đó, LR đạt `0,5627` và RoBERTa đạt `0,8731`. Khi chạy trên câu thô gốc giữ nguyên `@mention` và dấu câu, RoBERTa tăng nhẹ lên `0,8800`.)*

### Khoảng tin cậy Paired Bootstrap 95% (`n = 1.000`, `seed = 42`)
- **Tập A (498 mẫu):**
  - `F1 LR`: `0,5444` (`95% CI [0,4715; 0,6117]`) | `Recall LR`: `0,4218` (`[0,3500; 0,4909]`)
  - `F1 RoBERTa`: `0,8683` (`95% CI [0,8267; 0,9049]`) | `Recall RoBERTa`: `0,8073` (`[0,7471; 0,8659]`)
  - **Hiệu F1 (`RoBERTa − LR`):** **`+0,3239`** (`95% CI [0,2604; 0,3889]`, `significant_95 = True`)
- **Tập B (359 mẫu):**
  - `F1 LR`: `0,5630` (`95% CI [0,4905; 0,6327]`) | `Recall LR`: `0,4225` (`[0,3511; 0,4913]`)
  - `F1 RoBERTa`: `0,8782` (`95% CI [0,8362; 0,9145]`) | `Recall RoBERTa`: `0,8059` (`[0,7446; 0,8608]`)
  - **Hiệu F1 (`RoBERTa − LR`):** **`+0,3151`** (`95% CI [0,2482; 0,3830]`, `significant_95 = True`)

---

## 3. Phân tích Sentiment140 ba lớp (RoBERTa trên 498 mẫu)
*(Không đánh giá 3 lớp cho Logistic Regression nhị phân vì khác cấu trúc đầu ra.)*

| Lớp / Trung bình | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Negative (`0`) | 0,9416 | 0,8192 | 0,8761 | 177 |
| Neutral (`2`) | 0,8121 | 0,8705 | 0,8403 | 139 |
| Positive (`4`) | 0,8513 | 0,9121 | 0,8806 | 182 |
| **Macro avg** | **0,8683** | **0,8673** | **0,8657** | **498** |
| **Weighted avg** | **0,8724** | **0,8675** | **0,8678** | **498** |

- **Ma trận nhầm lẫn `[[Neg, Neu, Pos]]`:** `[[145, 17, 15], [4, 121, 14], [5, 11, 166]]`.
- **Phân tích:** RoBERTa nhận diện rất tốt `Neutral` (`Recall = 87,05%`), chỉ `4/139` (`2,88%`) câu Neutral và `5/182` (`2,75%`) câu Positive bị nhầm sang `Negative`. Tỷ lệ phát hiện `Negative` ở chế độ 3 lớp (`argmax`: `F1 = 0,8761`, `Recall = 0,8192`) tương đương và nhỉnh nhẹ so với nhị phân dùng ngưỡng `0,4790` (`F1 = 0,8693`, `Recall = 0,8079`).

---

## 4. Khảo sát mở rộng dữ liệu `sentiment140_train.csv` (`1.523.975` dòng)
- Theo kết quả thí nghiệm đa miền tách biệt tại `TextSense_Appendix_Exploratory_Experiments.ipynb` (chỉ dùng `sentiment140_train.csv` cho Train/Val `general`, lọc sạch rò rỉ `token_key` và `near_sig`, giữ nguyên `sentiment140_test.csv` ngoài Train):
  - `r = 0,1` (`13.717` mẫu): `Val F1 gộp = 0,8064` (`pol = 0,8862`, `gen = 0,7237`).
  - `r = 0,2` (`27.434` mẫu): `Val F1 gộp = 0,8097` (`pol = 0,8659`, `gen = 0,7519`), tăng `sentiment140_test` từ `0,5627` lên `0,7283` (`Recall = 0,7119`), nhưng làm `Val political` giảm `-0,0526` (`> 0,01` giới hạn Quy tắc 6.4).
  - `r = 0,4` (`54.869` mẫu): `Val F1 gộp = 0,7989` (`pol = 0,8236`, `gen = 0,7740`).
- **Kết luận 3 tình huống tổng quát hóa:** (1) Học & kiểm thử cùng miền chính trị Ấn Độ: `LR` đạt `F1 = 0,9164`; (2) `LR` chính trị sang `Sentiment140`: giảm xuống `0,5474` (498) / `0,5660` (359) do *Domain Shift* + *Label Shift* + *Label Semantics*; (3) Trộn `Sentiment140 Train`: cải thiện miền đời thường nhưng đánh đổi trên miền chính trị, nên **giữ nguyên Baseline LR làm mô hình triển khai chính**.
