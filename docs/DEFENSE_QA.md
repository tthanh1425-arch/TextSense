# CÂU HỎI VÀ TRẢ LỜI BẢO VỆ ĐỒ ÁN (DEFENSE Q&A)

1. **Tại sao chọn Logistic Regression?**  
   Trên Validation (`29.356` mẫu), `Logistic Regression` đạt `F1 = 0,9185` (cao nhất bảng), chênh lệch nhỏ với `LinearSVC L1` (`0,9176`, chênh `+0,0009`, Paired Bootstrap 95% CI trên Validation `[-0,0020; +0,0036]` chứa `0`, chưa có bằng chứng rõ về khác biệt trong mẫu Validation), nhưng cung cấp xác suất dự đoán trực tiếp (`predict_proba`), ngưỡng giải thích rõ ràng (`0,3631`) và suy luận rất nhanh (`0,0011 ms/câu` trên ma trận TF-IDF đã tính sẵn, không phải tốc độ toàn ứng dụng).

2. **Tại sao chọn phạt L1 thay vì L2?**  
   Kiểm chứng trên cùng lưới 5 giá trị `C` cho thấy `LogisticRegression L1` đạt `CV AP = 0,9477 ± 0,0027`, `Val F1 = 0,9185`, chỉ giữ `4.766 / 40.000` hệ số khác 0 (giải thích tốt hơn), vượt rõ `L2` (`Val F1 = 0,8720`, `CV AP = 0,9222`).

3. **Tại sao sử dụng Word và Character TF-IDF?**  
   Qua 5-fold `StratifiedGroupKFold` CV, `word (1,2) + char_wb (2,5)` (`40.000` chiều) đạt `CV AP = 0,9017 ± 0,0038`, cao hơn `word (1,2)` 40k (`0,8837`) và 100k (`0,8772`) nhờ nắm bắt thêm hình thái từ, biến thể chính tả và từ viết tắt trên mạng xã hội.

4. **Tại sao cần `StratifiedGroupKFold`?**  
   Dữ liệu tweet có nhiều retweet và mẫu câu lặp (`near_sig`). Chia ngẫu nhiên dễ làm các câu cùng mẫu xuất hiện ở cả tập train và val trong cùng fold. `StratifiedGroupKFold` giữ nguyên toàn bộ nhóm `near_sig` trong một fold (`0` trùng nhóm) đồng thời cố gắng duy trì tỷ lệ lớp gần nhau.

5. **Data Leakage đã được xử lý như thế nào?**  
   (a) Loại trùng `token_key` và gom nhóm `near_sig` trước khi chia `70/15/15` (`0` trùng giữa Train/Val/Test, với `sentiment140_test.csv` và với `sentiment140_test_full.csv`); (b) Trong 5-fold CV, `TF-IDF` được fit riêng trên từng fold (`CV_FOLD_MATS`), không fit trước trên toàn bộ Train; (c) Mọi cân bằng dữ liệu chỉ thực hiện bên trong Train.

6. **Vì sao dữ liệu không cân bằng (~77,98% vs ~22,02%) và chọn xử lý ra sao?**  
   Do gộp lớp Trung tính (`0`) và Tích cực (`+1`) thành lớp `0` (Không tiêu cực). Thử nghiệm 5 phương án trên `Logistic Regression L1, C=1.0` cho thấy giữ phân bố tự nhiên + tối ưu ngưỡng Validation đạt `F1 = 0,9126` cao nhất (hơn `class_weight='balanced'` `0,9105`, Oversampling `0,9116`, Undersampling `0,8889`).

7. **Vì sao không sử dụng SMOTE?**  
   TF-IDF tạo ma trận thưa `40.000` chiều (`float32`). Nội suy tuyến tính mẫu thiểu số trong không gian thưa chiều cao làm mất tính thưa (tốn RAM/CPU lớn) và tạo vector tổng hợp không còn phản ánh đúng tần suất từ tự nhiên.

8. **Tại sao Random Forest và MLP không dùng cùng ngân sách CV?**  
   Do giới hạn thời gian CPU khi huấn luyện trên `137.172 × 40.000` đặc trưng thưa (`MLP` 3 cấu hình đã mất `615,89s`, `RF` 3 cấu hình mất `241,38s`). Vì vậy RF và MLP được tinh chỉnh trên `Validation` (`Lưới Val`) và ghi rõ giới hạn ngân sách, không khẳng định đây là hiệu năng tối đa của MLP.

9. **F1, Precision, Recall và Average Precision (AP / PR-AUC) khác nhau như thế nào?**  
   `Precision` đo tỷ lệ dự đoán tiêu cực đúng (hạn chế báo nhầm); `Recall` đo tỷ lệ câu tiêu cực thực tế được phát hiện; `F1` là trung bình điều hòa của hai chỉ số tại một ngưỡng cố định; còn `Average Precision (AP)` (tính bằng `average_precision_score`, thường gọi kèm `PR-AUC`) đánh giá chất lượng xếp hạng xác suất trên toàn bộ các ngưỡng (phù hợp với dữ liệu mất cân bằng hơn Accuracy).

10. **Vì sao RoBERTa có F1 thấp (`0,4935`) trên dữ liệu chính?**  
    Vì đây là `Pre-trained Twitter-RoBERTa (without project-specific fine-tuning)` áp dụng trực tiếp, không tinh chỉnh theo miền chính trị Ấn Độ và quy ước nhãn proxy từ điển của bộ dữ liệu chính (`Twitter_Data` + `Reddit_Data`).

11. **Vì sao RoBERTa có kết quả cao hơn trên Sentiment140 (Tập A `0,8693`, Tập B `0,8800`, Tập C `0,8731`)?**  
    Sentiment140 gồm các tweet tiếng Anh đời thường tổng quát, gần với dữ liệu tweet tiền huấn luyện của RoBERTa hơn so với miền chính trị Ấn Độ, đồng thời tập kiểm thử `498` mẫu của Sentiment140 có nhãn do tác giả gán thủ công (khác với nhãn proxy từ điển của bộ chính). Tuy nhiên, sự khác biệt này phản ánh kết hợp cả **Domain Shift** và **Label Shift / Label Semantics**, chưa có thí nghiệm kiểm soát để tách riêng nguyên nhân. Không nên dùng kết quả `0,8731` của Tập C (359 câu đã tiền xử lý) để đại diện chung cho Sentiment140.

12. **Nhãn proxy có hạn chế gì?**  
    Nhãn sinh tự động bằng từ điển cảm xúc có thể sai ở câu mỉa mai, phủ định phức tạp hoặc chứa từ nhạy cảm trung tính; F1 cao chỉ chứng minh khớp với công cụ gán nhãn gốc, không đồng nghĩa khớp tuyệt đối với đánh giá của con người.

13. **Vì sao không gọi đây là Hate Speech Detection?**  
    Đề tài chỉ phân loại nhị phân sắc thái cảm xúc (`Tiêu cực` / `Không tiêu cực`), không định nghĩa hay gán nhãn thù ghét theo chủng tộc/giới tính. Danh sách từ `SUSPECT_TERMS_EN` chỉ là kiểm tra đặc trưng tham khảo, không phải định nghĩa nhãn.

14. **Tại sao Test không phải holdout hoàn toàn độc lập?**  
    Tập `Test` (`29.370` mẫu) đã được sử dụng trong các vòng đánh giá và phân tích hậu nghiệm trước đó của dự án. Mọi quyết định chọn mô hình và ngưỡng đều khóa trên `Validation`, nhưng để đánh giá độc lập tuyệt đối cần thu thập tập holdout mới.

15. **Ứng dụng sử dụng mô hình nào?**  
    `03_GIAO_DIEN/serve_textsense.py` và `predict.py` chỉ nạp đúng `01_TRAIN_MODEL/outputs/binary_logistic_regression.joblib` (`SHA-256: 0b0b70c5...`), đã loại bỏ fallback ngầm sang `E3` và bỏ quy tắc phân tích vế ghi đè dự đoán toàn văn bản.

16. **Threshold `0,3631` được lựa chọn như thế nào?**  
    Tìm ngưỡng trên đường cong Precision–Recall của tập `Validation` (`29.356` mẫu) sao cho tối đa hóa `F1` lớp `1` (Tiêu cực), hoàn toàn không sử dụng tập `Test`.

17. **`confidence` trong ứng dụng có phải xác suất mô hình đúng không?**  
    Khi mô hình hỗ trợ `predict_proba` (như `LogisticRegression`), `confidence` là xác suất dự đoán trực tiếp của lớp được chọn (`p` cho lớp `1`, `1 - p` cho lớp `0`), phản ánh độ tin cậy của mô hình theo phân bố dữ liệu huấn luyện (chưa qua hiệu chỉnh ngoài miền).

18. **Nếu dữ liệu mới khác miền thì mô hình sẽ gặp vấn đề gì?**  
    Suy giảm hiệu năng do *Domain Shift* (từ vựng, chủ đề mới ngoài chính trị Ấn Độ) và *Label Shift* (tỷ lệ lớp tiêu cực khác nhau: `Twitter/Reddit` `22,02%`, `Sentiment140 Tập A (498)` `35,54%`, `Sentiment140 Tập B/C (359)` `49,30%`), dẫn đến Recall giảm nếu giữ nguyên ngưỡng `0,3631` (trên Sentiment140: Recall LR là `0,4237` ở Tập A và Tập B, và `0,4181` ở Tập C).
