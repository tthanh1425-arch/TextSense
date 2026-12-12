# MODEL CARD — TEXTSENSE

## 1. Mô hình triển khai chính
- **Tên bài toán:** Binary Sentiment Classification (*Phân loại cảm xúc tiêu cực và không tiêu cực*, `1` = Tiêu cực, `0` = Không tiêu cực).
- **Thuật toán:** `LogisticRegression` (`l1_ratio=1.0`, `C=2.0`, `class_weight=None`, `solver='liblinear'`).
- **Biểu diễn đặc trưng:** `FeatureUnion` TF-IDF `word (1,2)` (`20.000` chiều) + `char_wb (2,5)` (`20.000` chiều), tổng `40.000` chiều.
- **Tiền xử lý:** `textsense_clean_v3_context` (đồng bộ giữa notebook và `03_GIAO_DIEN/predict.py`).
- **Ngưỡng quyết định (tối ưu F1 trên Validation):** `0.3631495085851217`.
- **Tệp mô hình:** `01_TRAIN_MODEL/outputs/binary_logistic_regression.joblib` (tương đương tuyệt đối với `binary_final_model.joblib`).
- **SHA-256:** `0b0b70c543b19e5fb560e24cac4267321992c042fc9d2aa3864f9cfcbb325b8a`.

## 2. Hiệu năng ghi nhận
- **Validation (`29.356` mẫu):** `F1 = 0,9185`, `Precision = 0,9082`, `Recall = 0,9291`, `AP (PR-AUC) = 0,9539`.
- **Test cùng miền (`29.370` mẫu, hậu nghiệm):** `F1 = 0,9164`, `Precision = 0,9086`, `Recall = 0,9242`, `AP (PR-AUC) = 0,9554`, `ROC-AUC = 0,9823`, `CM = [[22302, 601], [490, 5977]]`.
- **Ngoài miền Sentiment140 (câu thô gốc, ngưỡng khóa Validation):** Tập A (`498` mẫu thủ công): LR `F1 = 0,5474` (`95% CI [0,4715; 0,6117]`) vs `Pre-trained Twitter-RoBERTa` `F1 = 0,8693` (`95% CI [0,8267; 0,9049]`), chênh lệch F1 quan sát `+0,3219` (`95% CI [0,2604; 0,3889]`). Tập B (`359` mẫu không Neutral, câu thô): LR `0,5660` vs RoBERTa `0,8800`, chênh lệch F1 quan sát `+0,3140` (`95% CI [0,2482; 0,3830]`). Tập C (`sentiment140_test.csv` `359` câu đã tiền xử lý sẵn — kết quả lịch sử riêng): LR `0,5627` vs RoBERTa `0,8731`.

## 3. Mô hình mở rộng đối chiếu (không triển khai)
- **Tên:** `Pre-trained Twitter-RoBERTa (without project-specific fine-tuning)` (`cardiffnlp/twitter-roberta-base-sentiment-latest`).
- **Ánh xạ nhãn (`id2label={0: 'negative', 1: 'neutral', 2: 'positive'}`):** `Negative → 1`, `Neutral/Positive → 0`.
- **Ngưỡng tối ưu trên Validation:** `0.4789559543132782`.
- **Kết quả:** Validation (`29.356`) `F1 = 0,4935` (`AP (PR-AUC) = 0,4538`); Test (`29.370`) `F1 = 0,4937` (`AP (PR-AUC) = 0,4544`); Sentiment140 Tập A (`498` câu thô) `F1 = 0,8693`; Sentiment140 Tập B (`359` câu thô, con của Tập A) `F1 = 0,8800`; Sentiment140 Tập C (`359` câu tiền xử lý sẵn — kết quả lịch sử) `F1 = 0,8731`. Chạy trên Python 3.12 + PyTorch CPU 16 luồng.
