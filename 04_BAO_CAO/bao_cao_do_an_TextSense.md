# BÁO CÁO ĐỒ ÁN MÔN HỌC – TEXTSENSE V4

---

# PHẦN MỞ ĐẦU

### 1. Trang bìa
- **Trường:** ................................................................................
- **Khoa / Bộ môn:** ................................................................................
- **Học phần:** Khoa học dữ liệu ứng dụng (THU088)
- **Tên đề tài:** **TextSense V4 – Phân loại bình luận tiêu cực trên mạng xã hội bằng phương pháp học máy và đánh giá chuyển miền dữ liệu**
- **Giảng viên hướng dẫn:** ................................................................................
- **Sinh viên thực hiện:** ................................................................................
- **Lớp:** 23QLTT
- **Năm học:** 2026

### 2. Lời cam đoan
Tôi xin cam đoan toàn bộ nội dung nghiên cứu, quy trình xử lý dữ liệu, mã nguồn thực nghiệm, số liệu định lượng và kết quả kiểm thử trình bày trong báo cáo này là sản phẩm thực hiện trung thực của bản thân trong khuôn khổ đồ án môn học Khoa học dữ liệu ứng dụng (THU088). Mọi số liệu, biểu đồ và kết luận đều được trích xuất và đối chiếu trực tiếp từ các tệp artifact, nhật ký thực thi và báo cáo kiểm thử trong repository dự án TextSense V4, không sao chép hoặc ngụy tạo kết quả.

### 3. Lời cảm ơn
Xin chân thành cảm ơn Giảng viên hướng dẫn môn Khoa học dữ liệu ứng dụng đã tận tình định hướng phương pháp nghiên cứu khoa học dữ liệu, kiểm soát tính chặt chẽ chống rò rỉ dữ liệu trong thực nghiệm và góp ý chuyên môn giúp hoàn thiện đồ án TextSense V4.

### 4. Tóm tắt (Abstract)
Trên các nền tảng mạng xã hội như Twitter và Reddit, khối lượng lớn bình luận ngắn chứa nhiều từ viết tắt, cấu trúc phủ định và sắc thái phụ thuộc ngữ cảnh gây khó khăn cho việc giám sát thủ công. Đồ án **TextSense V4** nghiên cứu và xây dựng hệ thống phân loại nhị phân bình luận tiếng Anh thành hai nhóm `1` (Tiêu cực) và `0` (Không tiêu cực, gộp từ trung tính và tích cực) theo quy ước nhãn proxy, đồng thời khảo sát khả năng tổng quát hóa ngoài miền. Tập dữ liệu chính trị hợp nhất từ `Twitter_Data.csv` (162.980 dòng) và `Reddit_Data.csv` (37.249 dòng) sau làm sạch và khử trùng lặp còn 196.050 mẫu duy nhất (22,01% lớp Tiêu cực), được chia phân tầng (`seed=42`) thành Train (133.314), Validation (23.526) và Test độc lập `T1` (39.210). Tập bổ sung `Sentiment140` (1.513.897 mẫu sạch không rò rỉ) cung cấp tập đánh giá ngoài miền `T2` (60.000 mẫu) và các tập huấn luyện đa miền cho chuỗi thí nghiệm có kiểm soát `E0–E6`. Kết quả thực nghiệm cho thấy `TF-IDF` (word n-gram `(1,2)`, 40.000 đặc trưng) kết hợp `LinearSVC` (`C = 1,0`, ngưỡng `-0,192201` chọn trên Validation) vượt trội `MultinomialNB` (`F1 = 0,6692`) và `LogisticRegression` (`F1 = 0,8366`): mô hình `E0-Artifact` chốt theo tiêu chí miền chính trị đạt **Accuracy 94,76%**, **F1 = 0,8826** và **PR-AUC = 0,9380** trên `T1`, nhưng giảm xuống **F1 = 0,4497** trên `T2`. Khi bổ sung `Sentiment140` có trọng số nguồn (`r = 0,15`) và đặc trưng phủ định `not_`, cấu hình `E3` đạt cân bằng liên miền với `T1 F1 = 0,8004` và `T2 F1 = 0,7859`. Sản phẩm ứng dụng web 3 tầng (`predict.py`, `serve_textsense.py`, giao diện HTML/JS, kết nối SQL Server `TextSenseDB`) đã vượt qua kiểm thử tự động API/pipeline (`PASS WITH WARNINGS`), trong khi kiểm thử trình duyệt trực quan chưa thực thi trong môi trường sandbox.

**Từ khóa (Keywords):** Phân loại cảm xúc, Mạng xã hội, Học máy, TF-IDF, LinearSVC, Chuyển miền dữ liệu, TextSense.

### 5. Mục lục và danh mục
[[WORD_TOC]]

#### Danh mục hình
- Hình 2.1. Phân bố nhãn gốc (-1, 0, 1) trên dữ liệu nguồn chính trị
- Hình 2.2. Phân bố nhãn nhị phân (0 = Không tiêu cực, 1 = Tiêu cực)
- Hình 2.3. Phân bố số lượng bình luận theo nguồn Twitter và Reddit
- Hình 2.4. Phân bố độ dài văn bản theo số từ trong tập dữ liệu sạch
- Hình 2.5. Top 20 từ xuất hiện nhiều nhất trong tập dữ liệu chính trị
- Hình 3.1. Sơ đồ pipeline huấn luyện, tối ưu và kiểm thử chống rò rỉ TextSense V4
- Hình 4.1. So sánh các mô hình phân loại trên tập kiểm thử độc lập T1
- Hình 4.2. Đường cong Precision–Recall của các mô hình trên tập kiểm thử T1
- Hình 4.3. Ma trận nhầm lẫn của LinearSVC trên tập kiểm thử T1
- Hình 4.4. So sánh F1-score trên T1 (Chính trị) và T2 (Sentiment140) của 14 cấu hình E0–E6
- Hình 4.5. Đường cong đánh đổi liên miền E6 theo quy mô dữ liệu Sentiment140
- Hình 5.1. Kiến trúc ứng dụng 3 tầng và luồng xử lý hệ thống TextSense

#### Danh mục bảng
- Bảng 2.1. Tổng hợp phân bố nhãn gốc và nhãn nhị phân theo nguồn dữ liệu
- Bảng 2.2. Quy trình làm sạch và loại rò rỉ dữ liệu Sentiment140 theo chuẩn v4
- Bảng 2.3. Kiểm tra tính toàn vẹn SHA-256 của dữ liệu nguồn và các tập chia
- Bảng 3.1. Số lượng dòng trước và sau làm sạch các nguồn dữ liệu
- Bảng 3.2. Phân bố các tập dữ liệu chính thức (`Train`, `Validation`, `T1`, `T2`, `E6`)
- Bảng 3.3. So sánh biện pháp xử lý mất cân bằng lớp trên tập kiểm thử T1
- Bảng 4.1. So sánh hiệu suất 6 cấu hình mô hình trên Validation (23.526) và Test T1 (39.210)
- Bảng 4.2. Kết quả Stratified 5-fold Cross-Validation cho siêu tham số C
- Bảng 4.3. Kết quả đánh giá 14 mô hình `E0–E6` trên tập kiểm thử `T1` và `T2`
- Bảng 4.4. Phân tích khác biệt thống kê (Paired Bootstrap & McNemar + Holm) trên T1
- Bảng 4.5. Tổng hợp 20 mẫu lỗi tiêu biểu của mô hình trên tập kiểm thử
- Bảng 4.6. Top 10 đặc trưng có trọng số lớn nhất cho mỗi lớp
- Bảng 4.7. Kết quả kiểm thử trực tiếp trên 7 văn bản mới và lô 100 bình luận
- Bảng 5.1. Lược đồ các bảng trong cơ sở dữ liệu SQL Server `TextSenseDB` (kiểm tra chỉ đọc 8D-1)
- Bảng 5.2. Bảng tổng hợp ca kiểm thử ứng dụng TextSense (8B–8D)
- Bảng 5.3. Danh sách lỗi hệ thống và trạng thái xử lý trước khi nộp đồ án

#### Danh mục từ viết tắt
- **API:** Giao diện lập trình ứng dụng (*Application Programming Interface*)
- **CI:** Khoảng tin cậy (*Confidence Interval*)
- **CV:** Kiểm chứng chéo (*Cross-Validation*)
- **FN / FP / TN / TP:** Âm tính giả / Dương tính giả / Âm tính thật / Dương tính thật
- **LinearSVC / SVM:** Máy vector hỗ trợ tuyến tính (*Linear Support Vector Classification*)
- **NB:** Bộ phân loại Naive Bayes (*Multinomial Naive Bayes*)
- **NLP:** Xử lý ngôn ngữ tự nhiên (*Natural Language Processing*)
- **PR-AUC:** Diện tích dưới đường cong Precision–Recall (*Precision-Recall Area Under Curve*)
- **TF-IDF:** Tần suất từ – Nghịch đảo tần suất tài liệu (*Term Frequency–Inverse Document Frequency*)

---

# CHƯƠNG 1. GIỚI THIỆU

### 1.1. Bối cảnh và lý do chọn đề tài
Sự phát triển nhanh chóng của các mạng xã hội như Twitter và Reddit đã biến không gian trực tuyến thành kênh phản ánh dư luận xã hội sôi động, đặc biệt trong các cuộc thảo luận về chính sách công và sự kiện chính trị. Mỗi ngày, hàng trăm nghìn bình luận ngắn được tạo ra với đặc trưng ngôn ngữ phi chính thống: nhiều từ viết tắt, sai chính tả, chứa liên kết URL, ký hiệu retweet và cấu trúc phủ định đa dạng. Việc đọc và phân loại thủ công khối lượng văn bản này để nhận diện các phản hồi mang sắc thái tiêu cực là không khả thi về mặt thời gian và nhân lực.

Các kỹ thuật Xử lý ngôn ngữ tự nhiên (NLP) và Học máy (Machine Learning) cho phép tự động hóa quá trình biểu diễn văn bản và phân loại sắc thái cảm xúc ở quy mô lớn. Trong bối cảnh đồ án học phần Khoa học dữ liệu ứng dụng (THU088), việc lựa chọn hai bộ dữ liệu thảo luận chính trị tiếng Anh từ Twitter và Reddit làm nguồn nghiên cứu chính, kết hợp khảo sát mở rộng sang dữ liệu tweet đời thường (`Sentiment140`), giúp đánh giá toàn diện cả hiệu năng trong miền mục tiêu lẫn giới hạn chuyển miền của mô hình tuyến tính. Từ đó, hệ thống **TextSense V4** được xây dựng nhằm kết nối chặt chẽ giữa quy trình thực nghiệm khoa học dữ liệu và một ứng dụng web hoàn chỉnh.

### 1.2. Phát biểu bài toán
Bài toán nghiên cứu của TextSense V4 được phát biểu dưới dạng **bài toán phân loại văn bản nhị phân**: cho một chuỗi văn bản bình luận tiếng Anh đầu vào `x`, mô hình học máy thực hiện ánh xạ `f(x) → y ∈ {0, 1}`, trong đó:
- **`y = 1` (Tiêu cực):** Bình luận thể hiện sắc thái phản đối, chỉ trích, phàn nàn hoặc cảm xúc tiêu cực.
- **`y = 0` (Không tiêu cực):** Bình luận không chứa nội dung tiêu cực, được gộp từ hai trạng thái của dữ liệu gốc là **Trung tính** và **Tích cực**.

Cơ chế phân loại của mô hình tuyến tính dựa trên giá trị khoảng cách có dấu tới siêu phẳng (`decision_score`): nếu `decision_score > threshold` thì gán nhãn `1`, ngược lại gán nhãn `0`. Một đặc điểm phương pháp luận quan trọng cần làm rõ là toàn bộ nhãn huấn luyện và đánh giá chính thức (`T1`, `T2`) đều là **nhãn proxy tự động** kế thừa từ quy ước của bộ dữ liệu nguồn (nhãn `-1/0/1` ở Twitter/Reddit và nhãn emoticon `0/1` ở Sentiment140), không phải nhãn được đội ngũ chuyên gia con người gán thủ công. Do đó, mọi kết luận về độ chính xác phản ánh mức độ phù hợp với hệ quy ước nhãn proxy này.

### 1.3. Mục tiêu nghiên cứu
**Mục tiêu tổng quát:** Xây dựng, kiểm chứng và đánh giá một hệ thống phân loại bình luận tiêu cực tiếng Anh bằng học máy theo quy trình chống rò rỉ dữ liệu, đồng thời phát triển và kiểm thử ứng dụng web TextSense phục vụ phân tích đơn lẻ và hàng loạt.

**Mục tiêu cụ thể:**
1. Thu thập, hợp nhất và phân tích thống kê mô tả dữ liệu bình luận từ Twitter và Reddit (cùng tập bổ sung Sentiment140).
2. Thiết kế quy trình làm sạch, chuẩn hóa văn bản (`v3_context` và `v4`) và khử trùng lặp triệt để.
3. Xây dựng các tập dữ liệu `Train`, `Validation`, `T1`, `T2` có khóa mã băm SHA-256 chống rò rỉ.
4. Huấn luyện và đối chiếu các mô hình học máy cổ điển (`MultinomialNB`, `LogisticRegression`, `LinearSVC`) cùng các baseline (`Majority`, `VADER`).
5. Thực hiện tối ưu siêu tham số qua Stratified 5-fold Cross-Validation và chọn ngưỡng quyết định trên Validation.
6. Đánh giá khả năng tổng quát hóa và hiện tượng lệch miền qua chuỗi thực nghiệm `E0–E6` trên `T1` và `T2`.
7. Xây dựng ứng dụng web 3 tầng tích hợp API HTTP, xuất CSV/XLSX và kết nối cơ sở dữ liệu SQL Server `TextSenseDB`.
8. Kiểm thử toàn diện tính nhất quán giữa mô hình, pipeline suy luận, API và giao diện.

### 1.4. Đối tượng và phạm vi nghiên cứu
- **Ngôn ngữ và nguồn dữ liệu:** Văn bản tiếng Anh từ `Twitter_Data.csv`, `Reddit_Data.csv` (nguồn chính) và `sentiment140_train.csv` (nguồn bổ sung). Tiếng Việt và các ngôn ngữ khác không thuộc phạm vi huấn luyện; khi gặp ký tự có dấu tiếng Việt vượt ngưỡng quy định, pipeline chủ động từ chối phân loại thay vì dự đoán sai lệch.
- **Chủ đề và phạm vi phân loại:** Tập trung vào thảo luận chính trị tiếng Anh (bối cảnh Ấn Độ ở dữ liệu gốc) và đối chứng chuyển miền sang tweet đời thường. Bài toán chỉ phân loại nhị phân (`0/1`), không phân tích cảm xúc đa lớp chi tiết, không phát hiện ngôn từ thù ghét (*hate speech*) hay suy luận lập trường chính trị.
- **Phạm vi mô hình và ứng dụng:** Khảo sát các mô hình học máy cổ điển trên biểu diễn thưa TF-IDF; chưa thực thi các mô hình học sâu Transformer (như RoBERTa). Ứng dụng web hiện chạy ở môi trường phát triển cục bộ (`127.0.0.1:8502`), chưa triển khai trên hạ tầng sản xuất đám mây.

### 1.5. Đóng góp của đồ án
- **Về dữ liệu và quy trình xử lý:** Đề xuất quy trình làm sạch lũy đẳng `textsense_clean_v4` (xử lý HTML entities, viết tắt tách khoảng trắng theo ngữ cảnh) và cơ chế kiểm soát rò rỉ dữ liệu bằng mã băm SHA-256 giữa miền chính trị và `1,51` triệu mẫu Sentiment140.
- **Về thực nghiệm:** Cung cấp bằng chứng định lượng (kèm Bootstrap CI 95% và kiểm định McNemar hiệu chỉnh Holm-Bonferroni) về hiệu quả của `LinearSVC` trên dữ liệu thưa chiều cao và sự đánh đổi liên miền khi trộn dữ liệu đời thường ở các tỷ lệ và trọng số khác nhau (`E0–E6`).
- **Về ứng dụng:** Hoàn thiện phần mềm TextSense chạy cục bộ với API phân tích đơn (kèm tách mệnh đề đối lập), phân tích lô CSV/XLSX, lưu lịch sử SQL Server và bộ kiểm thử tự động. Đồ án không tuyên bố đóng góp thuật toán học máy mới mà tập trung ứng dụng và kiểm chứng chặt chẽ các thuật toán chuẩn mực.

### 1.6. Cơ sở lý thuyết
- **Khai phá văn bản (Text Mining) và Tiền xử lý (Text Cleaning & Tokenization):** Chuyển văn bản phi cấu trúc thành chuỗi token sạch bằng cách chuẩn hóa bảng mã Unicode (NFKC), loại bỏ nhiễu (URL, tiền tố `RT @user:`), chuyển chữ thường (`casefold`), mở rộng từ viết tắt phủ định (*contractions*) và tách từ theo khoảng trắng.
- **Biểu diễn TF-IDF:** Kết hợp tần suất từ trong tài liệu (TF) và nghịch đảo tần suất tài liệu (IDF) để đánh trọng số từ đặc trưng và giảm trọng số từ phổ thông (Salton & Buckley, 1988). Với tùy chọn `sublinear_tf=True`, trọng số tần suất được tính theo công thức `wf(t, d) = 1 + log(tf(t, d))` (nếu `tf > 0`), và `TF-IDF(t, d) = wf(t, d) × log((1 + N) / (1 + df(t))) + 1` (theo chuẩn làm mượt của Scikit-learn) trước khi chuẩn hóa vector L2. Ưu điểm là đơn giản, tính toán nhanh trên ma trận thưa; hạn chế là bỏ qua trật tự từ dài và ngữ nghĩa ẩn.
- **Multinomial Naive Bayes (NB):** Mô hình xác suất dựa trên định lý Bayes với giả định các đặc trưng độc lập có điều kiện: `P(y | x) ∝ P(y) × Π P(x_i | y)`. Thuật toán huấn luyện cực nhanh, ít bộ nhớ, nhưng giả định độc lập thường bị vi phạm trong văn bản tự nhiên có cụm từ phủ định và chịu ảnh hưởng khi mất cân bằng lớp.
- **Linear Support Vector Machine (`LinearSVC`):** Tìm siêu phẳng `w · φ(x) + b = 0` tối đa hóa lề phân tách giữa hai lớp bằng cách tối thiểu hóa hàm mục tiêu `(1/2)||w||² + C × Σ max(0, 1 - y_i(w · x_i + b))` (Cortes & Vapnik, 1995), cài đặt tối ưu trên dữ liệu thưa quy mô lớn qua thư viện LIBLINEAR (Fan et al., 2008) trong Scikit-learn (Pedregosa et al., 2011). `LinearSVC` phù hợp đặc biệt với vector TF-IDF chiều cao (`40.000` chiều) nhờ khả năng tổng quát hóa tốt với điều chuẩn L2; nhược điểm là đầu ra `decision_score` không phải xác suất hiệu chuẩn.
- **Decision Threshold và Chiến lược chia tập:** Thay vì cố định ngưỡng `0,0`, ngưỡng quyết định `τ` được tinh chỉnh trên tập `Validation` (tách biệt hoàn toàn khỏi `Train` và `Test` qua phương pháp lấy mẫu phân tầng *Stratified Sampling* và kiểm chứng chéo *Stratified K-fold CV*) nhằm cân bằng Precision và Recall trên dữ liệu mất cân bằng.
- **Các độ đo đánh giá:** Từ `Confusion Matrix` gồm `TP`, `FP`, `TN`, `FN`, ta có: `Accuracy = (TP + TN) / N`, `Precision = TP / (TP + FP)`, `Recall = TP / (TP + FN)`, `F1 = 2 × Precision × Recall / (Precision + Recall)`, `Specificity = TN / (TN + FP)`, và `PR-AUC` (diện tích dưới đường cong Precision theo Recall khi thay đổi ngưỡng). Với dữ liệu mất cân bằng, `F1` lớp thiểu số và `PR-AUC` phản ánh chính xác chất lượng mô hình hơn `Accuracy`.

---

# CHƯƠNG 2. THU THẬP VÀ PHÂN TÍCH DỮ LIỆU (CÂU 1 – 2,0 ĐIỂM)

### 2.1. Nguồn dữ liệu
Nghiên cứu sử dụng hai nhóm dữ liệu tiếng Anh với vai trò tách biệt:
1. **Dữ liệu nghiên cứu chính (Miền thảo luận chính trị):**
   - `Twitter_Data.csv`: Thu thập từ kho dữ liệu công khai cộng đồng (Kaggle Twitter Sentiment Dataset), gồm `162.980` bản ghi, 2 cột `clean_text` (kiểu chuỗi) và `category` (kiểu số nguyên/thực `-1`, `0`, `1`). Nội dung chủ yếu là các tweet tiếng Anh bình luận về chính trị Ấn Độ.
   - `Reddit_Data.csv`: Thu thập từ kho dữ liệu cộng đồng (Kaggle Reddit Sentiment Dataset), gồm `37.249` bản ghi, 2 cột `clean_comment` (chuỗi) và `category` (`-1`, `0`, `1`). Nội dung dài hơn tweet, xoay quanh các chủ đề chính trị – xã hội tương tự.
   - *(Lưu ý về giấy phép: Repository lưu trữ hai tệp CSV thô phục vụ học tập và nghiên cứu học thuật; thông tin giấy phép chi tiết của tác giả gốc trên Kaggle không được đính kèm trực tiếp trong manifest dữ liệu nên không tự suy diễn.)*
2. **Dữ liệu thực nghiệm bổ sung (Miền đời thường – Chuyển miền):**
   - `sentiment140_train.csv`: Bộ dữ liệu Sentiment140 (Go et al., 2009), kiểm tra trực tiếp tệp CSV trong repository ghi nhận `1.523.975` dòng, gồm văn bản tweet tiếng Anh đời thường và cột `sentiment` nhị phân (`0` = Negative, `1` = Positive), gán nhãn tự động theo emoticon (*distant supervision*). Bộ dữ liệu này chỉ dùng trong chuỗi thí nghiệm V4 để kiểm tra khả năng chuyển miền, không thay thế nguồn chính trị gốc.

### 2.2. Quy trình hợp nhất dữ liệu
Quy trình hợp nhất dữ liệu nguồn chính trị được thực hiện bằng thư viện `pandas` theo chuỗi bước:
1. **Đọc dữ liệu và chuẩn hóa cột:** Đọc riêng `Twitter_Data.csv` (đổi `clean_text → text`) và `Reddit_Data.csv` (đổi `clean_comment → text`), gắn cột định danh nguồn `source`, ép kiểu nhãn `category` về số nguyên.
2. **Lọc thiếu và lỗi mã hóa:** Loại bỏ bản ghi có `text` hoặc `category` bị `NaN`, văn bản rỗng sau `strip()`, và văn bản chứa ký tự lỗi mã hóa `\ufffd` (`Twitter_Data.csv` có 4 null text, 7 null label, 7 lỗi `\ufffd`; `Reddit_Data.csv` có 100 null text, 121 dòng rỗng).
3. **Gộp dữ liệu và khử trùng lặp:** Gộp hai bảng thành tập hợp nhất `200.229` dòng thô, sau đó chuẩn hóa văn bản và loại bỏ toàn bộ các bản ghi trùng lặp nội dung (`Reddit_Data.csv` có 350 dòng trùng lặp thô), thu được **196.050 mẫu sạch duy nhất**.

Đối với tập bổ sung `sentiment140_train.csv` (`1.523.975` dòng thô), quy trình làm sạch theo chuẩn `v4` thực hiện khử rỗng/ngắn (`236` dòng), loại nhóm mâu thuẫn nhãn (`8.493` dòng thuộc `4.135` nhóm có cả nhãn 0 và 1), khử trùng lặp nội bộ (`1.082` dòng) và loại hoàn toàn `267` dòng trùng chéo với tập chính trị và tập test chuẩn `sentiment140_test.csv`, còn lại **1.513.897** dòng sạch độc lập.

### 2.3. Quy ước nhãn
Để quy về bài toán phát hiện bình luận tiêu cực, dự án áp dụng ánh xạ nhãn proxy như sau:
- **Từ nguồn Twitter/Reddit (`-1`, `0`, `1`):** Nhãn `-1` (Tiêu cực) → **`1` (Tiêu cực)**; Nhãn `0` (Trung tính) và `1` (Tích cực) → **`0` (Không tiêu cực)**.
- **Từ nguồn Sentiment140 (`0`, `1`):** Nhãn `0` (Negative) → **`1` (Tiêu cực)**; Nhãn `1` (Positive) → **`0` (Không tiêu cực)**.

**Bản chất và sai lệch của nhãn proxy:** Nhãn gốc của Twitter/Reddit được gán tự động qua từ điển/quy tắc trước khi công bố, còn nhãn Sentiment140 dựa trên biểu tượng cảm xúc (`:(`, `:)`). Do không có chuyên gia con người kiểm duyệt lại từng câu, nhãn proxy có thể xuất hiện sai lệch ở các câu mỉa mai, câu chứa từ ngữ thô tục nhưng mang sắc thái đùa cợt, hoặc câu trung tính bị gán nhầm. Vì vậy, tỷ lệ đúng của mô hình thực chất là mức độ khớp với nhãn proxy.

### 2.4. Thống kê mô tả dữ liệu

| Nguồn | Nhãn gốc | Nhãn nhị phân | Số mẫu sạch | Tỷ lệ trong nguồn | Tỷ lệ toàn tập |
|---|---|---|---:|---:|---:|
| `Twitter_Data.csv` | `-1` (Tiêu cực) | `1` (Tiêu cực) | 34.919 | 21,88% | 17,81% |
| `Twitter_Data.csv` | `0` (Trung tính) | `0` (Không tiêu cực) | 53.673 | 33,63% | 27,38% |
| `Twitter_Data.csv` | `1` (Tích cực) | `0` (Không tiêu cực) | 70.990 | 44,49% | 36,21% |
| `Reddit_Data.csv` | `-1` (Tiêu cực) | `1` (Tiêu cực) | 8.227 | 22,56% | 4,20% |
| `Reddit_Data.csv` | `0` (Trung tính) | `0` (Không tiêu cực) | 12.562 | 34,45% | 6,41% |
| `Reddit_Data.csv` | `1` (Tích cực) | `0` (Không tiêu cực) | 15.679 | 42,99% | 8,00% |
| **Tổng cộng** | **-1: 43.146 / 0: 66.235 / 1: 86.669** | **0: 152.904 / 1: 43.146** | **196.050** | **100%** | **100%** |

*Bảng 2.1. Tổng hợp phân bố nhãn gốc và nhãn nhị phân theo nguồn (Nguồn: `01_TRAIN_MODEL/outputs/binary_data_summary.csv`).*

Nhận xét từ Bảng 2.1: Tổng số mẫu sạch là 196.050, trong đó lớp `0` chiếm `77,99%` (152.904 mẫu) và lớp `1` chiếm `22,01%` (43.146 mẫu). Tỷ lệ Tiêu cực trên Twitter (`21,88%`) và Reddit (`22,56%`) khá tương đồng, nhưng Twitter chiếm áp đảo `81,40%` tổng quy mô dữ liệu.

![Hình 2.1. Phân bố nhãn gốc trên dữ liệu nguồn chính trị](../01_TRAIN_MODEL/outputs/binary_original_label_distribution.png)

*Nguồn: `01_TRAIN_MODEL/outputs/binary_original_label_distribution.png`.* Hình 2.1 minh họa nhãn Tích cực (`1`) chiếm tỷ trọng cao nhất (`44,21%`), tiếp theo là Trung tính (`33,79%`) và Tiêu cực (`22,01%`).

![Hình 2.2. Phân bố nhãn nhị phân trên tập dữ liệu sạch](../01_TRAIN_MODEL/outputs/binary_label_distribution.png)

*Nguồn: `01_TRAIN_MODEL/outputs/binary_label_distribution.png`.* Hình 2.2 cho thấy sau khi gộp lớp Trung tính và Tích cực, bài toán có sự mất cân bằng rõ rệt (`3,54 : 1`), đòi hỏi phải dùng `F1` và `PR-AUC` cho lớp `1` thay vì chỉ dùng `Accuracy`.

![Hình 2.3. Phân bố số lượng bình luận theo nguồn Twitter và Reddit](../01_TRAIN_MODEL/outputs/binary_source_distribution.png)

*Nguồn: `01_TRAIN_MODEL/outputs/binary_source_distribution.png`.* Hình 2.3 xác nhận sự chênh lệch quy mô gần 4,4 lần giữa Twitter (`159.582`) và Reddit (`36.468`), là cơ sở để thực hiện chia tập phân tầng theo khóa kết hợp `label__source`.

![Hình 2.4. Phân bố độ dài văn bản theo số từ](../01_TRAIN_MODEL/outputs/binary_text_length_distribution.png)

*Nguồn: `01_TRAIN_MODEL/outputs/binary_text_length_distribution.png` và `binary_descriptive_stats.json`.* Độ dài bình luận có trung bình `22,00` từ, trung vị `18,0` từ, `Q1 = 10,0`, `Q3 = 30,0`, ngắn nhất `1` từ và dài nhất `1.308` từ (đuôi phải dài chủ yếu do các bình luận phân tích sâu trên Reddit).

![Hình 2.5. Top 20 từ xuất hiện nhiều nhất trong tập dữ liệu](../01_TRAIN_MODEL/outputs/binary_top20_terms.png)

*Nguồn: `01_TRAIN_MODEL/outputs/binary_top20_terms.png` và `binary_descriptive_stats.json`.* Các từ có tần suất cao nhất đều gắn chặt với ngữ cảnh chính trị Ấn Độ: `modi` (`157.301` lần), `india` (`33.573`), `bjp` (`19.497`), `people` (`19.225`), `congress` (`14.828`), `narendra` (`11.376`), `govt` (`10.470`), `vote` (`10.298`). Điều này giải thích tại sao mô hình học từ tập này sẽ nhạy với từ vựng chính trị nhưng có nguy cơ suy giảm khi chuyển sang chủ đề đời thường.

| Bước làm sạch `sentiment140_train.csv` | Số dòng bị loại | Số dòng còn lại |
|---|---:|---:|
| Dữ liệu thô ban đầu | — | 1.523.975 |
| Loại khóa chuẩn hóa rỗng và quá ngắn (< 3 ký tự) | 236 (114 + 122) | 1.523.739 |
| Loại nhóm mâu thuẫn nhãn (4.135 nhóm có cả nhãn 0 và 1) | 8.493 | 1.515.246 |
| Loại trùng lặp nội bộ (`keep='first'`) | 1.082 | 1.514.164 |
| Loại bản ghi trùng `T1` (52), `Train+Val` chính trị (208) và `sentiment140_test.csv` (7) | 267 | **1.513.897** |

*Bảng 2.2. Quy trình làm sạch và loại rò rỉ dữ liệu Sentiment140 (Nguồn: `04_BAO_CAO/data_quality_report.md`).*

### 2.5. Kiểm tra tính toàn vẹn và khả năng tái lập
Toàn bộ tệp dữ liệu nguồn và tệp chia đều được tính mã băm SHA-256 và lưu trong `01_TRAIN_MODEL/outputs/binary_manifest.json` và `01_TRAIN_MODEL/manifest.json` (chi tiết hash đầy đủ trình bày tại Phụ lục C). Kiểm toán chéo sau chuẩn hóa `v4` xác nhận **0** câu rỗng, **0** câu `< 3` ký tự, **0** trùng lặp nội bộ và **0** trùng lặp chéo giữa `Train`, `Validation`, `T1` và `T2`, đảm bảo khả năng tái lập thực nghiệm với `random_seed = 42`.

### 2.6. Nhận xét và đánh giá dữ liệu
Tổng hợp các chỉ số cho thấy dữ liệu chính có ba đặc điểm chi phối trực tiếp thiết kế mô hình: (1) **Mất cân bằng lớp** (`22,01%` Tiêu cực) khiến ngưỡng phân loại mặc định `0,0` dễ thiên lệch về lớp đa số; (2) **Thiên lệch chủ đề chính trị** (`modi` xuất hiện hơn 157 nghìn lần) tạo ra rủi ro *domain shift* khi áp dụng ra mạng xã hội nói chung; và (3) **Nhiễu ngôn ngữ mạng** (viết tắt phủ định không có dấu nháy như `dont`, `cant`, `don t`) đòi hỏi bước chuẩn hóa từ phủ định có ngữ cảnh trước khi vector hóa TF-IDF.

---

# CHƯƠNG 3. THIẾT KẾ VÀ XÂY DỰNG MÔ HÌNH HỌC MÁY (CÂU 2 – 3,0 ĐIỂM)

### 3.1. Quy trình tiền xử lý dữ liệu
Dự án triển khai hai phiên bản hàm tiền xử lý bằng Python trên bộ công cụ Pandas/Regular Expressions:
- **Phiên bản `textsense_clean_v3_context` (dùng cho mô hình gốc `E0`):** Chuẩn hóa Unicode `NFKC`, chuyển dấu nháy cong thành `'`, loại tiền tố `RT @user:` và đường dẫn URL, chuyển chữ thường (`casefold`), mở rộng các từ viết tắt phủ định phổ biến (*don't/dont → do not*, *can't/cant → can not*, *wont → will not*, *wasnt → was not*...), xóa dấu câu (`[^\w\s]`), thay `_` bằng khoảng trắng và gộp khoảng trắng thừa.
- **Phiên bản `textsense_clean_v4` (dùng cho chuỗi thí nghiệm `E1–E6`):** Kế thừa toàn bộ `v3`, bổ sung giải mã HTML entities (`html.unescape` cho `&amp;`, `&lt;`, `&gt;`, `&quot;`, `&#39;`) và xử lý viết tắt tách khoảng trắng thường gặp trong `Sentiment140` (*don t → do not*, *i m → i am*, *it s → it is/has* dựa theo ngữ cảnh từ đi sau như *it's been → it has been*, nhưng vẫn giữ nguyên sở hữu cách *Modi s* và động từ *lets*). Kiểm thử trên 30 câu đại diện xác nhận tính lũy đẳng `100%` (`normalize_text(normalize_text(x)) == normalize_text(x)`).

*(Ghi chú phân biệt: Dự án không thực hiện lemmatization hay stemming bằng từ điển bên ngoài để tránh làm biến dạng từ khóa chính trị và cụm phủ định; bước này chỉ giữ ở mức lý thuyết tham khảo.)*

**Ví dụ minh họa trước và sau tiền xử lý (`v4`):**
- Trước: `RT @user123: Terrible speech! Don't trust them &amp; check https://t.co/abc123`
- Sau: `terrible speech do not trust them check`

### 3.2. Xây dựng tập dữ liệu

| Tập dữ liệu | Mục đích sử dụng | Số dòng | Nhãn 0 (Không TC) | Nhãn 1 (Tiêu cực) | Tỷ lệ lớp 1 |
|---|---|---:|---:|---:|---:|
| `political_train.csv` | Huấn luyện mô hình & 5-fold CV | 133.314 | 103.974 | 29.340 | 22,01% |
| `political_val.csv` | Chọn siêu tham số & ngưỡng quyết định | 23.526 | 18.349 | 5.177 | 22,01% |
| `political_test_T1.csv` (`T1`) | Kiểm thử độc lập miền chính trị (1 lần) | 39.210 | 30.581 | 8.629 | 22,01% |
| `s140_train_400k.csv` | Huấn luyện bổ sung Sentiment140 (`E2–E5`) | 400.000 | 200.000 | 200.000 | 50,00% |
| `s140_val_60k.csv` | Theo dõi hiệu suất Validation đời thường | 60.000 | 30.000 | 30.000 | 50,00% |
| `s140_test_T2_60k.csv` (`T2`) | Đánh giá bổ sung ngoài miền (1 lần) | 60.000 | 30.000 | 30.000 | 50,00% |
| `s140_train_e6_50k` / `120k` | Tập con lồng nhau cho đường học `E6` | 50.000 / 120.000 | 25.000 / 60.000 | 25.000 / 60.000 | 50,00% |

*Bảng 3.2. Phân bố các tập dữ liệu chính thức (Nguồn: `01_TRAIN_MODEL/manifest.json` và `04_BAO_CAO/phase3_data_split_report.md`).*

Tập dữ liệu chính trị `196.050` mẫu được chia theo tỷ lệ **68% / 12% / 20%** với `StratifiedShuffleSplit` (`seed = 42`) theo biến phân tầng `label__source` để giữ nguyên tỷ lệ nhãn và nguồn giữa `Train`, `Validation` và `T1`. Việc tách riêng `T1` (chính trị) và `T2` (Sentiment140) giúp đánh giá rõ ràng hiệu năng trong miền mục tiêu mà không bị nhiễu bởi phân bố cân bằng nhân tạo của `T2`.

### 3.3. Chống rò rỉ dữ liệu
Dự án áp dụng 5 nguyên tắc chống rò rỉ nghiêm ngặt: (1) Khử trùng lặp văn bản sau chuẩn hóa trước khi chia tập; (2) Chỉ `fit` bộ vector hóa `TfidfVectorizer` trên tập `Train` (tuyệt đối không fit trên toàn bộ dữ liệu hay tập `Test`); (3) Chỉ tinh chỉnh tham số `C`, trọng số và ngưỡng quyết định trên `Train CV` và `Validation`; (4) Khóa danh sách artifact và mã băm SHA-256 tại **Freeze Gate** (`experiments/freeze_manifest.json`) trước khi mở `T1`/`T2`; (5) Chỉ đánh giá trên `T1`/`T2` đúng một lần ở Giai đoạn 5 và không huấn luyện lại sau khi xem kết quả Test.

### 3.4. Biểu diễn văn bản bằng TF-IDF
Mô hình sử dụng `TfidfVectorizer` với tham số: `lowercase=True`, `ngram_range=(1, 2)`, `min_df=2`, `max_features=40000`, `sublinear_tf=True`, `dtype=float32`. Việc kết hợp unigram và bigram `(1, 2)` cho phép mô hình nắm bắt các cụm phủ định như `not good`, `not happy`, `not bad`; `min_df=2` loại bỏ từ nhiễu chỉ xuất hiện 1 lần; `max_features=40000` và kiểu `float32` giúp kiểm soát dung lượng bộ nhớ và đạt tốc độ suy luận ~1,11 giây cho 39.210 câu trên CPU.

### 3.5. Xây dựng mô hình
Notebook huấn luyện gốc (`TextSense_Notebook_SQLServer_Hoan_Thien_v3.ipynb`) xây dựng và đối chiếu các mô hình thực tế sau trên cùng bộ chia tập:
1. **Majority (all 0):** Mốc cơ sở dự đoán toàn bộ là lớp đa số `0`.
2. **VADER (lexicon):** Mốc dựa trên từ điển cảm xúc không học tham số, chọn ngưỡng `-compound = 0,0` trên Validation.
3. **`MultinomialNB` + TF-IDF:** Cấu hình `alpha = 0,5`, chọn ngưỡng `0,281996` theo PR-AUC trên Validation.
4. **`LogisticRegression` + TF-IDF:** Cấu hình `C = 1,0`, chọn ngưỡng `0,295805` trên Validation.
5. **`LinearSVC` + TF-IDF (mô hình chính):** Cấu hình `C = 1,0`, `class_weight=None`, `max_iter=3000`, `random_state=42`, chọn ngưỡng `-0,192201` trên Validation.
6. **`LinearSVC` (`class_weight='balanced'`):** Cấu hình đối chứng kiểm tra cân bằng trọng số lớp.

*(Lưu ý: Dự án không thực nghiệm Random Forest hay mô hình cây quyết định trên ma trận TF-IDF 40.000 chiều nên không đưa vào bảng so sánh.)*

### 3.6. Tiêu chí đánh giá và xử lý mất cân bằng
Do lớp Tiêu cực chỉ chiếm `22,01%`, mô hình `Majority` dù không phát hiện được bất kỳ bình luận tiêu cực nào (`Recall = 0`, `F1 = 0`) vẫn đạt `Accuracy = 77,99%`. Vì vậy, dự án dùng **F1-score lớp 1** và **PR-AUC lớp 1** làm tiêu chí ưu tiên hàng đầu.

| Thiết lập xử lý mất cân bằng | Accuracy | Precision (1) | Recall (1) | F1 (1) | PR-AUC | Confusion Matrix `[TN, FP; FN, TP]` |
|---|---:|---:|---:|---:|---:|---|
| `LinearSVC` mặc định + ngưỡng Validation | **0,9444** | **0,8628** | 0,8887 | **0,8756** | **0,9336** | `[29.362, 1.219; 960, 7.669]` |
| `LinearSVC(class_weight='balanced')` | 0,9403 | 0,8402 | **0,8998** | 0,8689 | 0,9272 | `[29.104, 1.477; 865, 7.764]` |

*Bảng 3.3. So sánh biện pháp xử lý mất cân bằng trên tập T1 (Nguồn: `01_TRAIN_MODEL/outputs/binary_class_weight_experiment.csv`).*

Bảng 3.3 chứng minh việc bật `class_weight='balanced'` làm tăng nhẹ `Recall` (`+0,0111`) nhưng làm tăng `258` ca báo giả (`FP`), khiến `F1` giảm `-0,0067` và `PR-AUC` giảm `-0,0064`. Do đó, phương án giữ `class_weight=None` kết hợp dịch ngưỡng quyết định trên Validation được lựa chọn thay cho resampling hay cân bằng trọng số.

### 3.7. Sơ đồ pipeline tổng thể

![Hình 3.1. Sơ đồ pipeline huấn luyện, tối ưu và kiểm thử chống rò rỉ TextSense V4](../04_BAO_CAO/figures/fig_pipeline_architecture.png)

*Nguồn: Tổng hợp từ quy trình thực tế `01_TRAIN_MODEL/scripts/` và `04_BAO_CAO/phase4_experiment_design.md`.* Hình 3.1 thể hiện luồng khép kín từ thu thập, chuẩn hóa, chia tập chống rò rỉ, huấn luyện TF-IDF + LinearSVC chỉ trên Train, tinh chỉnh ngưỡng trên Validation, khóa Freeze Gate đến đánh giá một lần trên T1/T2 và đóng gói triển khai.

---

# CHƯƠNG 4. THỰC NGHIỆM, SO SÁNH VÀ TỐI ƯU MÔ HÌNH (CÂU 3 – 3,0 ĐIỂM)

### 4.1. Thiết kế thực nghiệm
Toàn bộ thực nghiệm V4 chạy trên môi trường Python `3.14.8` với `scikit-learn 1.9.1`, `pandas 3.1.1`, `numpy 2.5.5`, `scipy 1.18.1`, `joblib 1.6.0` và `random_seed = 42`. Chuỗi thực nghiệm `E0–E6` (14 cấu hình) được thiết kế theo nguyên tắc cô lập từng biến:
- **`E0-Train` & `E0-Artifact`:** Mốc lịch sử V3 trên `v3_context` (`E0-Train` fit trên `Train` `133.314`, `E0-Artifact` fit lại cùng siêu tham số trên `Train + Val` `156.840` sau khi chốt tham số).
- **`E1a` & `E1b`:** Đo tác động riêng của tiền xử lý `v4` (`C = 1,0`) và tinh chỉnh `C = 0,5`.
- **`E2` & `E2w`:** Bổ sung `400.000` mẫu `Sentiment140` không trọng số (`E2`) và có trọng số nguồn chuẩn hóa `r = w_s140 / w_pol = 0,15` (`E2w`, tương ứng tỷ trọng tổng trọng số `68,96%` chính trị và `31,04%` Sentiment140).
- **`E3`, `E4a`, `E4b`:** Thử nghiệm đặc trưng phủ định `not_` (`window = 3`, `E3`), `char_wb (2,5)` (`E4a`) và kết hợp `Word + Char` (`E4b`) trên nền `E2w`.
- **`E5a` & `E5b`:** Thử nghiệm `class_weight` theo `F1` và đổi mục tiêu chọn ngưỡng sang `F2` (`E5b`).
- **`E6-50k`, `E6-120k`, `E6-400k`:** Khảo sát đường học theo quy mô dữ liệu Sentiment140 lồng nhau (khóa `C = 0,5` và ngưỡng `-0,2379` từ `E2`).

### 4.2. So sánh các mô hình

| Mô hình | Val Acc | Val P (1) | Val R (1) | Val F1 (1) | Val PR-AUC | Test Acc | Test P (1) | Test R (1) | Test F1 (1) | Test PR-AUC |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `Majority (all 0)` | 0,7799 | 0,0000 | 0,0000 | 0,0000 | 0,2201 | 0,7799 | 0,0000 | 0,0000 | 0,0000 | 0,2201 |
| `VADER (lexicon)` | 0,7342 | 0,4282 | 0,6208 | 0,5069 | 0,4340 | 0,7340 | 0,4278 | 0,6184 | 0,5057 | 0,4345 |
| `MultinomialNB + TF-IDF` | 0,8503 | 0,6467 | 0,7052 | 0,6747 | 0,7312 | 0,8485 | 0,6440 | 0,6965 | 0,6692 | 0,7291 |
| `LogisticRegression + TF-IDF` | 0,9269 | 0,8087 | 0,8746 | 0,8404 | 0,8979 | 0,9253 | 0,8064 | 0,8692 | 0,8366 | 0,8929 |
| `LinearSVC (cw='balanced')` | 0,9415 | 0,8444 | **0,9001** | 0,8714 | 0,9312 | 0,9403 | 0,8402 | **0,8998** | 0,8689 | 0,9272 |
| **`LinearSVC (E0-Train)`** | **0,9461** | **0,8676** | 0,8911 | **0,8792** | **0,9372** | **0,9444** | **0,8628** | 0,8887 | **0,8756** | **0,9336** |

*Bảng 4.1. So sánh hiệu suất 6 cấu hình trên Validation (23.526) và Test T1 (39.210) (Nguồn: `01_TRAIN_MODEL/outputs/binary_model_comparison.csv`).*

![Hình 4.1. So sánh các mô hình phân loại trên tập kiểm thử T1](../01_TRAIN_MODEL/outputs/binary_model_comparison.png)

*Nguồn: `01_TRAIN_MODEL/outputs/binary_model_comparison.png`.* Bảng 4.1 và Hình 4.1 cho thấy `LinearSVC` vượt `MultinomialNB` tới `+0,2064` F1 (`0,8756` so với `0,6692`) và vượt `LogisticRegression` `+0,0390` F1 trên Test `T1`. Nguyên nhân là trong không gian TF-IDF 40.000 chiều rất thưa, giả định độc lập có điều kiện của `MultinomialNB` bị phá vỡ bởi các cụm phủ định, trong khi `LinearSVC` tối ưu lề phân tách tuyến tính kết hợp điều chuẩn L2 hiệu quả hơn với tập đặc trưng thưa chiều cao.

### 4.3. Tối ưu tham số

| Tham số `C` | Mean CV PR-AUC (5-fold) | Std CV PR-AUC | Xếp hạng |
|---:|---:|---:|---:|
| **1,0** | **0,9251** | **0,0031** | **1** |
| 2,0 | 0,9237 | 0,0027 | 2 |
| 0,5 | 0,9213 | 0,0036 | 3 |
| 5,0 | 0,9155 | 0,0022 | 4 |

*Bảng 4.2. Kết quả Stratified 5-fold Cross-Validation cho tham số C (Nguồn: `01_TRAIN_MODEL/outputs/binary_cv_results.csv`).*

Từ Bảng 4.2, `C = 1,0` đạt `Mean PR-AUC = 0,9251 ± 0,0031` cao nhất trên `Train` và ổn định qua 5 fold (`C = 5,0` giảm xuống `0,9155` do dấu hiệu quá khớp). Sau khi giữ `C = 1,0`, ngưỡng quyết định trên `decision_function` được quét trên tập Validation (`23.526` mẫu) để tối đa hóa F1 lớp 1, thu được **`threshold = -0,19220128657328076`** (dịch từ `0,0` sang vùng âm nhằm bù đắp tỷ lệ lớp thiểu số `22,01%`, giúp tăng Recall mà vẫn giữ Precision ở mức `86,28%–87,05%`).

### 4.4. Đánh giá trên tập kiểm thử độc lập (`T1` và `T2`)

| Mô hình | T1 Acc | T1 Macro F1 | T1 P(1) | T1 R(1) | T1 F1(1) | T1 PR-AUC | T2 Acc | T2 F1(1) | T2 PR-AUC |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`E0-Artifact`** *(Train+Val)* | **0,9476** | **0,9245** | **0,8705** | 0,8951 | **0,8826** | **0,9380** | 0,6062 | 0,4497 | 0,6858 |
| `E0-Train` *(Train)* | 0,9444 | 0,9199 | 0,8628 | 0,8887 | 0,8756 | 0,9336 | 0,6051 | 0,4488 | 0,6856 |
| `E1a` *(v4, C=1.0)* | 0,9444 | 0,9199 | 0,8628 | 0,8887 | 0,8756 | 0,9336 | 0,6056 | 0,4501 | 0,6880 |
| `E1b` *(v4, C=0.5)* | 0,9439 | 0,9194 | 0,8581 | 0,8925 | 0,8750 | 0,9300 | 0,6063 | 0,4518 | 0,6880 |
| `E2` *(+400k S140)* | 0,8494 | 0,7915 | 0,6371 | 0,7331 | 0,6818 | 0,7469 | **0,7939** | **0,8087** | **0,8763** |
| `E2w` *(r=0.15)* | 0,9090 | 0,8697 | 0,7799 | 0,8171 | 0,7981 | 0,8691 | 0,7759 | 0,7836 | 0,8413 |
| **`E3`** *(E2w + not_)* | 0,9100 | 0,8711 | 0,7820 | 0,8196 | 0,8004 | 0,8726 | 0,7783 | 0,7859 | 0,8444 |
| `E4a` *(char_wb 2-5)* | 0,8932 | 0,8471 | 0,7455 | 0,7818 | 0,7632 | 0,8338 | 0,7564 | 0,7681 | 0,8200 |
| `E4b` *(Word+Char)* | 0,9092 | 0,8695 | 0,7833 | 0,8123 | 0,7975 | 0,8704 | 0,7818 | 0,7889 | 0,8485 |
| `E5a` *(cw=None)* | 0,9100 | 0,8711 | 0,7820 | 0,8196 | 0,8004 | 0,8726 | 0,7783 | 0,7859 | 0,8444 |
| `E5b` *(ngưỡng F2)* | 0,8818 | 0,8458 | 0,6718 | **0,9051** | 0,7712 | 0,8726 | 0,7591 | 0,7858 | 0,8444 |
| `E6-50k` *(khóa E2)* | 0,9090 | 0,8716 | 0,7685 | 0,8391 | 0,8023 | 0,8725 | 0,7490 | 0,7619 | 0,8180 |
| `E6-120k` *(khóa E2)* | 0,8869 | 0,8418 | 0,7177 | 0,8015 | 0,7573 | 0,8289 | 0,7707 | 0,7853 | 0,8481 |
| `E6-400k` *(khóa E2)* | 0,8494 | 0,7915 | 0,6371 | 0,7331 | 0,6818 | 0,7469 | **0,7939** | **0,8087** | **0,8763** |

*Bảng 4.3. Kết quả đánh giá toàn bộ 14 mô hình trên tập kiểm thử độc lập T1 (39.210) và T2 (60.000) (Nguồn: `t1_metrics_all_models.csv`, `t2_metrics_all_models.csv`).*

![Hình 4.2. Đường cong Precision-Recall trên tập kiểm thử T1](../01_TRAIN_MODEL/outputs/binary_pr_curve.png)

![Hình 4.3. Ma trận nhầm lẫn của LinearSVC trên tập kiểm thử T1](../01_TRAIN_MODEL/outputs/binary_confusion_matrix.png)

*Nguồn: `01_TRAIN_MODEL/outputs/binary_pr_curve.png` và `binary_confusion_matrix.png`.* Trên `T1`, `E0-Artifact` đạt `F1 = 0,8826` (`95% CI [0,8774; 0,8878]`), `PR-AUC = 0,9380` (`95% CI [0,9336; 0,9423]`) với `TN = 29.432`, `FP = 1.149`, `FN = 905`, `TP = 7.724` (`0` dòng bị bỏ qua).

| Cặp so sánh trên `T1` | Chênh lệch F1 (95% CI) | `p_Holm` (McNemar) | Kết luận thống kê |
|---|---|---:|---|
| `E1a vs E0-Train` | 0,0000 ([0,0000; 0,0000]) | 1,0000 | Đầu vào chính trị v3 và v4 cho kết quả tương đương |
| `E2 vs E1b` | -0,1933 ([-0,2011; -0,1862]) | < 10⁻¹⁰⁰ | Bổ sung 400k S140 đều làm giảm mạnh F1 trên `T1` |
| `E2w vs E2` | +0,1164 ([+0,1105; +0,1223]) | < 10⁻¹⁰⁰ | Trọng số nguồn `r=0,15` khôi phục mạnh F1 trên `T1` |
| `E3 vs E2w` | +0,0023 ([-0,0007; +0,0052]) | 0,7528 | `not_` tăng nhẹ PR-AUC nhưng F1 chưa đạt ý nghĩa thống kê |
| `E3 vs E0-Artifact` | -0,0822 ([-0,0883; -0,0766]) | < 10⁻¹⁰⁰ | `E3` vẫn thấp hơn đáng kể `E0-Artifact` trên `T1` |

*Bảng 4.4. 5 cặp so sánh chính trích từ 16 cặp kiểm định Paired Bootstrap và McNemar + Holm-Bonferroni trên T1 (Nguồn: `paired_bootstrap_t1.csv`, `mcnemar_t1.csv`).*

![Hình 4.4. So sánh F1-score trên T1 và T2 của 14 mô hình E0–E6](../04_BAO_CAO/figures/fig3_t1_vs_t2_14models.png)

![Hình 4.5. Đường cong đánh đổi liên miền E6 theo quy mô Sentiment140](../04_BAO_CAO/figures/fig4_e6_learning_curve.png)

*Nguồn: `04_BAO_CAO/figures/fig3_t1_vs_t2_14models.png` và `fig4_e6_learning_curve.png`.* Hình 4.4 và 4.5 minh họa rõ hiện tượng **đánh đổi liên miền**: khi tăng quy mô Sentiment140 (`0k → 50k → 120k → 400k`), `F1` trên `T2` tăng từ `0,4518` lên `0,8087`, nhưng `F1` trên miền chính trị `T1` giảm đơn điệu (`0,8750 → 0,8023 → 0,7573 → 0,6818`). Do đó, trong phạm vi miền chính trị `T1` (Giai đoạn 7), `E0-Artifact` là mô hình tốt nhất; còn đối với mục tiêu đa miền mạng xã hội (`T1` + `T2`), `E3` đạt mức cân bằng cao nhất (`0,8004` và `0,7859`).

### 4.5. Phân tích lỗi
Kiểm tra trực tiếp 20 mẫu lỗi nặng nhất trong `01_TRAIN_MODEL/outputs/binary_error_20_samples.csv` (lệch ngưỡng lớn nhất) cho thấy 3 nhóm lỗi chính:

| Nhóm lỗi | Ví dụ thực tế (rút gọn) | Nhãn gốc → Dự đoán | `decision_score` | Nguyên nhân |
|---|---|---|---|---|
| **Phủ định / Đảo nghĩa** | `"...thats why modi not great"` (Twitter) | `1` → `0` (FN) | -2,8018 | Từ khóa tích cực `great` kéo điểm về âm |
| **Phủ định / Đảo nghĩa** | `"expected prediction did not fail modi..."` (Twitter) | `0` → `1` (FP) | +2,3774 | Từ khóa tiêu cực `fail` áp đảo cụm `not fail` |
| **Quá ngắn / Thiếu ngữ cảnh** | `"lmao hysterical"` (Reddit) | `1` → `0` (FN) | -5,4237 | Câu 2 từ không mang tín hiệu tiêu cực rõ |
| **Nhãn gốc đáng ngờ / Mơ hồ** | `"the fuck this... more pleasant than this shit"` (Reddit) | `0` → `1` (FP) | +2,4729 | Từ tục bị gán nhãn gốc `1` (Không tiêu cực) |

*Bảng 4.5. Tổng hợp nhóm lỗi tiêu biểu từ tệp phân tích lỗi (Nguồn: `01_TRAIN_MODEL/outputs/binary_error_20_samples.csv`).*

Hướng cải thiện trực tiếp là bổ sung đặc trưng phủ định phạm vi rộng (`E3` đã bổ sung `not_`, giúp sửa các cặp như `not good` từ `+1,40` ở `E3`), hoặc sử dụng mô hình ngữ cảnh Transformer để hiểu phạm vi phủ định và mỉa mai.

### 4.6. Phân tích đặc trưng

| Top 5 đặc trưng lớp 1 (Tiêu cực) | Hệ số | Top 5 đặc trưng lớp 0 (Không tiêu cực) | Hệ số |
|---|---:|---|---:|
| `hate` | +12,7657 | `best` | -11,2298 |
| `stupid` | +10,5398 | `good` | -10,7004 |
| `bad` | +10,4442 | `great` | -9,9258 |
| `worst` | +9,9592 | `more` | -9,3666 |
| `not good` | +9,5295 | `win` | -8,6842 |

*Bảng 4.6. Top 5 đặc trưng TF-IDF có hệ số lớn nhất của LinearSVC (Nguồn: `01_TRAIN_MODEL/outputs/binary_feature_importance.csv`).*

Các trọng số phản ánh tương quan thống kê trực quan giữa từ vựng và nhãn proxy (các từ chỉ trích mạnh như `hate`, `stupid`, `bad`, `worst`, `not good` đẩy điểm lên lớp 1; `best`, `good`, `great`, `not bad` kéo điểm về lớp 0). Tuy nhiên, trọng số tuyến tính chỉ mang ý nghĩa **tương quan thống kê**, không phải quan hệ nhân quả và không phản ánh ngữ cảnh phủ định dài.

### 4.7. Kiểm thử với văn bản mới
Kiểm thử trực tiếp trên các văn bản mới tự tạo (không thuộc Train/Val/T1/T2) qua pipeline suy luận của `03_GIAO_DIEN/serve_textsense.py` (chạy cấu hình `E3` hiện hành với `threshold = -0,191646`) cho kết quả:

| Tình huống | Văn bản đầu vào | Kết quả thực tế | `decision_score` | Ghi chú |
|---|---|---|---:|---|
| Câu phủ định | `"This service is not good at all."` | `1` (Tiêu cực) | +1,4047 | Nhận diện đúng `not good` |
| Câu tích cực | `"Great product, really love it!"` | `0` (Không TC) | -2,3698 | Nhận diện đúng |
| Hỗn hợp 2 vế | `"Good interface design, but the processing speed is awful."` | `1` (Tiêu cực) | -0,0476 | Quy tắc OR tách mệnh đề bắt được vế tiêu cực |
| Văn bản tiếng Việt | `"Giao diện đẹp nhưng quá chậm."` | Từ chối HTTP 422 | — | Cảnh báo ngoài phạm vi tiếng Anh |

*Bảng 4.7. Kết quả kiểm thử trực tiếp trên văn bản mới (Nguồn: thực thi trực tiếp `serve_textsense.infer_comment` với `E3`).*

*(Lưu ý: Bộ dữ liệu `real_world_eval_tweets.csv` không được đọc, phân tích hoặc sử dụng theo đúng quy định của đồ án.)*

### 4.8. Thảo luận kết quả và hạn chế
Tổng hợp Chương 4 cho thấy mô hình tuyến tính `TF-IDF + LinearSVC` đạt hiệu năng cao và tốc độ nhanh trên miền chính trị khi có cùng phân bố nhãn proxy (`E0-Artifact` đạt `T1 F1 = 0,8826`), nhưng gặp hạn chế rõ rệt ở ba điểm: (1) **Nhãn proxy** chứa nhiễu ở các câu mỉa mai hoặc chứa từ tục; (2) **Lệch miền dữ liệu (*domain shift*)** làm `E0-Artifact` giảm xuống `0,4497` trên `T2`, trong khi `E3` cân bằng đa miền đạt `0,8004` (`T1`) và `0,7859` (`T2`); (3) **Giới hạn ngôn ngữ** chỉ hỗ trợ tiếng Anh.

---

# CHƯƠNG 5. XÂY DỰNG VÀ THIẾT KẾ ỨNG DỤNG TEXTSENSE (CÂU 4 – 2,0 ĐIỂM)

### 5.1. Phân tích yêu cầu hệ thống
- **Yêu cầu chức năng:** Phân tích bình luận đơn lẻ (kèm tách mệnh đề đối lập), tải lên và phân tích hàng loạt tệp CSV/XLSX (tối đa `20 MB` trên giao diện / `100 MB` cấu hình backend), hiển thị dashboard thống kê trực quan, xem lịch sử phân tích, gửi báo cáo kết quả sai và xuất tệp kết quả CSV/XLSX.
- **Yêu cầu phi chức năng:** Tốc độ phản hồi dưới `100 ms` cho mỗi yêu cầu đơn trên CPU; tách biệt luồng suy luận với luồng ghi cơ sở dữ liệu (đảm bảo vẫn trả kết quả phân tích khi SQL Server gián đoạn); bảo vệ phiên đăng nhập và kiểm tra đầu vào rỗng/quá dài (`> 2.000` ký tự)/tiếng Việt.

### 5.2. Kiến trúc hệ thống

![Hình 5.1. Kiến trúc ứng dụng 3 tầng và luồng xử lý hệ thống TextSense](../04_BAO_CAO/figures/fig_system_architecture.png)

*Nguồn: Tổng hợp từ mã nguồn `03_GIAO_DIEN/{serve_textsense.py, predict.py, database.py, web/}` và `02_SQL_SERVER/textsense.sql`.*

Hệ thống tổ chức theo mô hình 3 tầng chạy cục bộ trên `Python ThreadingHTTPServer` (`127.0.0.1:8502`, không sử dụng SQLite hay Node.js):
- **Tầng giao diện (`03_GIAO_DIEN/web/`):** HTML/CSS/Vanilla JS (`index.html`, `app.js`, `styles.css`) gửi yêu cầu JSON hoặc multipart/form-data tới API.
- **Tầng Backend & Suy luận (`serve_textsense.py` → `predict.py`):** Tiếp nhận request tại `/api/analyze` (có áp dụng quy tắc OR khi tách mệnh đề) hoặc `/api/batch` (gọi `predict()` trên toàn văn bản).
- **Ghi nhận minh bạch về model trong mã nguồn:** Trong quá trình đóng băng Giai đoạn 7, mô hình chính thức cho `T1` là `E0-Artifact` (`01_TRAIN_MODEL/outputs/binary_linear_svm.joblib`). Sau đó, nhằm phù hợp hơn với bài toán bình luận mạng xã hội đa miền trên giao diện demo, `serve_textsense.py` và `web/index.html` đã được cập nhật trỏ sang **`01_TRAIN_MODEL/experiments/E3/model.joblib`** (`E3`, sử dụng `textsense_clean_v4` + đặc trưng `not_`).

### 5.3. Thiết kế cơ sở dữ liệu
Hệ quản trị cơ sở dữ liệu thực tế là **Microsoft SQL Server (`TextSenseDB`)**, kết nối qua `pyodbc` bằng Windows Authentication (`03_GIAO_DIEN/database.py`, `02_SQL_SERVER/textsense.sql`), không sử dụng SQLite.

| Bảng trong `TextSenseDB` | Số cột | Số dòng hiện có | Trạng thái schema (8D-1) | Vai trò chính |
|---|---:|---:|---|---|
| `dbo.Tweets` | 6 | 196.050 | `PASS` | Lưu tập dữ liệu gốc và nhãn |
| `dbo.TweetTokens` | 3 | 3.780.313 | `PASS` | Lưu từ vựng tách token phục vụ thống kê |
| `dbo.TrainingRuns` | 20 | 7 | `PASS` | Nhật ký các lần huấn luyện |
| `dbo.PredictionBatches` | 8 | 44 | `PASS` | Thông tin các lô phân tích |
| `dbo.Predictions` | 7 | 624.403 | `PASS` | Chi tiết kết quả từng bình luận |
| `dbo.UserFeedback` | 15 | 3 | `PASS` | Báo cáo kết quả sai của người dùng |
| `dbo.Users` | 8 | 1 | `PASS` | Tài khoản người dùng đăng nhập |

*Bảng 5.1. Kết quả kiểm tra schema SQL Server ở chế độ chỉ đọc (Nguồn: `sql_readonly_report.md`, 4 khóa ngoại, 0 thao tác ghi).*

### 5.4. Thiết kế giao diện
Giao diện web (`03_GIAO_DIEN/web/index.html`) cung cấp đầy đủ các khu vực: thanh điều hướng, khung nhập văn bản đơn và nút thử mẫu, khung kết quả hiển thị nhãn cùng `Điểm quyết định` (đã đổi tên từ `Điểm tin cậy` để tránh hiểu nhầm là xác suất hiệu chuẩn), khu vực tải tệp CSV/XLSX và bảng thống kê lô, lịch sử phân tích, báo cáo sai và phần thông tin mô hình.

**Trạng thái bằng chứng ảnh chụp giao diện thực tế:** Trong quá trình kiểm thử tự động trong môi trường sandbox (Giai đoạn 8D-2 và bước chụp ảnh trình duyệt headless), trình duyệt Chrome/Edge không khởi tạo được phiên DevTools (`DevToolsActivePort` ENOENT / timeout), do đó **ảnh chụp màn hình trình duyệt sống hiện là `NOT AVAILABLE` (`NOT EXECUTED`)**. Tuân thủ nguyên tắc trung thực, báo cáo không chèn ảnh tự vẽ thay thế cho ảnh chụp sản phẩm đang chạy. (Người dùng có thể mở trực tiếp `http://127.0.0.1:8502/` trên trình duyệt cá nhân sau khi chạy server để chụp bổ sung trước khi in nộp.)

### 5.5. Quy trình sử dụng ứng dụng
1. Mở terminal tại thư mục gốc `TextSense`, chạy `.\.venv-1\Scripts\python.exe .\03_GIAO_DIEN\serve_textsense.py`.
2. Mở trình duyệt tại `http://127.0.0.1:8502/`.
3. Nhập bình luận tiếng Anh vào ô phân tích đơn (hoặc chọn tệp `.csv`/`.xlsx` ở mục phân tích hàng loạt), nhấn nút phân tích để xem nhãn, điểm quyết định, biểu đồ thống kê và tải về tệp kết quả CSV/XLSX.

### 5.6. Kiểm thử ứng dụng

| Mã | Chức năng / Hạng mục | Dữ liệu đầu vào / Phạm vi | Kết quả mong đợi | Kết quả thực tế | Trạng thái |
|---|---|---|---|---|---|
| `KT-01` | Môi trường & Artifact (8A) | `.venv-1` Python 3.14.8, SHA-256 | Khớp checksum, đủ thư viện | Khớp 100%; `pytest` chưa cài | `PASS WITH WARNINGS` |
| `KT-02` | Pipeline suy luận (8B) | 136 ca A–E, batch 600 dòng | Không crash, khớp giữa hàm | 136/136 chạy ổn; 6/136 khác nhãn đơn vs batch do quy tắc OR | `PASS WITH WARNINGS` |
| `KT-03` | HTTP API & Concurrency (8C) | 51 ca API, 5/10/20 luồng | Trả đúng mã HTTP, 100% concurrency | 49/51 pass (`422` cho body rỗng); concurrency 100% | `PASS WITH WARNINGS` |
| `KT-04` | SQL Server chỉ đọc (8D-1) | 7 bảng `TextSenseDB` | Đọc thành công, khớp schema | 7/7 bảng khớp; chưa test luồng ghi DB thật | `PASS WITH WARNINGS` |
| `KT-05` | Bộ test tự động sau cập nhật `E3` | `test_web_sentiment.py`, `test_negation_e3.py` | Toàn bộ assertion đạt | `ALL TESTS PASSED!` & `30/30 E3` đạt | `PASS` |
| `KT-06` | Giao diện Chrome DOM trực quan (8D-2) | `1366×768`, `1920×1080`, `390×844` | Hiển thị đúng, không tràn layout | Lỗi `DevToolsActivePort` trong sandbox | `NOT TESTED` (`NOT EXECUTED`) |

*Bảng 5.2. Tổng hợp kết quả kiểm thử ứng dụng TextSense (Nguồn: `04_BAO_CAO/final_system_test_report.md` và nhật ký chạy `03_GIAO_DIEN/tests/`).*

| Mã lỗi | Mức độ | Trạng thái | Nội dung |
|---|---|---|---|
| `DEF-8B-01` | Medium | `OPEN` | Khác biệt nhãn giữa `/api/analyze` (quy tắc OR tách mệnh đề) và `/api/batch` (`predict`) |
| `DEF-8B-02` | Low | `OPEN` | Chưa thống nhất kiểm tra giới hạn 2.000 ký tự (`raw` vs `normalized`) |
| `DEF-8B-03` | Low | `OPEN` | Hạn chế của mô hình tuyến tính với câu phủ định/mỉa mai phức tạp |
| `DEF-8B-04` | Low | `OPEN` | Tiền xử lý `v3` cũ chưa giải mã HTML entities (đã khắc phục ở `E3` dùng `v4`) |
| `DEF-8C-01` | Medium | `FIXED` | Đã đồng bộ `/api/model-info` và `index.html` khớp mô hình đang chạy (`E3`) |
| `DEF-8C-02` | Low | `OPEN` | Body rỗng tại `/api/analyze` trả HTTP 422 thay vì 400 |
| `DEF-8D-01` | Medium | `FIXED` | Đã đổi nhãn `Điểm tin cậy` thành `Điểm quyết định` trên giao diện (`app.js`) |

*Bảng 5.3. Danh sách lỗi hệ thống và trạng thái xử lý (Nguồn: `defect_register_consolidated.md` và cập nhật `03_GIAO_DIEN/`).*

### 5.7. Đánh giá ứng dụng
Ứng dụng TextSense đáp ứng đầy đủ các chức năng phân tích đơn, hàng loạt CSV/XLSX, thống kê và xuất dữ liệu với tốc độ suy luận nhanh trên CPU và tính toàn vẹn schema SQL Server `7/7` bảng. Tuy nhiên, mức độ nghiệm thu tổng thể chỉ đạt **`PASS WITH WARNINGS`** do vẫn còn khác biệt quy tắc OR giữa đơn và lô (`DEF-8B-01`), chưa kiểm thử ghi trực tiếp trên SQL Server và chưa hoàn tất kiểm thử giao diện trực quan trên trình duyệt thật.

---

# CHƯƠNG 6. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN

### 6.1. Kết luận
Đối chiếu với các mục tiêu đặt ra ở Chương 1, đồ án TextSense V4 đã đạt được những kết quả định lượng sau:
1. **Dữ liệu và tiền xử lý:** Làm sạch và hợp nhất `196.050` mẫu chính trị (`22,01%` Tiêu cực) và `1.513.897` mẫu `Sentiment140`, khóa mã băm SHA-256 không rò rỉ.
2. **Mô hình và tối ưu:** Chứng minh `LinearSVC + TF-IDF` vượt trội `MultinomialNB` (`0,8756` so với `0,6692` F1 trên `T1`), tối ưu `C = 1,0` qua 5-fold CV (`0,9251 ± 0,0031`), đưa `E0-Artifact` đạt **Accuracy 94,76%**, **F1 = 0,8826** và **PR-AUC = 0,9380** trên miền chính trị `T1`.
3. **Đánh giá chuyển miền:** Chuỗi thí nghiệm `E0–E6` chứng minh sự đánh đổi liên miền khi trộn `Sentiment140` và xác định cấu hình `E3` (`T1 F1 = 0,8004`, `T2 F1 = 0,7859`) là phương án cân bằng đa miền tốt nhất.
4. **Ứng dụng và kiểm thử:** Xây dựng hoàn chỉnh hệ thống web 3 tầng tích hợp SQL Server `TextSenseDB`, khắc phục 2 lỗi mức Medium (`DEF-8C-01`, `DEF-8D-01`) và vượt qua bộ kiểm thử tự động `test_web_sentiment.py` và `test_negation_e3.py`.

### 6.2. Hạn chế
- Nhãn huấn luyện và kiểm thử đều là nhãn proxy tự động, chưa có tập gán nhãn chuẩn hóa bởi nhiều chuyên gia con người.
- Mô hình chỉ hỗ trợ tiếng Anh; hiệu suất `E0-Artifact` suy giảm mạnh khi chuyển miền sang tweet đời thường (`T2 F1 = 0,4497`).
- Mô hình tuyến tính TF-IDF + LinearSVC còn hạn chế trước câu mỉa mai, phủ định kép và ngữ cảnh dài.
- Chưa thực thi mô hình học sâu (RoBERTa), chưa kiểm thử ghi trực tiếp trên SQL Server và chưa có ảnh chụp kiểm thử giao diện trình duyệt thật.

### 6.3. Hướng phát triển
- Xây dựng bộ dữ liệu gán nhãn thủ công đa chủ đề bởi nhiều người đánh giá để giảm phụ thuộc nhãn proxy.
- Mở rộng sang **tiếng Việt** và thử nghiệm các mô hình ngôn ngữ tiền huấn luyện theo ngữ cảnh như **PhoBERT** (tiếng Việt) và **RoBERTa / XLM-RoBERTa** (đa ngữ).
- Áp dụng hiệu chỉnh xác suất (Platt scaling / Isotonic Regression) nếu muốn hiển thị xác suất dự đoán thực sự.
- Đồng nhất quy tắc phân tích đơn và lô (`DEF-8B-01`), hoàn tất kiểm thử trình duyệt thực tế, kiểm thử ghi SQL Server và đóng gói triển khai trên môi trường cloud.

---

# TÀI LIỆU THAM KHẢO

- Cortes, C., & Vapnik, V. (1995). Support-vector networks. *Machine Learning*, 20(3), 273–297.
- Fan, R.-E., Chang, K.-W., Hsieh, C.-J., Wang, X.-R., & Lin, C.-J. (2008). LIBLINEAR: A library for large linear classification. *Journal of Machine Learning Research*, 9, 1871–1874.
- Go, A., Bhayani, R., & Huang, L. (2009). *Twitter sentiment classification using distant supervision* (CS224N Project Report). Stanford University.
- Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research*, 12, 2825–2830.
- Salton, G., & Buckley, C. (1988). Term-weighting approaches in automatic text retrieval. *Information Processing & Management*, 24(5), 513–523.

---

# PHỤ LỤC

### Phụ lục A: Cấu hình môi trường
- Hệ điều hành: Windows 11; Python: `3.14.8` (`.venv-1`).
- Thư viện chính: `scikit-learn 1.9.1`, `pandas 3.1.1`, `numpy 2.5.5`, `scipy 1.18.1`, `joblib 1.6.0`, `openpyxl`, `pyodbc`.

### Phụ lục B: Quy trình tiền xử lý (`v3_context` và `v4`)
- Nguồn: `01_TRAIN_MODEL/preprocessing_v4.py`, `01_TRAIN_MODEL/scripts/negation_feature.py`, `03_GIAO_DIEN/predict.py`.
- Chuẩn `v4` đạt 100% tính lũy đẳng và vượt qua 30/30 ca kiểm thử ngữ cảnh/phủ định (`test_negation_e3.py`).

### Phụ lục C: Cấu hình mô hình và mã băm SHA-256
- `E0-Artifact` (`01_TRAIN_MODEL/outputs/binary_linear_svm.joblib`): `474b0f5fdce1f2e0ca6ddbda55d2efb9dc7fb70330aa4b68e72c4dbc2b2c6b8a`.
- `Twitter_Data.csv`: `5a7af1ec5fc749ec8e5ea13c574aeb5c06254aa1c081e3421868079d5356b3f4`.
- `Reddit_Data.csv`: `441cae031c856b9239091b00c683dd13d8624d09e973a91f010e3cc432455370`.
- `E3` (`01_TRAIN_MODEL/experiments/E3/model.joblib`): `C = 0,5`, `r = 0,15`, `threshold = -0,19164636482240816`.

### Phụ lục D: Bảng kết quả thực nghiệm chi tiết
- Tổng hợp đầy đủ từ `t1_metrics_all_models.csv` và `t2_metrics_all_models.csv` (14 mô hình `E0–E6`, xem Bảng 4.3).

### Phụ lục E: Kết quả Cross-Validation
- Xem Bảng 4.2 (`01_TRAIN_MODEL/outputs/binary_cv_results.csv`).

### Phụ lục F: Các bảng phân tích lỗi
- Nguồn đầy đủ: `01_TRAIN_MODEL/outputs/binary_error_20_samples.csv` (20 mẫu) và `01_TRAIN_MODEL/experiments/phase5_final_evaluation/{error_analysis_t1.csv, error_analysis_t2.csv}`.

### Phụ lục G: Kết quả kiểm thử ứng dụng
- Nguồn: `04_BAO_CAO/final_system_test_report.md` và `01_TRAIN_MODEL/experiments/phase8_system_testing/`.

### Phụ lục H: Ảnh giao diện bổ sung
- Hiện trạng: `NOT AVAILABLE` (`NOT EXECUTED` trong môi trường sandbox; cần chụp bổ sung từ trình duyệt cá nhân tại `http://127.0.0.1:8502/`).

### Phụ lục I: Đoạn mã quan trọng (`03_GIAO_DIEN/predict.py`)
```python
def _score_and_label(model, texts_batch, threshold: float):
    decision_scores = model.decision_function(texts_batch)
    codes = (decision_scores > float(threshold)).astype(int)
    return codes, decision_scores
```

### Phụ lục K: Bảng truy xuất nguồn số liệu trong báo cáo
- Toàn bộ bảng truy xuất chi tiết được lưu riêng tại `04_BAO_CAO/phase_report_source_traceability.md`.

---

# BẢNG TỰ ĐÁNH GIÁ BÁO CÁO THEO THANG 10 ĐIỂM

| Tiêu chí | Điểm tối đa | Điểm tự đánh giá | Minh chứng | Nội dung cần cải thiện |
|---|---:|---:|---|---|
| **Câu 1:** Thu thập & phân tích dữ liệu | 2,0 | 1,9 | Đầy đủ `binary_data_summary.csv`, `binary_descriptive_stats.json`, 5 biểu đồ, SHA-256, bảng loại rò rỉ S140 | Bổ sung xác minh giấy phép gốc chính thức của bộ dữ liệu Kaggle |
| **Câu 2:** Thiết kế & xây dựng mô hình | 3,0 | 2,9 | Quy trình `v3/v4`, chia tập `68/12/20`, chống rò rỉ, TF-IDF, thực nghiệm `class_weight`, sơ đồ pipeline | Không có bổ sung lớn |
| **Câu 3:** Thực nghiệm, so sánh & tối ưu | 3,0 | 2,8 | Bảng 6 mô hình V3, 5-fold CV, 14 mô hình `E0–E6` trên `T1`/`T2`, Bootstrap, McNemar, phân tích lỗi & đặc trưng | Bổ sung mô hình học sâu tham chiếu (RoBERTa) nếu có GPU |
| **Câu 4:** Thiết kế & kiểm thử ứng dụng | 2,0 | 1,4 | Kiến trúc 3 tầng, schema SQL Server 7 bảng, kiểm thử 8A–8D & sửa `DEF-8C-01`, `DEF-8D-01` | **Thiếu ảnh chụp màn hình trình duyệt sống (`NOT EXECUTED`)**; còn `DEF-8B-01` và chưa test ghi DB thật |
| **Tổng cộng** | **10,0** | **9,0** | Truy xuất đầy đủ qua `phase_report_source_traceability.md` | Chụp ảnh trình duyệt thật tại `127.0.0.1:8502` trước khi nộp |

---

## Cập nhật kết quả nghiệm thu `TextSense_Notebook_REVISED.ipynb` (StratifiedGroupKFold CV không rò rỉ)

1. **Thử nghiệm cân bằng dữ liệu (`binary_balancing_comparison.csv`):**
   - `Không cân bằng + Tối ưu ngưỡng Val` (`thr = 0,3534`): `F1 = 0,9126`, `PR-AUC = 0,9498` (tốt nhất).
   - `Random Oversampling (1:1 trong Train) + Tối ưu ngưỡng Val`: `F1 = 0,9116`, `PR-AUC = 0,9501`.
   - `class_weight='balanced' + Tối ưu ngưỡng Val`: `F1 = 0,9105`, `PR-AUC = 0,9475`.
   - `Không cân bằng (ngưỡng 0,5)`: `F1 = 0,8907`, `PR-AUC = 0,9498`.
   - `Random Undersampling (1:1 trong Train) + Tối ưu ngưỡng Val`: `F1 = 0,8889`, `PR-AUC = 0,9288`.

2. **Bảng xếp hạng mô hình sau CV `StratifiedGroupKFold` 5-fold (`binary_model_comparison.csv`):**
   - **Logistic Regression** (`L1, C=2.0`): `Val F1 = 0,9185`, `PR-AUC = 0,9539`, `F1 CV = 0,8950 ± 0,0033`, `Train = 277,95s`.
   - **Linear SVM (`LinearSVC`)** (`L1, C=1.0`): `Val F1 = 0,9176`, `PR-AUC = 0,9545`, `F1 CV = 0,9020 ± 0,0021`, `Train = 455,75s`.
   - **MLP (`ANN`)** (`(128,), alpha=0.001`): `Val F1 = 0,8503`, `PR-AUC = 0,9228`, `Train = 615,89s`.
   - **Random Forest** (`120 cây, max_depth=50`): `Val F1 = 0,7142`, `PR-AUC = 0,7632`, `Train = 241,38s`.
   - **Naive Bayes** (`MultinomialNB, alpha=0.05`): `Val F1 = 0,6741`, `PR-AUC = 0,7375`, `Train = 13,93s`.
   - **VADER (lexicon)**: `Val F1 = 0,5028`, `PR-AUC = 0,4282`.
   - **Majority (all 0)**: `Val F1 = 0,0000`, `PR-AUC = 0,2205`.

3. **Đánh giá Test & Ngoài miền:**
   - **Test cùng miền (`n = 29.370`):** `F1 = 0,9164`, `Precision = 0,9086`, `Recall = 0,9242`, `PR-AUC = 0,9554`, `CM = [[22302, 601], [490, 5977]]`.
   - **Thí nghiệm đa miền (`r = 0,2`):** `Test general F1 = 0,7469` (Baseline `0,4336`), `real_world_eval (123 dòng đồng thuận) F1 = 0,6721` (Baseline `0,5263`), nhưng `Test political F1` giảm từ `0,9164` xuống `0,8628` (vượt ngưỡng `0,01` của Quy tắc 6.4) nên mô hình chính trị vẫn được giữ làm mô hình triển khai.
