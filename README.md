# TEXTSENSE — Gắn nhãn các đoạn tweet có nội dung tiêu cực

**Bài toán:** Binary Sentiment Classification (`1` = **Tiêu cực**, `0` = **Không tiêu cực**).  
**Mô hình triển khai chính:** `Logistic Regression (L1, C=2.0, TF-IDF word+char_wb 40.000 chiều)` — `01_TRAIN_MODEL/outputs/binary_logistic_regression.joblib`  
**Threshold:** `0.3631495085851217` | **SHA-256:** `0b0b70c543b19e5fb560e24cac4267321992c042fc9d2aa3864f9cfcbb325b8a`

---

## 1. Tài liệu chính thức trong gói nộp
- **Notebook duy nhất:** [01_TRAIN_MODEL/TextSense_Notebook.ipynb](01_TRAIN_MODEL/TextSense_Notebook.ipynb) (đầy đủ 4 câu, tích hợp dữ liệu, cân bằng, 5 mô hình + 2 mốc, RoBERTa, Sentiment140, thí nghiệm đa miền, kiểm thử ứng dụng và 2 ảnh giao diện thực tế).
- **Báo cáo Word duy nhất:** [04_BAO_CAO/bao_cao_do_an_TextSense.docx](04_BAO_CAO/bao_cao_do_an_TextSense.docx) (khổ A4, đồng bộ với [bao_cao_do_an_TextSense.md](04_BAO_CAO/bao_cao_do_an_TextSense.md)).
- **Mã nguồn & tài nguyên phụ trợ:** `01_TRAIN_MODEL/preprocessing.py`, `01_TRAIN_MODEL/model_card.json`, `01_TRAIN_MODEL/outputs/`, `01_TRAIN_MODEL/experiments/`, `02_SQL_SERVER/textsense.sql`, `03_GIAO_DIEN/`.

## 2. Tóm tắt kết quả thực nghiệm chính
- **Dữ liệu chính (Twitter + Reddit):** `195.898` dòng sạch (`137.172` Train / `29.356` Validation / `29.370` Test, chia theo nhóm `near_sig`, `0` trùng lặp `token_key` và `near_sig` giữa các tập cũng như với `sentiment140_test.csv` 359 và `sentiment140_test_full.csv` 498).
- **Cân bằng dữ liệu (`Logistic Regression L1, C=1.0`):** Giữ phân bố tự nhiên + tối ưu ngưỡng Validation (`F1 = 0,9126`, `AP (PR-AUC) = 0,9498`, `5,65s`; Random Undersampling nhanh nhất `2,62s` nhưng `F1 = 0,8889`).
- **So sánh mô hình (Validation `29.356` mẫu):**
  - `Logistic Regression (L1, C=2.0)`: **F1 = 0,9185** | AP = 0,9539 *(5-fold `StratifiedGroupKFold`)*
  - `Linear SVM (LinearSVC L1, C=1.0)`: F1 = 0,9176 | AP = **0,9545** *(5-fold `StratifiedGroupKFold`, ngưỡng `-0,1678` trên `decision_function`)*
  - `MLP (ANN)`: F1 = 0,8503 | AP = 0,9228 *(Validation grid, `max_iter=25`)*
  - `Random Forest`: F1 = 0,7142 | AP = 0,7632 *(Validation grid, 3 cấu hình)*
  - `Naive Bayes`: F1 = 0,6741 | AP = 0,7375 *(5-fold `StratifiedGroupKFold`)*
  - `VADER`: F1 = 0,5028 | `Majority`: F1 = 0,0000
  - `Pre-trained Twitter-RoBERTa (without project-specific fine-tuning)`: Validation `F1 = 0,4935`, Test `F1 = 0,4937`, Sentiment140 Tập A (`498` mẫu thủ công) `F1 = 0,8693` (vs LR `0,5474`, chênh lệch quan sát `+0,3219`, `95% CI [0,2604; 0,3889]`).
- **Phạm vi mô hình:** `Logistic Regression` đạt hiệu năng cao trên miền bình luận chính trị Twitter/Reddit (`Val F1 = 0,9185`), nhưng suy giảm ngoài miền trên `Sentiment140 Tập A` (`F1 = 0,5474`), do đó không khẳng định nhận diện chính xác mọi văn bản tiêu cực ngoài miền.
- **Đánh giá hậu nghiệm trên Test (`29.370` mẫu):** `F1 = 0,9164`, `Precision = 0,9086`, `Recall = 0,9242`, `AP (PR-AUC) = 0,9554`, `CM = [[22302, 601], [490, 5977]]`.

## 3. Môi trường, chạy lại notebook & khởi động ứng dụng
Môi trường tham chiếu: `Python 3.14.8`, `scikit-learn 1.9.1` (khuyến nghị tạo môi trường ảo riêng; không cần SQL Server khi đặt `TEXTSENSE_USE_SQL=0`).

### Windows (PowerShell — đã kiểm thử với `.venv-1`)
```powershell
$env:TEXTSENSE_USE_SQL = "0"

# 1. Chạy lại toàn bộ notebook (Restart & Run All)
.\.venv-1\Scripts\python.exe -m jupyter nbconvert --to notebook --execute --inplace 01_TRAIN_MODEL/TextSense_Notebook.ipynb

# 2. Chạy kiểm thử đơn vị và HTTP toàn trình
.\.venv-1\Scripts\python.exe 03_GIAO_DIEN/tests/test_web_sentiment.py

# 3. Khởi động giao diện web cục bộ (mở http://127.0.0.1:8502)
.\.venv-1\Scripts\python.exe 03_GIAO_DIEN/serve_textsense.py
```

### Linux / macOS *(chưa kiểm thử trên máy Linux/macOS)*
```bash
export TEXTSENSE_USE_SQL=0
python3 -m venv .venv && source .venv/bin/activate
pip install scikit-learn==1.9.1 pandas numpy matplotlib vaderSentiment joblib openpyxl jupyter

# Chạy lại notebook và kiểm thử web (chưa kiểm thử)
python -m jupyter nbconvert --to notebook --execute --inplace 01_TRAIN_MODEL/TextSense_Notebook.ipynb
python 03_GIAO_DIEN/tests/test_web_sentiment.py
python 03_GIAO_DIEN/serve_textsense.py
```

### Google Colab *(chưa kiểm thử trên Colab)*
```python
# Trong ô đầu tiên của Colab (chưa kiểm thử):
import os
os.environ["TEXTSENSE_USE_SQL"] = "0"
# Cài đặt thư viện nếu thiếu:
# !pip install -q scikit-learn==1.9.1 vaderSentiment openpyxl
# Tải thư mục dự án lên Colab hoặc mount Google Drive, cd vào thư mục gốc repo rồi chạy lần lượt các ô trong 01_TRAIN_MODEL/TextSense_Notebook.ipynb.
```
