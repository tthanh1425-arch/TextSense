# BÁO CÁO MỞ RỘNG THỰC NGHIỆM SENTIMENT140 (FINAL)

## 1. Phân biệt ba tập đánh giá Sentiment140
1. **Tập A — 498 mẫu câu thô gốc (`sentiment140_test_full.csv`):** `177` Negative (`0`), `139` Neutral (`2`), `182` Positive (`4`); nhãn do tác giả Sentiment140 gán nhãn thủ công. **Là bộ đánh giá ngoài miền chính thức được ưu tiên.**
2. **Tập B — 359 mẫu câu thô (tập con của Tập A sau khi lọc bỏ 139 Neutral, không phải tập kiểm thử độc lập):** `177` Negative, `182` Positive; dùng phân tích bổ sung bài toán Negative vs Positive.
3. **Tập C — 359 mẫu đã tiền xử lý trước (`sentiment140_test.csv`):** Kết quả lịch sử trên câu đã chuẩn hóa sẵn (`LR F1 = 0,5627`, `RoBERTa F1 = 0,8731`), **không gộp** với Tập B.

---

## 2. Kết quả đánh giá nhị phân & Bootstrap 95% CI (`n = 1.000`, `seed = 42`, paired percentile 2,5%–97,5%)
*(Khóa ngưỡng Validation trước khi đánh giá: `LR = 0.3631495085851217` với `v3_context`; `RoBERTa = 0.4789559543132782`.)*

### 2.1. Tập A — 498 mẫu đầy đủ (chính thức)

| Mô hình | Accuracy | Precision | Recall | F1 quan sát | CI 95% F1 | Macro F1 | AP (PR-AUC) | ROC-AUC |
|---|---:|---:|---:|---:|---|---:|---:|---:|
| Logistic Regression (Baseline) | 0,7510 | 0,7732 | 0,4237 | **0,5474** | `[0,4715; 0,6117]` | 0,6879 | 0,6659 | 0,7291 |
| **Pre-trained Twitter-RoBERTa** | **0,9137** | **0,9408** | **0,8079** | **0,8693** | `[0,8267; 0,9049]` | **0,9024** | **0,9437** | **0,9649** |

- **Chênh lệch F1 quan sát (`RoBERTa − LR`):** **`+0,3219`** (`0,8693 − 0,5474`) | **Bootstrap 95% CI của chênh lệch:** **`[0,2604; 0,3889]`** (Bootstrap mean của hiệu = `0,3239`, Bootstrap mean F1: LR `0,5444`, RoBERTa `0,8683`).

### 2.2. Tập B — 359 mẫu câu thô (bổ sung, không có Neutral)

| Mô hình | Accuracy | Precision | Recall | F1 quan sát | CI 95% F1 | Macro F1 | AP (PR-AUC) | ROC-AUC |
|---|---:|---:|---:|---:|---|---:|---:|---:|
| Logistic Regression (Baseline) | 0,6797 | 0,8523 | 0,4237 | **0,5660** | `[0,4905; 0,6327]` | 0,6561 | 0,8120 | 0,8129 |
| **Pre-trained Twitter-RoBERTa** | **0,8914** | **0,9662** | **0,8079** | **0,8800** | `[0,8362; 0,9145]` | **0,8904** | **0,9710** | **0,9741** |

- **Chênh lệch F1 quan sát (`RoBERTa − LR`):** **`+0,3140`** (`0,8800 − 0,5660`) | **Bootstrap 95% CI của chênh lệch:** **`[0,2482; 0,3830]`** (Bootstrap mean của hiệu = `0,3151`, Bootstrap mean F1: LR `0,5630`, RoBERTa `0,8782`).

---

## 3. Phân tích ba lớp của RoBERTa trên 498 mẫu
*(Không đánh giá 3 lớp cho Logistic Regression nhị phân; không trộn F1 3 lớp với F1 nhị phân.)*

| Lớp | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Negative (`0`) | 0,9416 | 0,8192 | 0,8761 | 177 |
| Neutral (`2`) | 0,8121 | 0,8705 | 0,8403 | 139 |
| Positive (`4`) | 0,8513 | 0,9121 | 0,8806 | 182 |

- **Macro F1:** `0,8657` | **Weighted F1:** `0,8678` | **Confusion Matrix `[[Neg, Neu, Pos]]`:** `[[145, 17, 15], [4, 121, 14], [5, 11, 166]]`.

---

## 4. Diễn giải khoa học & ghi chú Sentiment140 Train
- **Diễn giải:** `Logistic Regression` phù hợp nhất với bài toán chính trên Twitter/Reddit (`Val F1 = 0,9185`, `Test F1 = 0,9164`). `Pre-trained Twitter-RoBERTa` đạt kết quả cao hơn trên Sentiment140 (`0,8693` trên 498 mẫu), phản ánh sự kết hợp của **Domain Shift** và **Label Semantics** (chưa tách biệt nhân quả). Không suy rộng kết quả 498 mẫu cho toàn bộ tweet thực tế.
- **Sentiment140 Train:** Tệp `sentiment140_train.csv` hiện có trong dự án gồm `1.523.975` dòng sau quá trình chuẩn bị dữ liệu; chưa xác minh được đầy đủ nguyên nhân chênh lệch `76.025` dòng so với `1.600.000` mẫu của bộ gốc.
