# BÁO CÁO THỰC NGHIỆM TWITTER-ROBERTA (PYTORCH CPU, PYTHON 3.12)

**Mô hình:** `Pre-trained Twitter-RoBERTa (without project-specific fine-tuning)` — mã mô hình `cardiffnlp/twitter-roberta-base-sentiment-latest` (mô hình Transformer tiền huấn luyện cho phân tích cảm xúc tweet, **không** tinh chỉnh trên dữ liệu đề tài).  
**Ánh xạ nhãn đã đối chiếu (`id2label={0: 'negative', 1: 'neutral', 2: 'positive'}`):** `Negative -> 1`, `Neutral -> 0`, `Positive -> 0`.  
**Môi trường:** `.venv_dl` (`Python 3.12`, `torch 2.15.0+cpu`, `transformers 5.27.1`, `16` luồng CPU, không GPU NVIDIA).  
**Lưu ý về tập Test:** Tập `Test` (`29.370` mẫu) đã từng được tiếp xúc trong các thí nghiệm trước của dự án nên **không** phải tập holdout hoàn toàn chưa từng được xem xét; nếu cần đánh giá độc lập tuyệt đối cần thu thập một tập holdout mới.  
**Lưu ý về dữ liệu loại bỏ:** Tập `real_world_eval_tweets.csv` (dữ liệu tổng hợp do AI tạo) đã bị loại bỏ hoàn toàn khỏi báo cáo chính thức này.

---

## 1. Giai đoạn 1 — Pilot (1.000 mẫu Validation)
*(Chỉ dùng kiểm tra tốc độ, RAM, CPU và tính ổn định; không dùng làm kết quả đánh giá cuối.)*

- **Thông số chạy:** `batch_size = 32`, `max_length = 128`, thời gian nạp mô hình `22,25 giây`, thời gian suy luận `65,99 giây` (`15,15 mẫu/giây`).
- **Tài nguyên:** RAM đỉnh `1.337,8 MB`, CPU trung bình `100,0%`.
- **Kết quả Pilot (1.000 mẫu):** Ngưỡng `0,5`: `F1 = 0,5308`, `Precision = 0,4319`, `Recall = 0,6885`; Ngưỡng tối ưu Pilot (`0,3363`): `F1 = 0,5335`, `PR-AUC = 0,5061`, `ROC-AUC = 0,7689`.

---

## 2. Giai đoạn 2 — Validation đầy đủ (29.356 mẫu) & So sánh với 5 mô hình đã học

- **Thời gian & Tài nguyên chạy thực tế:** `1.691,8 giây` (~28,2 phút), tốc độ `17,35 mẫu/giây`, RAM đỉnh `1.112,9 MB`, CPU `100,0%`.
- **Ngưỡng tối ưu trên toàn bộ Validation:** `0,4790` (`F1 = 0,4935`; ngưỡng mặc định `0,5` đạt `F1 = 0,4921`).

| Mô hình | Nhóm | F1 Validation | Precision | Recall | PR-AUC | Ghi chú |
|---|---|---:|---:|---:|---:|---|
| **Logistic Regression (L1, C=2.0)** | Đã học | **0,9185** | **0,9082** | **0,9291** | 0,9539 | Mô hình triển khai chính |
| Linear SVM (LinearSVC L1, C=1.0) | Đã học | 0,9176 | 0,9073 | 0,9282 | **0,9545** | Hòa thống kê với LR |
| MLP (ANN) | Đã học | 0,8503 | 0,8407 | 0,8601 | 0,9228 | 128 nút ẩn, ma trận thưa |
| Random Forest | Đã học | 0,7142 | 0,6582 | 0,7807 | 0,7632 | 120 cây, max_depth=50 |
| Naive Bayes (MultinomialNB) | Đã học | 0,6741 | 0,6443 | 0,7068 | 0,7375 | `alpha=0.05` |
| VADER (lexicon) | Mốc tham chiếu | 0,5028 | 0,4251 | 0,6154 | 0,4282 | Công cụ từ điển |
| **Pre-trained Twitter-RoBERTa** | Mở rộng (tiền huấn luyện) | **0,4935** | **0,3844** | **0,6892** | **0,4538** | `ROC-AUC = 0,7521`; không tinh chỉnh trên dữ liệu đề tài |

---

## 3. Giai đoạn 3 — Ngoài miền: `sentiment140_test.csv` (359 mẫu)
*(Không dùng để chọn mô hình hay ngưỡng. Đây là dữ liệu lấy từ bộ Sentiment140, nhãn gốc suy ra từ biểu tượng cảm xúc, không phải nhãn con người kiểm duyệt thủ công và không phải dữ liệu do nhóm tự thu thập.)*

| Mô hình | n | Ngưỡng | F1 | Precision | Recall | PR-AUC | ROC-AUC |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Pre-trained Twitter-RoBERTa** | 359 | 0,4790 | **0,8731** | 0,9658 | 0,7966 | 0,9591 | 0,9621 |
| Baseline Logistic Regression | 359 | 0,3631 | 0,5627 | — | 0,4181 | 0,8085 | — |

- **Thời gian chạy RoBERTa:** `14,9 giây` (`24,11 mẫu/giây`, RAM `977 MB`).

---

## 4. Giai đoạn 4 — Test đầy đủ (29.370 mẫu, khóa ngưỡng Validation `0,4790`)

- **Thời gian & Tài nguyên:** `1.470,37 giây` (~24,5 phút), tốc độ `19,98 mẫu/giây`, RAM đỉnh `1.052,8 MB`, CPU `99,9%`.
- **Kết quả Test RoBERTa:** `F1 = 0,4937`, `Precision = 0,3854`, `Recall = 0,6867`, `PR-AUC = 0,4544`, `ROC-AUC = 0,7538`, ma trận nhầm lẫn `[[15822, 7081], [2026, 4441]]` (so với Baseline Logistic Regression: `F1 = 0,9164`, `PR-AUC = 0,9554`).

---

## 5. Diễn giải khoa học: Domain Shift và Label Shift / Label Semantics
1. **Không kết luận RoBERTa tốt hơn Logistic Regression:** Trên bộ dữ liệu chính của đề tài (Validation/Test), RoBERTa đạt kết quả thấp (`F1 ≈ 0,494`), trong khi Logistic Regression đạt `F1 = 0,9164`–`0,9185`. Vì vậy, **giữ Logistic Regression làm mô hình triển khai chính**.
2. **Phân biệt hai cơ chế có thể góp phần tạo ra sự chênh lệch (chưa có thiết kế kiểm soát để tách riêng nguyên nhân nào là chủ yếu):**
   - **Domain Shift (khác biệt phân bố dữ liệu):** Bộ dữ liệu chính tập trung mạnh vào tweet/Reddit chủ đề chính trị Ấn Độ, khác với miền tweet tiếng Anh tổng quát của Sentiment140.
   - **Label Shift / Label Semantics (khác biệt phân bố hoặc ý nghĩa nhãn):** Bộ dữ liệu chính sử dụng nhãn proxy tự động (có lớp trung tính gộp vào `0`), còn Sentiment140 sử dụng nhãn suy ra từ biểu tượng cảm xúc; mục tiêu dự đoán hai bộ có thể khác nhau.
