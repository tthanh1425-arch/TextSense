# HƯỚNG DẪN NGƯỜI DÙNG TỰ CHẠY VÀ NGHIỆM THU (MANUAL RUN GUIDE)

## 1. Chuẩn bị môi trường
Mở PowerShell tại thư mục gốc dự án (`TextSense`) và kích hoạt môi trường `.venv-1` (hoặc tạo môi trường đúng phiên bản trong `requirements.txt`):

```powershell
.\.venv-1\Scripts\Activate.ps1
python --version
# Kỳ vọng: Python 3.14.8, scikit-learn 1.9.1
```

Nếu tạo môi trường mới sạch:
```powershell
python -m venv .venv_clean
.\.venv_clean\Scripts\Activate.ps1
pip install -r requirements.txt
```

---

## 2. Hai chế độ chạy `01_TRAIN_MODEL/TextSense_Notebook_SUBMISSION_FINAL.ipynb`

### Chế độ 1 — Nghiệm thu để nộp (khuyến nghị, < 1 phút)
- **Không** chọn **Restart & Run All** (tránh chạy lại các cell huấn luyện/CV tốn CPU).
- Sử dụng mô hình khóa `01_TRAIN_MODEL/outputs/binary_logistic_regression.joblib` và các tệp kết quả CSV/JSON đã xác minh trong `01_TRAIN_MODEL/outputs/` và `01_TRAIN_MODEL/experiments/roberta/`.
- Chỉ chạy các cell kiểm tra nhẹ: đọc dữ liệu, thống kê `Q1–Q5` bằng `pandas`, kiểm tra rò rỉ `near_sig`, nạp mô hình khóa kiểm tra `SHA-256`, đồng bộ `predict.py` và xuất `MANIFEST.json`.

### Chế độ 2 — Tái lập toàn bộ nghiên cứu (chạy lại từ đầu)
- Đặt `$env:TEXTSENSE_USE_SQL = "0"` nếu máy không cài SQL Server, sau đó mở `01_TRAIN_MODEL/TextSense_Notebook_SUBMISSION_FINAL.ipynb` và chọn **Restart & Run All**.
- **Lưu ý SQL Server (Cell 14):** Nếu bật `USE_SQL_SERVER = True`, bạn phải đặt thêm biến môi trường `$env:TEXTSENSE_ALLOW_SQL_OVERWRITE = "1"` để xác nhận cho phép xóa và nạp lại bảng `dbo.Tweets` và `dbo.TweetTokens`.

### Phân loại cell theo mức độ tốn tài nguyên
- **Nhóm chạy nhanh (< 1 phút tổng cộng):**
  - Cell 0–25: Khai báo, đọc & làm sạch `Twitter_Data.csv` + `Reddit_Data.csv`, thống kê `Q1–Q5` bằng `pandas` (SQL `Q1` tùy chọn), `2` biểu đồ EDA (`fig_1_1`, `fig_1_3`), chia tập `70/15/15` theo `near_sig` và kiểm rò rỉ (`359` và `498` mẫu).
  - Cell 34–37: Baseline `Majority` & `VADER`, bảng xếp hạng Validation (`AP (PR-AUC)`) & Paired Bootstrap.
  - Cell 38–49: Nạp mô hình khóa (kiểm tra SHA-256), đánh giá hậu nghiệm trên `Test`, đối chiếu Sentiment140 (`498` và `359` mẫu) và tích hợp kết quả RoBERTa từ JSON đã lưu.
  - Cell 51–54: Ghi lịch sử SQL tùy chọn (`MacroF1` đúng chuẩn), kiểm tra đồng bộ `predict.py` và xuất `MANIFEST.json`.
- **Nhóm tốn thời gian & CPU (chỉ chạy ở Chế độ 2):**
  - **Cell 28:** Chọn TF-IDF bằng 5-fold `StratifiedGroupKFold` (fit TF-IDF riêng trong từng fold).
  - **Cell 31–33 (`LR`, `LinearSVC` L1/L2, `NB`, `RF`, `MLP`):** 5-fold `StratifiedGroupKFold` và lưới Validation.
  - **Phụ lục `TextSense_Appendix_Exploratory_Experiments.ipynb`:** Thí nghiệm đa miền Sentiment140, `SUSPECT_TERMS_EN`, phân nhóm lỗi tự động (`A.2`), `Q4` (`A.3`) và `Tập C` (`A.4`).

---

## 3. Kiểm tra bảo toàn mô hình khóa
Sau khi chạy xong notebook, kiểm tra lại SHA-256 của mô hình khóa không thay đổi:

```powershell
Get-FileHash .\01_TRAIN_MODEL\outputs\binary_logistic_regression.joblib -Algorithm SHA256
# Giá trị bắt buộc: 0B0B70C543B19E5FB560E24CAC4267321992C042FC9D2AA3864F9CFCBB325B8A
```

---

## 4. Kiểm tra ứng dụng web (`03_GIAO_DIEN`)
1. Chạy bộ kiểm tra đơn vị:
```powershell
.\.venv-1\Scripts\python.exe 03_GIAO_DIEN/tests/test_web_sentiment.py
```
2. Khởi động máy chủ cục bộ để thử nghiệm giao diện thực tế (không phụ thuộc SQL Server):
```powershell
.\.venv-1\Scripts\python.exe .\03_GIAO_DIEN\serve_textsense.py
```
Mở trình duyệt tại `http://127.0.0.1:8502` và thử phân loại câu đơn + tệp CSV mẫu.

---

## 5. Thao tác GitHub & Triển khai (người dùng tự thực hiện sau khi nghiệm thu xong)
Sau khi kiểm tra xong `PROJECT_FINAL_AUDIT_REPORT.md` và `FINAL_RELEASE_CHECKLIST.md`, bạn có thể chủ động `git add`, `git commit` và `git push` bộ hồ sơ nộp lên GitHub. (Nếu dùng Railway auto-deploy từ GitHub, Railway sẽ tự triển khai lại sau khi bạn `git push`.)
