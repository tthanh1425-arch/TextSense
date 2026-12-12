# BÁO CÁO THỰC NGHIỆM TWITTER-ROBERTA ZERO-SHOT (PYTORCH CPU, PYTHON 3.12)

**Mô hình:** `cardiffnlp/twitter-roberta-base-sentiment-latest` (áp dụng trực tiếp **zero-shot**, không fine-tune hay huấn luyện lại; ánh xạ `negative -> 1`, `neutral/positive -> 0`).  
**Môi trường:** `.venv_dl` (`Python 3.12`, `torch 2.15.0+cpu`, `transformers 5.27.1`, `16` luồng CPU, không GPU NVIDIA).  
**Lưu ý về tập Test:** Tập `Test` (`29.370` mẫu) đã từng được tiếp xúc trong các thí nghiệm trước của dự án nên **không** phải tập holdout chưa từng mở; nếu cần đánh giá độc lập tuyệt đối cần thu thập một tập holdout mới.

---

## 1. Giai đoạn 1 — Pilot (1.000 mẫu Validation)
*(Chỉ dùng kiểm tra tốc độ, RAM, CPU và tính ổn định; không dùng làm kết quả đánh giá cuối.)*

- **Thông số chạy:** `batch_size = 32`, `max_length = 128`, thời gian nạp mô hình `22,25s`, thời gian suy luận `65,99s` (`15,15 mẫu/giây`, `65,99 ms/mẫu`).
- **Tài nguyên:** RAM đỉnh `1.337,8 MB`, CPU trung bình `100,0%`.
- **Ước lượng từ Pilot:** `32,29 phút` cho toàn bộ Validation (`29.356`), `32,30 phút` cho toàn bộ Test (`29.370`).
- **Kết quả Pilot (1.000 mẫu):** Ngưỡng `0,5`: `F1 = 0,5308`, `Precision = 0,4319`, `Recall = 0,6885`; Ngưỡng tối ưu Pilot (`0,3363`): `F1 = 0,5335`, `PR-AUC = 0,5061`, `ROC-AUC = 0,7689`.

---

## 2. Giai đoạn 2 — Validation đầy đủ (29.356 mẫu) & So sánh với 5 mô hình đã học

- **Thời gian & Tài nguyên chạy thực tế RoBERTa:** `1.691,8s` (~28,2 phút), tốc độ `17,35 mẫu/giây` (`57,63 ms/mẫu`), RAM đỉnh `1.112,9 MB`, CPU `100,0%`.
- **Ngưỡng tối ưu trên toàn bộ Validation:** `0,4790` (`F1 = 0,4935` vs ngưỡng `0,5` đạt `F1 = 0,4921`).

| Mô hình | Nhóm | F1 (Val) | Precision (Val) | Recall (Val) | PR-AUC (Val) | Ghi chú |
|---|---|---:|---:|---:|---:|---|
| **Logistic Regression (L1, C=2.0)** | Đã học | **0,9185** | **0,9082** | **0,9291** | 0,9539 | Mô hình chính hiện tại (Baseline) |
| Linear SVM (LinearSVC L1, C=1.0) | Đã học | 0,9176 | 0,9073 | 0,9282 | **0,9545** | Hòa thống kê với LR |
| MLP (ANN) | Đã học | 0,8503 | 0,8407 | 0,8601 | 0,9228 | 128 nút ẩn, ma trận thưa |
| Random Forest | Đã học | 0,7142 | 0,6582 | 0,7807 | 0,7632 | 120 cây, max_depth=50 |
| Naive Bayes (MultinomialNB) | Đã học | 0,6741 | 0,6443 | 0,7068 | 0,7375 | `alpha=0.05` |
| VADER (lexicon) | Mốc tham chiếu | 0,5028 | 0,4251 | 0,6154 | 0,4282 | Công cụ từ điển |
| **RoBERTa (zero-shot, thr=0,4790)** | Ngoài chương trình (tiền huấn luyện) | **0,4935** | **0,3844** | **0,6892** | **0,4538** | `ROC-AUC = 0,7521`; không huấn luyện trên dữ liệu đề tài |

---

## 3. Giai đoạn 3 — Ngoài miền (không dùng chọn mô hình/ngưỡng)

| Tập kiểm thử | n | RoBERTa F1 (thr=0,4790) | RoBERTa Precision | RoBERTa Recall | RoBERTa PR-AUC | RoBERTa ROC-AUC | Baseline LR F1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| `sentiment140_test.csv` | 359 | **0,8731** | 0,9658 | 0,7966 | 0,9591 | 0,9621 | 0,5627 |
| `real_world_eval` (đồng thuận) | 123 | **0,9580** | 0,9661 | 0,9500 | 0,9956 | 0,9958 | 0,5263 |

- **Thời gian chạy:** `sentiment140_test`: `14,9s` (`24,11 mẫu/giây`); `real_world_eval`: `2,4s` (`50,57 mẫu/giây`).
- *(Với ngưỡng mặc định `0,5`: `sentiment140_test` đạt `F1 = 0,8696`; `real_world_eval` đạt `F1 = 0,9573`.)*

---

## 4. Giai đoạn 4 — Test đầy đủ (29.370 mẫu, khóa ngưỡng Validation `0,4790`)

- **Thời gian & Tài nguyên:** `1.470,37s` (~24,5 phút), tốc độ `19,98 mẫu/giây` (`50,06 ms/mẫu`), RAM đỉnh `1.052,8 MB`, CPU `99,9%`.
- **Kết quả Test RoBERTa zero-shot:** `F1 = 0,4937`, `Precision = 0,3854`, `Recall = 0,6867`, `PR-AUC = 0,4544`, `ROC-AUC = 0,7538`, ma trận nhầm lẫn `[[15822, 7081], [2026, 4441]]` (so với Baseline Logistic Regression: `F1 = 0,9164`, `PR-AUC = 0,9554`).

---

## 5. Kết luận khoa học
1. **Không thay thế mô hình triển khai hiện tại (`binary_logistic_regression.joblib`)** vì trên bài toán/phân bố dữ liệu chính của đề tài (Validation/Test), RoBERTa zero-shot chỉ đạt `F1 ≈ 0,494` trong khi Logistic Regression đạt `F1 = 0,9164`–`0,9185`.
2. **Bằng chứng thực nghiệm rõ ràng về Domain Shift & bản chất nhãn proxy:** RoBERTa zero-shot (huấn luyện trước trên 124 triệu tweet tiếng Anh thực tế) đạt tới **`F1 = 0,9580`** trên `real_world_eval` (do con người gán) và **`0,8731`** trên `sentiment140_test`, nhưng chỉ đạt **`0,4937`** trên bộ Twitter/Reddit chính trị Ấn Độ. Điều này chứng minh dữ liệu chính của đề tài mang mạnh đặc thù miền chính trị Ấn Độ và quy ước nhãn proxy từ điển, khác đáng kể với cảm xúc tiếng Anh đời thường.
