# TEXTSENSE — Gắn nhãn các đoạn tweet có nội dung tiêu cực

**Bài toán:** Binary Sentiment Classification (`1` = **Tiêu cực**, `0` = **Không tiêu cực**).  
**Mô hình triển khai chính:** `Logistic Regression (L1, C=2.0, TF-IDF word+char 40.000 chiều)` — `01_TRAIN_MODEL/outputs/binary_logistic_regression.joblib`  
**Threshold:** `0.3631495085851217` | **SHA-256:** `0b0b70c543b19e5fb560e24cac4267321992c042fc9d2aa3864f9cfcbb325b8a`

---

## 1. Cấu trúc thư mục chính
- `01_TRAIN_MODEL/TextSense_Notebook_SUBMISSION_FINAL.ipynb`: Notebook nộp chính thức theo đủ 4 câu của đề bài.
- `01_TRAIN_MODEL/TextSense_Appendix_Exploratory_Experiments.ipynb`: Phụ lục thí nghiệm thăm dò đa miền (Sentiment140).
- `01_TRAIN_MODEL/preprocessing.py`: Chuẩn hóa văn bản `textsense_clean_v4` (dùng cho nhánh đa miền).
- `01_TRAIN_MODEL/outputs/`: Mô hình triển khai khóa, bảng kết quả (`binary_model_comparison.csv`, `binary_balancing_comparison.csv`, `binary_metrics.json`) và biểu đồ.
- `01_TRAIN_MODEL/experiments/roberta/`: Kết quả thực nghiệm mở rộng `Pre-trained Twitter-RoBERTa (without project-specific fine-tuning)` trên PyTorch CPU ([ROBERTA_REPORT.md](01_TRAIN_MODEL/experiments/roberta/ROBERTA_REPORT.md)).
- `02_DATA/README_DATA.md`: Mô tả dữ liệu và điều kiện sử dụng.
- `03_GIAO_DIEN/`: Ứng dụng web (`serve_textsense.py`, `predict.py`, `database.py`, `web/`, `tests/test_web_sentiment.py`).
- `04_BAO_CAO/`: Báo cáo đồ án ([bao_cao_do_an_TextSense_FINAL.md](04_BAO_CAO/bao_cao_do_an_TextSense_FINAL.md) và [bao_cao_do_an_TextSense_FINAL.docx](04_BAO_CAO/bao_cao_do_an_TextSense_FINAL.docx)).
- `docs/`: [DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md), [MODEL_CARD.md](docs/MODEL_CARD.md), [LIMITATIONS.md](docs/LIMITATIONS.md), [DEFENSE_QA.md](docs/DEFENSE_QA.md).

## 2. Tóm tắt kết quả thực nghiệm chính
- **Dữ liệu chính (Twitter + Reddit):** `195.898` dòng sạch (`137.172` Train / `29.356` Validation / `29.370` Test, chia theo nhóm `near_sig`, 0 rò rỉ kể cả với `sentiment140_test.csv` 359 và `sentiment140_test_full.csv` 498).
- **Cân bằng dữ liệu (`Logistic Regression L1, C=1.0`):** Giữ phân bố tự nhiên + tối ưu ngưỡng Validation (`F1 = 0,9126`, `AP (PR-AUC) = 0,9498`, `5,65s`; Random Undersampling nhanh nhất `2,62s` nhưng `F1 = 0,8889`).
- **So sánh mô hình (Validation `29.356` mẫu):**
  - `Logistic Regression (L1, C=2.0)`: **F1 = 0,9185** | AP = 0,9539 *(5-fold `StratifiedGroupKFold`)*
  - `Linear SVM (LinearSVC L1, C=1.0)`: F1 = 0,9176 | AP = **0,9545** *(5-fold `StratifiedGroupKFold`, ngưỡng `-0,1678` trên `decision_function`)*
  - `MLP (ANN)`: F1 = 0,8503 | AP = 0,9228 *(Validation grid, `max_iter=25`)*
  - `Random Forest`: F1 = 0,7142 | AP = 0,7632 *(Validation grid, 3 cấu hình)*
  - `Naive Bayes`: F1 = 0,6741 | AP = 0,7375 *(5-fold `StratifiedGroupKFold`)*
  - `VADER`: F1 = 0,5028 | `Majority`: F1 = 0,0000
  - `Pre-trained Twitter-RoBERTa (without project-specific fine-tuning)`: Validation `F1 = 0,4935`, Test `F1 = 0,4937`, Sentiment140 Tập A (`498` mẫu thủ công) `F1 = 0,8693` (vs LR `0,5474`, chênh lệch quan sát `+0,3219`, `95% CI [0,2604; 0,3889]`).
- **Đánh giá hậu nghiệm trên Test (`29.370` mẫu):** `F1 = 0,9164`, `Precision = 0,9086`, `Recall = 0,9242`, `AP (PR-AUC) = 0,9554`, `CM = [[22302, 601], [490, 5977]]`.

## 3. Chạy kiểm thử & khởi động ứng dụng cục bộ
```powershell
# 1. Chạy kiểm thử đơn vị và HTTP E2E
.\.venv-1\Scripts\python.exe 03_GIAO_DIEN/tests/test_web_sentiment.py

# 2. Khởi động giao diện web cục bộ (không bắt buộc SQL Server)
.\.venv-1\Scripts\python.exe 03_GIAO_DIEN/serve_textsense.py
```
Mở trình duyệt tại `http://127.0.0.1:8502`.
