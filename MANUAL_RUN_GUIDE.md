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

## 2. Chạy nghiệm thu `01_TRAIN_MODEL/TextSense_Notebook_REVISED.ipynb`

Mở `01_TRAIN_MODEL/TextSense_Notebook_REVISED.ipynb` trong Jupyter / VS Code và chọn **Restart & Run All** (khuyến nghị đặt `TEXTSENSE_USE_SQL=0` nếu máy không cài SQL Server):

```powershell
$env:TEXTSENSE_USE_SQL = "0"
```

### Phân loại cell theo mức độ tốn tài nguyên
- **Nhóm chạy nhanh (< 1 phút tổng cộng):**
  - Cell 0–27: Khai báo, `preprocessing.py`, đọc & làm sạch `Twitter_Data.csv` + `Reddit_Data.csv`, thống kê `Q1–Q5`, bảng `SUSPECT_TERMS_EN`, 4 biểu đồ EDA, chia tập `70/15/15` theo `near_sig`.
  - Cell 34–37: Baseline `Majority` & `VADER`, bảng xếp hạng Validation & Paired Bootstrap.
  - Cell 40–43: Nạp mô hình khóa (kiểm tra SHA-256), đánh giá `Test` 1 lần, ngoài miền & `real_world_eval`, bảng L1 vs L2.
  - Cell 54–58: Kiểm tra đồng bộ `predict.py` và kiểm toán cuối.
- **Nhóm tốn thời gian & CPU (nên chạy từng phần hoặc để chạy qua đêm nếu máy yếu):**
  - **Cell 29:** Chọn TF-IDF bằng 5-fold `StratifiedGroupKFold` (fit TF-IDF riêng trong từng fold) — khoảng 3–5 phút.
  - **Cell 31 (`Logistic Regression`):** 5-fold `StratifiedGroupKFold` qua `Pipeline` (12 cấu hình × 5 fold = 60 lượt fit) — khoảng 6–9 phút.
  - **Cell 32 (`LinearSVC` L1/L2):** 5-fold `StratifiedGroupKFold` qua `Pipeline` (12 cấu hình × 5 fold = 60 lượt fit) — khoảng 8–12 phút.
  - **Cell 33 (`Naive Bayes`, `Random Forest`, `MLP`):** NB (5-fold CV) + RF (3 cấu hình) + MLP (2 cấu hình, toàn bộ Train thưa) — khoảng 4–7 phút.
  - **Cell 49–52 (Nhánh đa miền Sentiment140):** Đọc & làm sạch `sentiment140_train.csv`, chọn `r in {0.1, 0.2, 0.4}`, huấn luyện 5 mô hình đa miền và bootstrap CI — khoảng 6–10 phút.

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
.\.venv-1\Scripts\python.exe -c "import runpy; ns=runpy.run_path('03_GIAO_DIEN/tests/test_web_sentiment.py'); ns['test_contrastive_clause_splitting_without_overfragmentation'](); ns['test_notebook_and_app_normalize_and_threshold_parity'](); print('OK')"
```
2. Khởi động máy chủ cục bộ để thử nghiệm giao diện thực tế (không phụ thuộc SQL Server):
```powershell
.\.venv-1\Scripts\python.exe .\03_GIAO_DIEN\serve_textsense.py
```
Mở trình duyệt tại `http://127.0.0.1:8502` và thử phân loại câu đơn + tệp CSV mẫu.

---

## 5. Thao tác GitHub & Triển khai (người dùng tự thực hiện sau khi nghiệm thu xong)
Sau khi bạn đã chạy `Restart & Run All` thành công, kiểm tra `AUDIT_REPORT.md` và quyết định có giữ `TextSense_Notebook_REVISED.ipynb` hay thay thế `TextSense_Notebook.ipynb`:

```powershell
git status
git add AUDIT_REPORT.md CHANGELOG.md MANUAL_RUN_GUIDE.md requirements.txt 01_TRAIN_MODEL/TextSense_Notebook_REVISED.ipynb 03_GIAO_DIEN/serve_textsense.py 03_GIAO_DIEN/predict.py 03_GIAO_DIEN/tests/test_web_sentiment.py
git commit -m "Audit fixes: leak-free StratifiedGroupKFold CV, app logic & reproducibility"
git push origin main
```
(Nếu dùng Railway auto-deploy từ GitHub, Railway sẽ tự triển khai lại sau khi bạn `git push`.)
