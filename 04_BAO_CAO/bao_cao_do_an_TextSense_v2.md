# TÓM TẮT

Đề tài Gắn nhãn các đoạn tweet có nội dung tiêu cực (TextSense) giải quyết bài toán phân loại cảm xúc nhị phân trên bình luận mạng xã hội tiếng Anh, trong đó lớp 1 biểu thị nội dung Tiêu cực và lớp 0 biểu thị nội dung Không tiêu cực (gộp Trung tính và Tích cực). Nghiên cứu sử dụng hai tập dữ liệu nguồn từ Twitter và Reddit với 200.229 bình luận thô; sau khi làm sạch và loại bỏ trùng lặp, tập dữ liệu còn 195.898 bình luận hợp lệ (22,02% Tiêu cực và 77,98% Không tiêu cực).

Vì nhãn cảm xúc gốc được sinh tự động bằng công cụ từ điển (nhãn proxy), giai đoạn khám phá dữ liệu kết hợp thống kê phân bố theo nguồn, độ dài văn bản, tần suất từ/cụm từ và smoothed log-odds để phân biệt các từ khóa chủ đề chính trị xuất hiện dày đặc ở cả hai lớp với nhóm từ đánh giá nghiêng mạnh về lớp Tiêu cực. Ở giai đoạn thiết kế mô hình, dữ liệu được chia 70 / 15 / 15 (137.172 / 29.356 / 29.370) theo nhóm chữ ký từ vựng nhằm hạn chế rò rỉ dữ liệu gần trùng lặp. Bốn cấu hình biểu diễn TF-IDF được đánh giá qua kiểm định chéo 5-fold StratifiedGroupKFold, còn năm phương án xử lý mất cân bằng được thử nghiệm trên tập Validation với cấu hình Logistic Regression L1 (C = 1,0).

Kết quả thực nghiệm cho thấy biểu diễn kết hợp Word + Char_wb (40.000 đặc trưng) cùng phương án giữ nguyên phân bố tự nhiên và tối ưu ngưỡng trên Validation đạt hiệu quả cao nhất. Trong các mô hình được khảo sát gồm bốn thuật toán đã học, một mô hình bổ sung, hai mốc tham chiếu và một mô hình tiền huấn luyện mở rộng, Logistic Regression điều chuẩn L1 đạt F1 = 0,9185 (Average Precision = 0,9539) trên Validation, cao hơn nhẹ so với LinearSVC (F1 = 0,9176) và cao hơn rõ rệt các mô hình phi tuyến hay bộ quy tắc từ điển. Trên tập Test (29.370 mẫu), mô hình triển khai đạt F1 = 0,9164, Average Precision = 0,9554 và ROC-AUC = 0,9823.

Khi kiểm thử ngoài miền trên bộ tweet thực tế gán nhãn thủ công Sentiment140 (498 mẫu), hiệu năng giữa Logistic Regression và Pre-trained Twitter-RoBERTa đảo chiều (F1 = 0,5474 so với 0,8693). Thí nghiệm bổ sung dữ liệu tweet đời thường vào huấn luyện giúp cải thiện kết quả ngoài miền nhưng làm giảm hiệu năng trên miền chính vượt ngưỡng cho phép, nên mô hình đa miền không được lựa chọn để triển khai.

Để hoàn thiện hệ thống, mô hình Logistic Regression đã chọn được tích hợp vào ứng dụng web hỗ trợ phân loại câu đơn, phân tích bổ trợ theo từng vế câu, xử lý hàng loạt tệp CSV/Excel và xuất báo cáo kết quả. Quy trình tiền xử lý và suy luận giữa notebook nghiên cứu và ứng dụng web được kiểm chứng đồng bộ qua bộ kiểm thử tự động và kiểm thử toàn trình.

---

# CHƯƠNG 1. GIỚI THIỆU VÀ CƠ SỞ LÝ THUYẾT

## 1.1. Bối cảnh và lý do chọn đề tài
Bình luận trên các nền tảng mạng xã hội như Twitter và Reddit là nguồn dữ liệu phản ánh trực tiếp thái độ và quan điểm của người dùng trước các sự kiện xã hội. Tuy nhiên, đặc trưng của văn bản mạng xã hội là độ dài ngắn, nhiều viết tắt không chuẩn, lỗi chính tả, cấu trúc phủ định đa dạng và thường đính kèm liên kết hoặc thẻ nhắc tên người dùng. Những đặc điểm này khiến các phương pháp lọc từ khóa đơn lẻ dễ nhầm lẫn sắc thái biểu cảm.

Trong hướng tiếp cận phân tích cảm xúc văn bản ngắn, các công cụ dựa trên từ điển và luật như VADER cho phép suy luận nhanh không cần huấn luyện (Hutto & Gilbert, 2014), nhưng phụ thuộc vào danh sách từ khóa cố định. Ngược lại, các mô hình tuyến tính sử dụng biểu diễn TF-IDF kết hợp n-gram từ và ký tự (Manning et al., 2008; Pedregosa et al., 2011) cho phép học trọng số đặc trưng trực tiếp từ dữ liệu huấn luyện. Bên cạnh đó, các mô hình ngôn ngữ tiền huấn luyện dành cho dữ liệu Twitter, tiêu biểu là họ TimeLMs và các checkpoint được tinh chỉnh trên bộ benchmark TweetEval (Barbieri et al., 2020; Loureiro et al., 2022), cung cấp một hướng tiếp cận dựa trên biểu diễn ngữ cảnh khác với mô hình tuyến tính. Khoảng trống thực nghiệm cần kiểm chứng là mức độ khái quát hóa khi mô hình huấn luyện trên nhãn proxy tự động của một miền chủ đề (chính trị) được đánh giá chéo trên tweet đời thường gán nhãn thủ công (Go et al., 2009).

Đề tài Gắn nhãn các đoạn tweet có nội dung tiêu cực (TextSense) tập trung giải quyết bài toán phân loại cảm xúc nhị phân trên bình luận tiếng Anh: lớp 1 đại diện cho nội dung Tiêu cực và lớp 0 đại diện cho nội dung Không tiêu cực (bao gồm cả bình luận Trung tính và Tích cực). Nghiên cứu giới hạn trong phạm vi sắc thái cảm xúc văn bản, không đồng nhất với các bài toán phát hiện ngôn từ thù ghét hoặc nội dung độc hại.

## 1.2. Mục tiêu và phạm vi nghiên cứu
Nghiên cứu hướng tới bốn mục tiêu chính:
- Khám phá và phân tích dữ liệu: Làm sạch dữ liệu nguồn, thống kê phân bố nhãn và độ dài văn bản, đồng thời khai phá đặc trưng từ vựng để nhận diện những dấu hiệu ngôn ngữ thường gắn với bình luận tiêu cực.
- Thiết kế quy trình xử lý và biểu diễn văn bản: Chuẩn hóa văn bản nhất quán, chia tập dữ liệu theo nhóm chữ ký từ vựng để chống rò rỉ, lựa chọn biểu diễn TF-IDF và phương án xử lý mất cân bằng lớp phù hợp với bài toán.
- Huấn luyện, đối chiếu và lựa chọn mô hình: Tinh chỉnh siêu tham số và đối chiếu bốn mô hình học máy cơ bản (Logistic Regression, Linear SVM, Random Forest, MLP), một mô hình bổ sung (Multinomial Naive Bayes), hai mốc tham chiếu (VADER, Majority) cùng mô hình tiền huấn luyện mở rộng (Pre-trained Twitter-RoBERTa); lựa chọn mô hình dựa trên bằng chứng Validation, sau đó phân tích lỗi trên Test và kiểm thử ngoài miền trên bộ Sentiment140 (498 mẫu gán nhãn thủ công).
- Xây dựng ứng dụng minh họa: Tích hợp mô hình đã chọn vào ứng dụng web phục vụ phân loại đơn lẻ và hàng loạt, bảo đảm tính đồng bộ với notebook nghiên cứu.

## 1.3. Tổng quan quy trình nghiên cứu
Quy trình thực nghiệm từ dữ liệu thô đến ứng dụng triển khai gồm 7 giai đoạn liên tiếp như minh họa trong Hình 1. Mọi quyết định về chọn đặc trưng, xử lý mất cân bằng, chọn ngưỡng quyết định và lựa chọn mô hình chỉ thực hiện trên `Train` và `Validation`. Tập `Test` và bộ `Sentiment140` được giữ riêng cho bước đánh giá hậu nghiệm sau khi đã khóa lựa chọn mô hình; việc tập `Test` từng được quan sát trong các vòng thử nghiệm đa miền trước đó được ghi nhận minh bạch như một giới hạn phương pháp ở các phần đánh giá sau.

<!-- FIG:04_BAO_CAO/figures/diag_research_pipeline.png|Hình 1. Sơ đồ tổng thể quy trình nghiên cứu và triển khai hệ thống TextSense.|5.8 -->

## 1.4. Biểu diễn văn bản (`Bag-of-Words`, `TF-IDF` và kết hợp `Word + Char_wb`)
Để chuyển đổi văn bản đã chuẩn hóa thành đầu vào số cho các thuật toán học máy, mỗi bình luận được biểu diễn dưới dạng vectơ thưa kết hợp hai mức độ hạt:
- Word n-gram (1, 2): Ghi nhận từ đơn và cụm hai từ liên tiếp (ví dụ `not good`, `do not`), giúp bảo toàn phần nào ngữ cảnh phủ định cục bộ.
- Character n-gram trong ranh giới từ `char_wb (2, 5)`: Trích xuất các chuỗi ký tự con độ dài 2 đến 5 bên trong từng từ có đệm khoảng trắng biên từ, giúp mô hình giữ được thông tin hình thái khi gặp lỗi chính tả hoặc biến thể từ vựng trên mạng xã hội.

Mỗi nhánh TfidfVectorizer (Pedregosa et al., 2011) sử dụng điều chỉnh tần suất dưới tuyến tính (`sublinear_tf=True`), làm mượt nghịch đảo tần suất tài liệu (`smooth_idf=True`) và chuẩn hóa vectơ đơn vị (`norm='l2'`) theo mô hình không gian vectơ trong truy hồi thông tin (Manning et al., 2008). Công thức tính trọng số cho đơn vị *t* trong bình luận *d* trên tập huấn luyện gồm *N* bình luận được xác định như sau (với *tf(t, d)* là số lần *t* xuất hiện trong *d* và *df(t)* là số bình luận chứa *t*; *TF(t, d) = 0* khi *tf(t, d) = 0*):

$$TF(t, d) = 1 + \ln(tf(t, d)) \quad (tf > 0); \qquad IDF(t) = \ln\!\left(\frac{1 + N}{1 + df(t)}\right) + 1; \qquad w(t, d) = TF(t, d) \times IDF(t)$$

Hai nhánh `word (1, 2)` (`20.000` chiều) và `char_wb (2, 5)` (`20.000` chiều) được ghép song song thông qua `FeatureUnion` để tạo không gian `40.000` đặc trưng (Hình 2). Cần lưu ý rằng phép chuẩn hóa L2 được thực hiện độc lập trên từng nhánh trước khi ghép nối; `FeatureUnion` không chuẩn hóa L2 lại toàn bộ vectơ tổng hợp sau khi ghép.

<!-- FIG:04_BAO_CAO/figures/diag_tfidf_architecture.png|Hình 2. Sơ đồ kiến trúc trích xuất đặc trưng Word TF-IDF kết hợp Character TF-IDF (40.000 chiều).|5.6 -->

## 1.5. Các thuật toán và mốc tham chiếu sử dụng
Nghiên cứu đối chiếu nhóm mô hình học máy có giám sát đã học trên cùng không gian đặc trưng `TF-IDF`:
- Logistic Regression (L1 / L2): Mô hình hóa xác suất thuộc lớp `1` qua hàm logistic từ tổ hợp tuyến tính đặc trưng:

$$P(y = 1 \mid x) = \sigma(z) = \frac{1}{1 + e^{-z}}, \qquad z = w^{T}x + b$$

Trong đó điều chuẩn `L1` phạt theo tổng trị tuyệt đối giúp tạo nghiệm thưa (loại bỏ bớt đặc trưng ít đóng góp), còn điều chuẩn `L2` phạt theo tổng bình phương hệ số (xu hướng thu nhỏ độ lớn trọng số về gần `0` mà không ưu tiên triệt tiêu chính xác về `0` như `L1`). Tham số *C* tỷ lệ nghịch với cường độ phạt. Ưu điểm nổi bật của mô hình là cung cấp trực tiếp xác suất `predict_proba` trên ma trận thưa cao chiều; hạn chế là giả định ranh giới phân tách tuyến tính.
- Linear SVM (`LinearSVC`): Tìm siêu phẳng tối đa hóa lề phân tách trong không gian đặc trưng (Cortes & Vapnik, 1995) theo hàm quyết định *f(x) = wᵀx + b*, hỗ trợ cả phạt L1 và L2. Mô hình hoạt động hiệu quả trên dữ liệu văn bản thưa nhưng `decision_function` không phải xác suất trực tiếp nên cần bước hiệu chỉnh nếu muốn diễn giải theo xác suất.
- Random Forest và Multilayer Perceptron (MLP / ANN): Random Forest kết hợp nhiều cây quyết định bằng lấy mẫu có hoàn lại và chọn ngẫu nhiên tập đặc trưng tại mỗi nút phân tách (Breiman, 2001), còn MLP là mạng nơ-ron đa tầng huấn luyện bằng lan truyền ngược sai số (Rumelhart et al., 1986). Trên ma trận thưa 40.000 chiều, cây quyết định khó khai thác hiệu quả cấu trúc thưa, còn MLP đòi hỏi chi phí huấn luyện cao và nhạy với cấu hình dừng sớm.

Bên cạnh bốn mô hình chính, nghiên cứu bổ sung Multinomial Naive Bayes (mô hình xác suất dựa trên giả định độc lập có điều kiện giữa các đặc trưng tần suất), hai mốc tham chiếu không tinh chỉnh siêu tham số là VADER (bộ quy tắc từ điển cảm xúc cho văn bản mạng xã hội của Hutto & Gilbert, 2014) và Majority (luôn dự đoán lớp đa số 0), cùng một mô hình tiền huấn luyện ngoài chương trình là Pre-trained Twitter-RoBERTa (Cardiff NLP, 2022) — sử dụng kiến trúc nền RoBERTa-base tiền huấn luyện trên khoảng 124 triệu tweet giai đoạn 2018–2021 theo hướng tiếp cận TimeLMs (Loureiro et al., 2022) và được tinh chỉnh cho bài toán cảm xúc trên bộ benchmark TweetEval (Barbieri et al., 2020) với ba nhãn đầu ra Negative, Neutral, Positive — nhằm đối chiếu khả năng tổng quát hóa ngoài miền mà không fine-tune lại trên dữ liệu đề tài.

## 1.6. Chỉ số đánh giá và bản chất nhãn proxy
Do lớp Tiêu cực chỉ chiếm `22,02%` tập dữ liệu, chỉ số Accuracy dễ gây ngộ nhận: ngay cả bộ phân loại `Majority` luôn dự đoán lớp `0` cũng đạt Accuracy `77,98%` nhưng không phát hiện được bất kỳ mẫu tiêu cực nào (`Recall₁ = 0,0000`). Vì vậy, mô hình được đánh giá bằng hệ thống chỉ số tập trung vào lớp thiểu số và xếp hạng xác suất:
- *Precision₁ = TP / (TP + FP)*, *Recall₁ = TP / (TP + FN)*, và *F₁ = 2 × Precision₁ × Recall₁ / (Precision₁ + Recall₁)*.
- *Specificity = TN / (TN + FP)*, *Balanced Accuracy = (Recall₁ + Specificity) / 2*, và *Macro F₁ = (F₁₀ + F₁₁) / 2*.
- Average Precision (AP): Tóm tắt đường cong Precision–Recall trên toàn dải ngưỡng (tính qua `average_precision_score`, khác với phép tính diện tích quy tắc hình thang), trong đó đường nền ngẫu nhiên bằng tỷ lệ lớp dương (`0,2202` trên `Test`). Công thức tính theo các ngưỡng *n* là:

$$AP = \sum_{n} (R_n - R_{n-1}) \times P_n$$

- ROC-AUC: Đo diện tích dưới đường cong ROC (*TPR* theo *FPR*), phản ánh năng lực phân biệt thứ hạng độc lập với ngưỡng quyết định.

Để chuyển điểm số liên tục thành nhãn dự đoán, ngưỡng tối ưu được chọn trên `Validation` thông qua lưới tối đa `301` phân vị ứng viên trải đều từ `1%` đến `99%` của phân bố điểm số theo quy tắc `score > threshold` (nhất quán với ứng dụng web) nhằm cực đại hóa *F₁* lớp `1` trên tập ứng viên đã xét. Độ bất định của chênh lệch *F₁* giữa hai mô hình được ước lượng bằng Paired Bootstrap (`n = 1.000`, `seed = 42`, tham khảo Efron & Tibshirani, 1993) lấy mẫu có hoàn lại theo từng quan sát trên cùng bộ chỉ số; cách lấy mẫu này chưa kiểm soát sự phụ thuộc tiềm tàng trong cùng nhóm `near_sig`.

Về bản chất dữ liệu, nhãn `{-1, 0, +1}` của tập chính Kaggle `cosmos98` là nhãn proxy do công cụ từ điển gán tự động, không phải nhãn do con người kiểm duyệt độc lập. Do đó, điểm số cao trên `Validation` và `Test` chủ yếu phản ánh mức độ học khớp quy ước của bộ dữ liệu nguồn, không đồng nghĩa độ chính xác hoàn toàn theo cảm nhận của con người.

---

# CHƯƠNG 2. DỮ LIỆU, TIỀN XỬ LÝ VÀ PHÂN TÍCH ĐẶC TRƯNG

## 2.1. Nguồn dữ liệu và cấu trúc trường dữ liệu
Nghiên cứu sử dụng năm tệp dữ liệu tiếng Anh phục vụ các vai trò khác nhau từ huấn luyện đến kiểm thử ngoài miền, được tổng hợp trong Bảng 2.1. Hai nguồn chính là `Twitter_Data.csv` (`162.980` dòng) và `Reddit_Data.csv` (`37.249` dòng) từ bộ dữ liệu Kaggle `cosmos98` (Chaithanya Kumar A., 2019) cung cấp ngữ liệu chính trị để huấn luyện và đánh giá nội miền; trong khi ba tệp của bộ `Sentiment140` (Go et al., 2009) gồm `sentiment140_test_full.csv`, `sentiment140_test.csv` và `sentiment140_train.csv` đóng vai trò đánh giá ngoài miền và thử nghiệm mở rộng đa miền.

| Tệp dữ liệu | Số dòng gốc | Trường chính | Vai trò trong đồ án | Bản chất nhãn & giấy phép |
|---|---:|---|---|---|
| `Twitter_Data.csv` | 162.980 | `clean_text`, `category` | Tập chính (Train/Val/Test) | Nhãn proxy từ điển (`-1, 0, +1`); nguồn Kaggle `cosmos98`, chưa xác minh giấy phép gốc |
| `Reddit_Data.csv` | 37.249 | `clean_comment`, `category` | Tập chính (Train/Val/Test) | Nhãn proxy từ điển (`-1, 0, +1`); nguồn Kaggle `cosmos98`, chưa xác minh giấy phép gốc |
| `sentiment140_test_full.csv` (Tập A) & `sentiment140_test.csv` (Tập C) | 498 / 359 | `sentence`, `original_label` / `sentiment` | Kiểm thử ngoài miền (tweet thực tế) | Nhãn thủ công của tác giả Sentiment140 (Go et al., 2009) |
| `sentiment140_train.csv` | 1.523.975 | `sentence`, `sentiment` | Thử nghiệm mở rộng đa miền | Nhãn tự động từ biểu tượng cảm xúc; chênh `76.025` dòng so với `1.600.000` gốc chưa rõ nguyên nhân |

## 2.2. Ánh xạ nhãn nhị phân
Để đưa bài toán về phân loại nhị phân thống nhất giữa các nguồn dữ liệu có thang nhãn khác nhau, toàn bộ nhãn gốc được quy ước ánh xạ theo Bảng 2.2. Trên tập chính, nhãn `-1` (Tiêu cực) được chuyển thành `1`, còn hai nhãn `0` (Trung tính) và `+1` (Tích cực) được gộp thành `0` (Không tiêu cực). Cách ánh xạ tương ứng cũng được áp dụng cho `Sentiment140` Tập A (`0` thành `1`; `2` và `4` thành `0`) và Tập B/C (`0` thành `1`; nhãn dương thành `0`).

| Bộ dữ liệu | Nhãn gốc | Ý nghĩa gốc | Nhãn nhị phân TextSense |
|---|---|---|---:|
| `Twitter_Data.csv`, `Reddit_Data.csv` | `-1` | Tiêu cực | `1` (Tiêu cực) |
| `Twitter_Data.csv`, `Reddit_Data.csv` | `0`, `+1` | Trung tính, Tích cực | `0` (Không tiêu cực) |
| `Sentiment140` Tập A (`498` mẫu) | `0` | Negative | `1` (Tiêu cực) |
| `Sentiment140` Tập A (`498` mẫu) | `2`, `4` | Neutral, Positive | `0` (Không tiêu cực) |
| `Sentiment140` Tập B (`359` mẫu thô) | `0` vs `4` | Negative vs Positive | `1` vs `0` |
| `Sentiment140` Tập C (`359` mẫu đã xử lý) | `0` vs `1` | Negative vs Positive | `1` vs `0` |

## 2.3. Thống kê làm sạch dữ liệu (`200.229` còn `195.898` dòng)
Sau khi hợp nhất `Twitter_Data.csv` và `Reddit_Data.csv`, dữ liệu thô (`200.229` dòng) trải qua quy trình lọc tuần tự nhằm loại bỏ các bản ghi khuyết thông tin, chuỗi chỉ chứa liên kết/ký tự đặc biệt, chuỗi không tạo được token hợp lệ và các bản sao trùng lặp hoặc mâu thuẫn nhãn trên khóa `token_key`. Tổng cộng `4.331` dòng (`2,16%`) bị loại bỏ như chi tiết trong Bảng 2.3, giữ lại `195.898` bình luận sạch duy nhất làm đầu vào cho bước chia tập.

| Bước làm sạch | Số dòng | Ghi chú xử lý |
|---|---:|---|
| Tổng số dòng thô ban đầu (`Twitter_Data.csv` + `Reddit_Data.csv`) | 200.229 | Gộp hai nguồn dữ liệu chính |
| Loại dòng thiếu văn bản hoặc nhãn (`NaN`) | 111 | Tránh lỗi chuẩn hóa và ánh xạ nhãn |
| Loại dòng nhãn gốc ngoài `{-1, 0, 1}` | 0 | Toàn bộ nhãn còn lại hợp lệ |
| Loại dòng rỗng sau chuẩn hóa | 171 | Bình luận chỉ chứa URL hoặc ký tự đặc biệt |
| Loại dòng quá ngắn (`< 3` ký tự) | 0 | Không phát sinh dòng `< 3` ký tự |
| Loại dòng khóa `token_key` rỗng | 48 | Chuỗi không chứa token chữ/số `[a-z0-9]+` |
| Còn lại hợp lệ trước khi khử trùng lặp | 199.899 | Đầu vào bước kiểm tra trùng lặp |
| Loại dòng có nhãn mâu thuẫn (cùng `token_key`, khác nhãn) | 15 | Loại bỏ toàn bộ nhóm mâu thuẫn nhãn |
| Loại dòng trùng lặp văn bản trên `token_key` | 3.986 | Giữ bản ghi đại diện đầu tiên, tránh thổi phồng tập đánh giá |
| **Tổng số dòng sạch duy nhất** | **195.898** | **Dữ liệu đầu vào chia tập Train/Validation/Test** |

## 2.4. Tiền xử lý văn bản và ví dụ minh họa
Quá trình chuẩn hóa văn bản trong dự án gồm hai phiên bản phục vụ hai nhánh thực nghiệm khác nhau:
- Phiên bản `textsense_clean_v3_context` (dùng cho mô hình triển khai và ứng dụng web): Thực hiện chuẩn hóa Unicode `NFKC`, loại tiền tố `RT @user:`, loại bỏ URL, chuyển về chữ thường (`casefold`), mở rộng các dạng viết tắt phủ định không khoảng trắng (`don't`, `won't`, `can't`, `cannot` thành `do not`, `will not`, `can not`) và loại bỏ ký tự phi chữ/số. Theo quy tắc này, ký tự `@` trong thẻ nhắc tên bị loại như dấu câu (giữ lại phần tên tài khoản), đồng thời chữ số và các từ phủ định (`not`, `no`, `never`) được bảo toàn. Lưu ý rằng `NFKC` không chuyển dấu nháy cong (`’`) thành nháy thẳng (`'`) trước khi mở rộng viết tắt; kiểm tra thực tế cho thấy `"She wasn't happy"` (nháy thẳng) cho `she was not happy` (`score = 0,9990`, nhãn `1`), còn `"She wasn’t happy"` (nháy cong) cho `she wasn t happy` (`score = 0,0`, nhãn `0`).
- Phiên bản `textsense_clean_v4` (dùng cho nhánh thử nghiệm đa miền): Mở rộng thêm bước giải mã HTML entities, chuẩn hóa dấu nháy cong (`’`, `‘` và dấu nháy ngược) và xử lý đồng nhất cả dạng viết tắt có dấu nháy lẫn dạng tách khoảng trắng phổ biến trong `Twitter_Data.csv` và `Sentiment140` (`don’t` / `don t` thành `do not`; `i'm` / `i m` thành `i am`; `it's` / `it s` thành `it is` có xét ngữ cảnh `been/got`; `can't` / `can t` / `cannot` thành `can not`).

Bên cạnh bước làm sạch đầu vào mô hình, nghiên cứu tạo khóa `token_key` (nối các token `[a-z0-9]+`) để khử trùng lặp chính xác, và khóa `near_duplicate_signature` (`near_sig`) bằng cách lọc token chữ cái dài tối thiểu `2` ký tự, bỏ chữ số, loại token trùng lặp và sắp xếp theo bảng chữ cái trước khi giữ tối đa `24` token đầu tiên theo `sorted(set(tokens))[:24]` (quay về `token_key` nếu không còn token hợp lệ). `near_sig` là chữ ký từ vựng phục vụ gom nhóm gần trùng lặp khi chia tập, không phải thước đo tương đồng ngữ nghĩa. Bảng 2.4 minh họa đầu ra thực tế của hai hàm chuẩn hóa trên bốn câu kiểm thử do người phát triển thiết kế.

| Văn bản kiểm thử (do người phát triển thiết kế) | Sau chuẩn hóa `v3_context` (mô hình triển khai) | Sau chuẩn hóa `v4` (nhánh đa miền) |
|---|---|---|
| `"I don’t think this is fair"` | `i don t think this is fair` | `i do not think this is fair` |
| `"I'm really disappointed today!"` | `i m really disappointed today` | `i am really disappointed today` |
| `"It's broken and won't work"` | `it s broken and will not work` | `it is broken and will not work` |
| `"Can't stand this anymore"` | `can not stand this anymore` | `can not stand this anymore` |

## 2.5. Thống kê phân bố lớp theo nguồn (`Q1`)
Thống kê trên `195.898` bình luận sạch (Bảng 2.5) cho thấy tỷ lệ mất cân bằng lớp rất tương đồng giữa hai nền tảng: `21,88%` Tiêu cực trên Twitter và `22,60%` trên Reddit, tương ứng tỷ lệ khoảng `1 : 3,5` trên toàn tập. Tuy nhiên, `Twitter_Data.csv` chiếm tới `81,42%` tổng dung lượng dữ liệu so với `18,58%` của `Reddit_Data.csv`. Sự chênh lệch quy mô nguồn này đặt ra yêu cầu phải phân tầng theo cả cặp `(label, source)` khi chia tập để duy trì tỷ lệ hai nền tảng đồng đều ở `Train`, `Validation` và `Test`.

| Nguồn dữ liệu | Tổng số mẫu sạch | Số mẫu Tiêu cực (`1`) | Tỷ lệ Tiêu cực | Số mẫu Không tiêu cực (`0`) |
|---|---:|---:|---:|---:|
| `Twitter_Data.csv` | 159.499 | 34.906 | 21,88% | 124.593 |
| `Reddit_Data.csv` | 36.399 | 8.227 | 22,60% | 28.172 |
| **Tổng cộng** | **195.898** | **43.133** | **22,02%** | **152.765** |

Hình 3 và Hình 4 trực quan hóa phân bố nhãn cảm xúc trước và sau khi ánh xạ nhị phân trên hai nguồn dữ liệu. Có thể thấy lớp Trung tính (`0`) chiếm tỷ trọng lớn trong tập Không tiêu cực ở cả Twitter lẫn Reddit, khiến bài toán trở thành phân tách giữa nhóm Tiêu cực với một tập hợp pha trộn giữa sắc thái trung tính và tích cực.

<!-- FIG:04_BAO_CAO/figures/fig_1_1_phan_bo_3_nhan_goc.png|Hình 3. Phân bố 3 nhãn cảm xúc gốc (-1, 0, +1) trên tập dữ liệu sạch Twitter và Reddit.|5.6 -->

<!-- FIG:04_BAO_CAO/figures/fig_1_2_nhan_nhi_phan_theo_nguon.png|Hình 4. Phân bố nhãn nhị phân (0 = Không tiêu cực, 1 = Tiêu cực) theo hai nguồn Twitter và Reddit.|5.6 -->

## 2.6. Phân tích độ dài văn bản (`Q5`)
Thống kê độ dài tính theo số từ tách khoảng trắng trên `195.898` dòng sạch (Bảng 2.6) cho thấy bình luận lớp Tiêu cực dài hơn đáng kể so với lớp Không tiêu cực ở cả giá trị trung bình (`26,10` so với `20,86` từ) lẫn trung vị (`24,0` so với `16,0` từ). Xu hướng này thể hiện nhất quán trên cả hai nguồn dữ liệu khi chia theo ba nhóm độ dài (Bảng 2.7): tỷ lệ Tiêu cực tăng dần từ `8,85%` (`≤ 8` từ) lên `29,13%` (`≥ 21` từ) trên Twitter, và từ `12,48%` lên `30,36%` trên Reddit.

| Tập / Nhóm lớp (tập sạch `clean_df`, 195.898 dòng) | Số mẫu (`Count`) | Trung bình (`Mean`) | Độ lệch chuẩn (`Std`) | Min | Q1 | Trung vị (`Median`) | Q3 | Max |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Toàn tập sạch (`clean_df`) | 195.898 | 22,01 | 26,65 | 1 | 10,0 | 18,0 | 30,0 | 1.308 |
| Nhãn `0` (Không tiêu cực) | 152.765 | 20,86 | 26,98 | 1 | 9,0 | 16,0 | 28,0 | 1.308 |
| Nhãn `1` (Tiêu cực) | 43.133 | 26,10 | 25,00 | 1 | 14,0 | 24,0 | 33,0 | 860 |

Sự gia tăng tỷ lệ nhãn `1` ở nhóm bình luận dài phản ánh đặc điểm thống kê quan sát được trên tập dữ liệu hiện tại, không suy diễn độ dài là nguyên nhân gây ra cảm xúc tiêu cực hay đưa ra kết luận cơ chế gán nhãn khi chưa kiểm chứng riêng.

| Nguồn dữ liệu | Nhóm độ dài | Tổng số mẫu | Số mẫu Tiêu cực | Tỷ lệ Tiêu cực |
|---|---|---:|---:|---:|
| `Twitter_Data.csv` | `<= 8 từ` | 25.688 | 2.273 | 8,85% |
| `Twitter_Data.csv` | `9–20 từ` | 61.907 | 11.686 | 18,88% |
| `Twitter_Data.csv` | `>= 21 từ` | 71.904 | 20.947 | 29,13% |
| `Reddit_Data.csv` | `<= 8 từ` | 12.157 | 1.517 | 12,48% |
| `Reddit_Data.csv` | `9–20 từ` | 11.111 | 2.723 | 24,51% |
| `Reddit_Data.csv` | `>= 21 từ` | 13.131 | 3.987 | 30,36% |

Biểu đồ phân bố độ dài trong phạm vi đến `60` từ (Hình 5) cho thấy phân bố của lớp `0` tập trung dày hơn ở các bình luận ngắn (`Q1 = 9,0`, trung vị `16,0` từ) và giảm nhanh khi chiều dài tăng, trong khi phân bố của lớp `1` trải rộng hơn về phía các bình luận dài (`Q1 = 14,0`, trung vị `24,0` từ).

<!-- FIG:04_BAO_CAO/figures/fig_1_3_do_dai_theo_nhan.png|Hình 5. Phân bố độ dài bình luận theo hai nhãn cảm xúc trong phạm vi tối đa 60 từ.|5.6 -->

## 2.7. Phân tích unigram (`Q2a`) và bigram (`Q2b`)
Để tìm hiểu các từ và cụm từ nội dung phổ biến trong bình luận tiêu cực, bảng thống kê `Q2a` và `Q2b` (Bảng 2.8) lọc bỏ stopword tiếng Anh (giữ lại nhóm từ phủ định như `not`, `no`, `never`, `cannot`), tách bạch tổng số lần xuất hiện với số bình luận chứa token, đồng thời trích xuất bigram trên chuỗi token đã lọc (`[a-z0-9]+`, độ dài `2–100` ký tự; do đó bigram là hai token liên tiếp sau lọc chứ không mặc định là hai từ liền kề trong câu gốc). Lưu ý rằng truy vấn `Q4` trong bộ khảo sát từ vựng ban đầu trùng lặp thông tin tần suất từ đơn với `Q2a`, nên đã được gộp trực tiếp vào bảng `Q2a` để tránh lặp nội dung.

| Top Unigram lớp 1 (`Q2a`, đã lọc stopword) | Tần suất lớp 1 | Số bình luận lớp 1 | Tần suất lớp 0 | Top Bigram lớp 1 (`Q2b`, đã lọc stopword) | Tần suất lớp 1 | Tần suất lớp 0 |
|---|---:|---:|---:|---|---:|---:|
| `modi` | 35.937 | 30.854 | 121.294 | `narendra modi` | 1.745 | 8.511 |
| `not` | 16.893 | 12.888 | 42.470 | `modi govt` | 1.227 | 3.414 |
| `india` | 7.512 | 6.049 | 26.031 | `rahul gandhi` | 809 | 2.461 |
| `people` | 5.593 | 4.622 | 13.627 | `black money` | 730 | 383 |
| `bjp` | 5.081 | 4.017 | 14.410 | `prime minister` | 698 | 3.621 |
| `like` | 4.769 | 4.183 | 12.773 | `against modi` | 630 | 1.707 |

Quan sát Bảng 2.8 và Hình 6 cho thấy ngay cả sau khi lọc stopword, các từ và cụm từ chủ đề chính trị (`modi`, `india`, `bjp`, `narendra modi`) cùng từ phủ định (`not`) vẫn đạt tần suất thô rất cao ở cả lớp `1` lẫn lớp `0` (riêng một số cụm như `black money` hoặc `hate modi` nghiêng rõ hơn về lớp `1`). Vì vậy, chỉ nhìn tần suất thô không đủ để đánh giá khả năng phân biệt lớp của một từ khóa mà cần kiểm tra phân phối tương đối giữa hai lớp.

<!-- FIG:04_BAO_CAO/figures/fig_q2_unigrams_bigrams.png|Hình 6. Top 12 unigram và top 12 bigram đã lọc stopword (giữ từ phủ định) ở lớp Tiêu cực.|6.0 -->

## 2.8. Phân tích smoothed log-odds (`Q3`)
Nhằm khắc phục sự lấn át của các từ tần suất nền cao, nghiên cứu áp dụng biến thể `smoothed log-odds` (tham khảo Monroe et al., 2008) trên tập từ vựng có tổng tần suất tối thiểu `min_total = 20` (*c₁ + c₀ ≥ 20*). Với *c₁, c₀* là tần suất từ *w* ở lớp `1` và lớp `0`, *n₁ = ∑ c₁*, *n₀ = ∑ c₀*, hệ số làm mượt *α(w) = 0,01 × (c₁ + c₀) + 1,0* và *α₀ = ∑ α(w)*, điểm *z-score* được tính theo công thức:

$$lo(w) = \ln\!\left(\frac{c_1 + \alpha_w}{n_1 + \alpha_0 - c_1 - \alpha_w}\right) - \ln\!\left(\frac{c_0 + \alpha_w}{n_0 + \alpha_0 - c_0 - \alpha_w}\right), \qquad z = \frac{lo(w)}{\sqrt{\frac{1}{c_1 + \alpha_w} + \frac{1}{c_0 + \alpha_w}}}$$

Thước đo này chuẩn hóa chênh lệch tỷ lệ xuất hiện tương đối theo sai số chuẩn, giúp làm nổi bật những từ thực sự nghiêng về lớp Tiêu cực (Bảng 2.9 chọn 8 từ tiêu biểu trong danh sách 15 từ đứng đầu được minh họa ở Hình 7). Các từ đứng đầu như `poor`, `hate`, `fake`, `bad`, `wrong`, `failed`, `corrupt`, `stupid` đều là tính từ hoặc động từ đánh giá tiêu cực trực tiếp, có *z-score* từ `31,9` đến `53,6`.

| Từ vựng | Tần suất lớp 1 | Tần suất lớp 0 | Số bình luận lớp 1 | `log_odds` | `z_score` |
|---|---:|---:|---:|---:|---:|
| `poor` | 2.767 | 1.196 | 2.311 | 1,829 | 53,604 |
| `hate` | 2.379 | 467 | 2.069 | 2,589 | 52,519 |
| `fake` | 1.807 | 524 | 1.585 | 2,215 | 45,496 |
| `bad` | 1.477 | 624 | 1.324 | 1,850 | 39,314 |
| `wrong` | 1.535 | 745 | 1.433 | 1,715 | 38,923 |
| `failed` | 1.273 | 337 | 1.166 | 2,301 | 38,360 |
| `corrupt` | 1.193 | 521 | 1.059 | 1,818 | 35,108 |
| `stupid` | 878 | 185 | 825 | 2,518 | 31,949 |

Hình 7 minh họa 15 từ có liên kết mạnh nhất với lớp Tiêu cực theo `z-score`. Phương pháp này chỉ mô tả mức độ liên kết từ vựng quan sát được trên tập mẫu và không tách bỏ hoàn toàn ảnh hưởng của chủ đề chính trị, nhưng đã phân tách rõ nhóm từ mang sắc thái phê phán khỏi các từ khóa chủ đề chung.

<!-- FIG:04_BAO_CAO/figures/fig_1_4_top15_tu_dac_trung_log_odds.png|Hình 7. Top 15 từ vựng có liên hệ mạnh với lớp Tiêu cực theo biến thể smoothed log-odds + z-score.|5.6 -->

Ngoài ra, truy vấn `SQL_LOG_ODDS` chạy trên `sqlite3` trong bộ nhớ (đối chiếu khớp `11.333` từ với `pandas`, sai lệch `< 1e-9`) cho phép tìm các từ cùng nằm trong top `50` ở cả hai nền tảng Twitter và Reddit (Bảng 2.10 trình bày 8 từ tiêu biểu trong 26 từ chung thu được). Kết quả cho thấy các từ đánh giá tiêu cực cốt lõi như `hate`, `bad`, `fake`, `wrong`, `stupid`, `corrupt`, `poor` xuất hiện nhất quán ở cả hai nguồn dữ liệu.

| Từ chung | Hạng Twitter | Hạng Reddit | `z_twitter` | `z_reddit` |
|---|---:|---:|---:|---:|
| `hate` | 2 | 5 | 46,728 | 21,952 |
| `bad` | 9 | 3 | 32,093 | 22,331 |
| `fake` | 3 | 10 | 43,403 | 12,984 |
| `wrong` | 6 | 7 | 35,776 | 15,131 |
| `other` | 5 | 9 | 37,142 | 13,337 |
| `stupid` | 12 | 6 | 26,152 | 17,642 |
| `corrupt` | 8 | 16 | 32,988 | 12,017 |
| `poor` | 1 | 23 | 52,818 | 9,933 |

## 2.9. Tổng hợp đặc điểm chung của bình luận tiêu cực
Từ bốn phân tích `Q1–Q3` và `Q5`, đặc điểm chung của bình luận tiêu cực trong tập dữ liệu thể hiện qua ba điểm chính. Trước hết, lớp Tiêu cực tập trung nhiều từ ngữ phê phán và phủ nhận trực tiếp (`poor`, `hate`, `fake`, `bad`, `wrong`, `failed`, `corrupt`), được tách rõ khi xét tỷ lệ tương đối qua `smoothed log-odds`. Tiếp theo, các từ và cụm phủ định xuất hiện ở cả hai lớp (`not` xuất hiện trong `29,75%` mẫu lớp `1` và `21,60%` mẫu lớp `0` trên `Train`), nên không thể dựa vào luật đếm từ phủ định đơn lẻ mà cần kết hợp cụm từ (`n-gram`) và trọng số học từ dữ liệu. Cuối cùng, tỷ lệ nhãn Tiêu cực tăng theo nhóm độ dài (`29,13%` trên Twitter và `30,36%` trên Reddit ở nhóm từ `21` từ trở lên), trong khi các từ khóa chủ đề chính trị xuất hiện nhiều ở cả hai lớp nên cần được kiểm soát trọng số trong bước mô hình hóa.

---

# CHƯƠNG 3. XÂY DỰNG, SO SÁNH VÀ ĐÁNH GIÁ MÔ HÌNH

## 3.1. Thiết kế thực nghiệm và chia dữ liệu chống rò rỉ
Nếu chia ngẫu nhiên từng dòng bình luận, các câu gần giống nhau hoặc lặp lại một phần cụm từ rất dễ rơi vào cả `Train` lẫn `Validation`/`Test`, làm kết quả đánh giá bị lạc quan giả tạo. Để ngăn rò rỉ dạng này, `195.898` dòng sạch được gom nhóm theo chữ ký từ vựng `near_sig`, gắn nhãn đại diện (`rep_label`) và nguồn đại diện (`rep_source`) đầu tiên của mỗi nhóm, rồi chia phân tầng `70 / 15 / 15` theo `(rep_label, rep_source)` với `SEED = 42` (Bảng 3.1). Kết quả kiểm tra xác nhận `0` trùng lặp `token_key` và `near_sig` giữa ba tập con nội miền cũng như với hai bộ `Sentiment140` (`359/359` và `498/498` mẫu hợp lệ); phạm vi kiểm tra này giới hạn ở trùng lặp từ vựng theo hai khóa trên và chưa loại trừ hoàn toàn các dạng trùng lặp chủ đề hoặc ngữ nghĩa rộng hơn.

| Tập dữ liệu | Số dòng | Tỷ lệ chia (%) | Nhãn 0 (Không tiêu cực) | Nhãn 1 (Tiêu cực) | Tỷ lệ nhãn 1 (%) |
|---|---:|---:|---:|---:|---:|
| `Train` | 137.172 | 70,02% | 106.980 | 30.192 | 22,01% |
| `Validation` | 29.356 | 14,99% | 22.882 | 6.474 | 22,05% |
| `Test` | 29.370 | 14,99% | 22.903 | 6.467 | 22,02% |

## 3.2. Cross Validation và lựa chọn cấu hình TF-IDF
Để lựa chọn cấu hình biểu diễn văn bản phù hợp mà không làm rò rỉ từ điển đánh giá, bốn phương án `TF-IDF` được so sánh bằng `5-fold StratifiedGroupKFold` (gom nhóm theo `near_sig`, `0` trùng lặp nhóm giữa train/val ở mọi fold), trong đó bộ trích xuất được fit độc lập bên trong từng fold (`CV_FOLD_MATS`) và chấm bằng `Average Precision (AP)`.

| Cấu hình TF-IDF | Đặc trưng & N-gram | Giới hạn chiều | CV AP (Mean ± SD) | Thời gian (s) | Quyết định |
|---|---|---:|---:|---:|---|
| `word_plus_char_wb_40k` | `word (1,2)` 20k + `char_wb (2,5)` 20k | 40.000 | **0,9017 ± 0,0038** | 261,88 | **Được chọn** |
| `word_40k_sublinear` | `word (1,2)`, `sublinear_tf=True` | 40.000 | 0,8837 ± 0,0047 | 66,12 | Không chọn |
| `word_40k_rawtf` | `word (1,2)`, `sublinear_tf=False` | 40.000 | 0,8814 ± 0,0047 | 69,52 | Không chọn |
| `word_100k_sublinear` | `word (1,2)`, `sublinear_tf=True` | 100.000 | 0,8772 ± 0,0053 | 70,59 | Không chọn |

Số liệu trong Bảng 3.2 và Hình 8 cho thấy việc tăng từ `40.000` lên `100.000` đặc trưng từ đơn thuần không cải thiện mà còn giảm nhẹ `CV AP` (`0,8837` xuống `0,8772`). Ngược lại, cấu hình kết hợp `word_plus_char_wb_40k` đạt `CV AP = 0,9017 ± 0,0038`, tăng `+0,0180` so với nhánh từ tốt nhất; kết quả này phù hợp với giả thuyết rằng chuỗi ký tự con `char_wb` giúp mô hình nắm bắt thêm biến thể hình thái và lỗi chính tả trên mạng xã hội. Lưu ý rằng vòng chọn TF-IDF sử dụng bộ phân loại tham chiếu cố định `Logistic Regression (L2, C = 1,0)` nên `CV AP = 0,9017` thấp hơn mức `0,9477` ở Bảng 3.5 khi mô hình được tinh chỉnh sang phạt `L1, C = 2,0`. Dù thời gian trích xuất dài hơn (`261,88s`), cấu hình `word_plus_char_wb_40k` được chọn làm không gian đặc trưng chung cho toàn bộ các mô hình học máy.

<!-- FIG:04_BAO_CAO/figures/fig_tfidf_cv_comparison.png|Hình 8. So sánh Average Precision (AP) qua 5-fold StratifiedGroupKFold của 4 cấu hình TF-IDF.|5.8 -->

## 3.3. Xử lý mất cân bằng lớp và lựa chọn ngưỡng
Trước tình trạng lớp Tiêu cực chỉ chiếm `22,01%` ở tập `Train`, trên cấu hình thử nghiệm `Logistic Regression L1, C = 1,0`, ngưỡng mặc định `0,5` thiên về lớp đa số và làm giảm mạnh `Recall`. Năm phương án xử lý mất cân bằng được thử nghiệm trên cấu hình cố định này (tách biệt với `C = 2,0` của mô hình cuối), trong đó mọi thao tác lấy mẫu lại chỉ tác động trên `Train` (Bảng 3.3).

| Phương án | Cơ chế tác động | Số mẫu Train | Ngưỡng Val | Precision | Recall | F1 Val | Average Precision (AP) | Thời gian (s) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **2. Tự nhiên + Tối ưu ngưỡng** | Thay đổi quy tắc quyết định | 137.172 | 0,3534 | 0,8960 | 0,9299 | **0,9126** | 0,9498 | 6,51 |
| 5. Random Oversampling (1:1) | Tăng mẫu lớp 1 trong Train | 213.960 | 0,5708 | 0,8888 | 0,9356 | 0,9116 | **0,9501** | 14,01 |
| 3. `class_weight=balanced` | Thay đổi trọng số hàm mất mát | 137.172 | 0,6287 | 0,8939 | 0,9277 | 0,9105 | 0,9475 | 10,12 |
| 1. Tự nhiên (ngưỡng 0,5) | Giữ nguyên phân bố & ngưỡng | 137.172 | 0,5000 | **0,9266** | 0,8574 | 0,8907 | 0,9498 | 7,10 |
| 4. Random Undersampling (1:1) | Giảm mẫu lớp 0 trong Train | 60.384 | 0,5550 | 0,8496 | 0,9320 | 0,8889 | 0,9288 | 2,89 |

Như thể hiện ở Hình 9, việc giữ nguyên phân bố tự nhiên và điều chỉnh ngưỡng trên `Validation` đạt `F1 = 0,9126` với thời gian `6,51s`, nhỉnh hơn nhẹ so với Random Oversampling (`0,9116`) và `class_weight=balanced` (`0,9105`), đồng thời tránh làm biến dạng phân bố lớp huấn luyện hay mất thông tin như Undersampling (`0,8889`). Kết luận này được rút ra trên cấu hình `LR L1, C = 1,0` (với xác suất đầu ra chưa qua hiệu chỉnh *calibration*), và là cơ sở để ưu tiên giữ phân bố tự nhiên kết hợp tối ưu ngưỡng trong bước so sánh mô hình chính.

<!-- FIG:04_BAO_CAO/figures/fig_balancing_comparison.png|Hình 9. So sánh 5 phương án xử lý mất cân bằng lớp và tối ưu ngưỡng trên Validation (LR L1, C=1.0).|6.0 -->

## 3.4. Huấn luyện, tinh chỉnh siêu tham số và so sánh thực nghiệm L1 vs L2
Các mô hình được đánh giá trên cùng tập `Validation` (`29.356` mẫu) và cùng bộ chỉ số, nhưng sử dụng ngân sách tinh chỉnh khác nhau tùy đặc thù chi phí tính toán: `Logistic Regression`, `LinearSVC` và `Multinomial Naive Bayes` dùng `5-fold StratifiedGroupKFold` tối ưu theo `AP`, trong khi `Random Forest` và `MLP` dùng lưới 3 cấu hình trên `Validation` (`MLP` bật `early_stopping=True` với 10% tách nội bộ ngẫu nhiên chưa kiểm soát `near_sig`, `max_iter=25`). Riêng `LinearSVC` áp dụng ngưỡng hội tụ khác nhau giữa `L1` (`tol=1e-1, max_iter=120`) và `L2` (`tol=5e-3, max_iter=1000`). Bảng 3.4 tổng hợp cấu hình tốt nhất của từng thuật toán.

| Mô hình | Nhóm | Phương pháp tinh chỉnh | Cấu hình tốt nhất |
|---|---|---|---|
| `Logistic Regression` | Đã học | 5-fold CV (`AP`) | `l1_ratio=1.0, C=2.0, class_weight=None` (`n_iter_=[7]`) |
| `Linear SVM (LinearSVC)` | Đã học | 5-fold CV (`AP`) | `penalty='l1', C=1.0, class_weight=None` (`n_iter_=34`) |
| `MLP (ANN)` | Đã học | Tìm kiếm trên Validation (3 cấu hình) | `hidden_layer_sizes=(128,), alpha=0.001, max_iter=25` |
| `Random Forest` | Đã học | Tìm kiếm trên Validation (3 cấu hình) | `n_estimators=120, max_depth=50, min_samples_leaf=2` |
| `Naive Bayes` | Bổ sung | 5-fold CV (`AP`) | `MultinomialNB, alpha=0.05` |

Một lựa chọn thiết kế cần kiểm chứng đối với mô hình tuyến tính trên `40.000` đặc trưng `TF-IDF` là dạng điều chuẩn `L1` hay `L2`. Bảng 3.5 và Hình 10 đối chiếu trực tiếp hai dạng phạt này trên cả `Logistic Regression` và `LinearSVC`.

| Cấu hình (`So sánh thực nghiệm L1 và L2`) | Giá trị `C` tối ưu (5-fold CV) | CV AP (Mean ± SD) | Val F1 | Hệ số khác 0 | Top 100 thuộc VADER (tham chiếu) |
|---|---:|---|---:|---:|---:|
| `LogisticRegression L1` | 2,0 | 0,9477 ± 0,0027 | **0,9185** | 4.766 / 40.000 | 71 / 100 |
| `LogisticRegression L2` | 5,0 | 0,9222 ± 0,0031 | 0,8720 | 40.000 / 40.000 | 61 / 100 |
| `LinearSVC L1` | 1,0 | **0,9494 ± 0,0022** | 0,9176 | 10.696 / 40.000 | 69 / 100 |
| `LinearSVC L2` | 1,0 | 0,9296 ± 0,0028 | 0,8821 | 40.000 / 40.000 | 59 / 100 |

Kết quả cho thấy trong phạm vi cấu hình và ngân sách hội tụ đã khảo sát, điều chuẩn `L1` tạo nghiệm thưa gọn hơn (`4.766 / 40.000` hệ số khác `0` với `Logistic Regression`, `10.696 / 40.000` với `LinearSVC`, so với `40.000 / 40.000` ở `L2`) và đạt `Validation F1` cao hơn `L2` (`+0,0465` với `Logistic Regression` và `+0,0355` với `LinearSVC`). Tuy nhiên, không suy diễn mọi đặc trưng bị đưa về `0` đều là nhiễu, cũng như không khẳng định `L2` không bao giờ có thể tạo hệ số bằng `0` trong mọi bài toán. Việc số vòng lặp thực tế dừng sớm trước `max_iter` chỉ phản ánh thuật toán đã thỏa tiêu chí dừng `tol`, còn cột `Top 100 thuộc VADER` lấy từ tệp kết quả đã lưu để tham khảo thêm (mã trích xuất Top 100 không nằm trong notebook hiện tại nên không dùng để suy diễn công cụ gán nhãn gốc).

<!-- FIG:04_BAO_CAO/figures/fig_l1_l2_comparison.png|Hình 10. So sánh thực nghiệm phạt L1 và L2 trên Logistic Regression và LinearSVC.|5.8 -->

## 3.5. Lựa chọn ngưỡng quyết định trên Validation
Trên `29.356` mẫu `Validation`, việc hạ ngưỡng quyết định của `Logistic Regression (L1, C = 2,0)` từ mốc mặc định `0,5000` xuống `0,3631` giúp tăng `Recall` lớp Tiêu cực trong khi vẫn duy trì `Precision` trên `0,90`, đưa `F1` đạt cực đại `0,9185` (Hình 11). Vì `predict_proba` chưa qua hiệu chỉnh xác suất, ngưỡng `0,3631` được hiểu như điểm cắt tối ưu hóa `F1` cho bộ phân loại nhị phân trên tập dữ liệu nghiên cứu.

<!-- FIG:04_BAO_CAO/figures/fig_threshold_tradeoff.png|Hình 11. Đường đánh đổi Precision, Recall và F1 lớp Tiêu cực theo ngưỡng quyết định trên Validation.|5.8 -->

## 3.6. Bảng xếp hạng Validation, lựa chọn mô hình và Bootstrap
Tổng hợp kết quả xếp hạng trên `29.356` mẫu `Validation` được trình bày trong Bảng 3.6 và trực quan hóa ở Hình 12. Hai mô hình tuyến tính điều chuẩn `L1` là `Logistic Regression` (`F1 = 0,9185`) và `LinearSVC` (`F1 = 0,9176`) đạt kết quả cao hơn rõ rệt so với nhóm còn lại gồm `MLP` (`0,8503`), `Random Forest` (`0,7142`), `Naive Bayes` (`0,6741`), `VADER` (`0,5028`) và `Pre-trained Twitter-RoBERTa` (`0,4935`).

| Mô hình | Loại | F1 CV ± SD | F1 Val | Precision | Recall | Average Precision (AP) | Ngưỡng | Thời gian (s) |
|---|---|---|---:|---:|---:|---:|---:|---:|
| **Logistic Regression** | Đã học | 0,8950 ± 0,0033 | **0,9185** | **0,9082** | **0,9291** | 0,9539 | 0,3631 | 364,51 |
| Linear SVM (`LinearSVC`) | Đã học | **0,9020 ± 0,0021** | 0,9176 | 0,9073 | 0,9282 | **0,9545** | -0,1678* | 684,97 |
| MLP (`ANN`) | Đã học | — | 0,8503 | 0,8407 | 0,8601 | 0,9228 | 0,3589 | 793,14 |
| Random Forest | Đã học | — | 0,7142 | 0,6582 | 0,7807 | 0,7632 | 0,2703 | 362,73 |
| Naive Bayes (`MultinomialNB`) | Bổ sung | 0,6580 ± 0,0052 | 0,6741 | 0,6443 | 0,7068 | 0,7375 | 0,3858 | 17,36 |
| VADER (lexicon) | Tham chiếu | — | 0,5028 | 0,4251 | 0,6154 | 0,4282 | 0,0000 | 0,00 |
| Pre-trained Twitter-RoBERTa | Mở rộng | — | 0,4935 | 0,3844 | 0,6892 | 0,4538 | 0,4790 | 1.691,80 |
| Majority (all 0) | Tham chiếu | — | 0,0000 | 0,0000 | 0,0000 | 0,2205 | — | 0,00 |

*Ghi chú: Giá trị `F1 CV ± SD` được tính tại ngưỡng mặc định (`0,5` đối với `predict_proba` và `0,0` đối với `decision_function`) trước bước tối ưu ngưỡng trên `Validation`. Ngưỡng `-0,1678` của `LinearSVC` tính trên `decision_function`. Cột `Thời gian (s)` của các mô hình học máy là tổng thời gian tinh chỉnh và huấn luyện mô hình cuối (`Random Forest` thấp hơn `Logistic Regression` do chỉ chạy lưới 3 cấu hình), còn `1.691,80s` của `RoBERTa` là thời gian suy luận trên CPU nên không so sánh trực tiếp với thời gian huấn luyện.*

<!-- FIG:04_BAO_CAO/figures/fig_3_1_xep_hang_mo_hinh_validation.png|Hình 12. Xếp hạng mô hình trên tập Validation theo F1 lớp 1 và Average Precision (AP).|6.0 -->

Để kiểm tra độ ổn định của thứ hạng trên `Validation`, nghiên cứu thực hiện `Paired Bootstrap` (`n = 1.000`, `seed = 42`) so sánh `Logistic Regression` với từng mô hình còn lại (Bảng 3.7 và Hình 13).

| So sánh ghép cặp trên Validation (`Paired Bootstrap n = 1.000, seed = 42`) | Chênh lệch trung bình (`LR − Mô hình`) | Bootstrap 95% CI | Khoảng tin cậy loại trừ 0 |
|---|---:|---|---|
| `Logistic Regression vs Linear SVM (LinearSVC)` | +0,0008 | `[-0,0020; +0,0036]` | Không |
| `Logistic Regression vs MLP (ANN)` | +0,0683 | `[+0,0628; +0,0737]` | Có |
| `Logistic Regression vs Random Forest` | +0,2042 | `[+0,1960; +0,2122]` | Có |
| `Logistic Regression vs Naive Bayes` | +0,2446 | `[+0,2357; +0,2537]` | Có |
| `Logistic Regression vs VADER (lexicon)` | +0,4155 | `[+0,4056; +0,4256]` | Có |
| `Logistic Regression vs Majority (all 0)` | +0,9184 | `[+0,9139; +0,9229]` | Có |

Theo quy tắc lựa chọn mô hình đã thiết lập, khi chênh lệch `F1 (Val)` giữa hai mô hình dẫn đầu nhỏ hơn `0,005` và khoảng tin cậy `Paired Bootstrap 95% CI` chứa `0`, hệ thống ưu tiên `Logistic Regression` nhờ khả năng xuất xác suất `predict_proba` trực tiếp. Trên thực tế, chênh lệch quan sát giữa `Logistic Regression` (`0,9185`) và `LinearSVC` (`0,9176`) là `+0,0009`, với trung bình `Bootstrap` ghép cặp `+0,0008` (`95% CI [-0,0020; +0,0036]` chứa `0`, tức chưa có bằng chứng rõ về khác biệt hiệu năng trên `Validation`). Đối với năm mô hình và mốc còn lại được kiểm định trong Bảng 3.7 (`MLP`, `Random Forest`, `Naive Bayes`, `VADER` và `Majority`), khoảng tin cậy `95% CI` của hiệu `F1` đều loại trừ `0` theo chiều có lợi cho `Logistic Regression` (`Pre-trained Twitter-RoBERTa` không nằm trong bảng kiểm định Bootstrap này). Vì vậy, `Logistic Regression (L1, C = 2,0)` với ngưỡng `0,3631` được chọn làm mô hình triển khai chính thức.

<!-- FIG:04_BAO_CAO/figures/fig_bootstrap_ci.png|Hình 13. Khoảng tin cậy Bootstrap 95% của chênh lệch F1 Validation giữa Logistic Regression và các mô hình đối chứng.|5.8 -->

## 3.7. Đánh giá hậu nghiệm trên Test (`29.370` mẫu)
Sau khi khóa lựa chọn mô hình từ `Validation`, `Logistic Regression (L1, C = 2,0)` được đánh giá hậu nghiệm trên `29.370` mẫu `Test` (Bảng 3.8). Kết quả trên `Test` duy trì sự ổn định rất sát với `Validation`: `F1 = 0,9164` (`[0,9116; 0,9211]`), `Precision = 0,9086`, `Recall = 0,9242`, `Average Precision = 0,9554` và `ROC-AUC = 0,9823`.

| Chỉ số trên Test (`29.370` mẫu) | Giá trị | Bootstrap 95% CI | Ý nghĩa |
|---|---:|---|---|
| Accuracy | 0,9629 | — | Tỷ lệ dự đoán đúng tổng thể (`28.279 / 29.370`) |
| Balanced Accuracy | 0,9490 | — | Trung bình độ nhạy hai lớp |
| Specificity (lớp 0) | 0,9738 | — | Tỷ lệ nhận đúng bình luận Không tiêu cực (`22.302 / 22.903`) |
| Precision (lớp 1) | 0,9086 | `[0,9020; 0,9158]` | Tỷ lệ chính xác khi dự đoán Tiêu cực (`5.977 / 6.578`) |
| Recall (lớp 1) | 0,9242 | `[0,9181; 0,9305]` | Tỷ lệ bao phủ các mẫu Tiêu cực thực tế (`5.977 / 6.467`) |
| **F1 (lớp 1)** | **0,9164** | **`[0,9116; 0,9211]`** | **Trung bình điều hòa Precision và Recall lớp 1** |
| **Average Precision (AP)** | **0,9554** | **`[0,9514; 0,9592]`** | **Độ chính xác trung bình trên đường cong PR** |
| ROC-AUC | 0,9823 | `[0,9806; 0,9839]` | Diện tích dưới đường cong ROC |

Ma trận nhầm lẫn trên `Test` (Hình 14) ghi nhận `22.302` dự đoán đúng lớp `0`, `5.977` dự đoán đúng lớp `1`, cùng `601` dương tính giả (`FP`) và `490` âm tính giả (`FN`). Đường cong Precision–Recall (Hình 15) cho thấy điểm hoạt động tại ngưỡng `0,3631` đạt mức cân bằng phù hợp giữa độ chính xác và độ phủ lớp Tiêu cực. Cần lưu ý rằng tập `Test` đã được tiếp xúc qua các vòng nghiên cứu trước đó nên kết quả này mang ý nghĩa đánh giá hậu nghiệm chứ không đại diện cho một tập holdout chưa từng tiếp xúc.

<!-- FIG:04_BAO_CAO/figures/fig_3_2_ma_tran_nham_lan_test.png|Hình 14. Ma trận nhầm lẫn trên Test (29.370 mẫu): TN=22.302, FP=601, FN=490, TP=5.977.|5.2 -->

<!-- FIG:04_BAO_CAO/figures/fig_3_3_pr_curve_test.png|Hình 15. Đường cong Precision–Recall trên Test (AP = 0,9554) kèm điểm hoạt động tại ngưỡng 0,3631 và mức nền ngẫu nhiên 0,2202.|5.6 -->

## 3.8. Phân tích lỗi dự đoán trên tập Test
Nhằm tìm hiểu đặc điểm của `1.091` trường hợp dự đoán sai trên tập `Test` (`3,71%` tổng số mẫu), toàn bộ lỗi được phân thành bốn nhóm loại trừ lẫn nhau theo thứ tự ưu tiên cố định: `(1) Điểm số gần ngưỡng` (`±0,08` quanh `0,3631`) → `(2) Có từ phủ định` → `(3) Văn bản từ 25 từ` → `(4) Nhóm khác / chưa phân loại`. Theo quy tắc ưu tiên này, một bình luận vừa chứa từ phủ định vừa có điểm số sát ngưỡng sẽ được xếp vào nhóm `(1)` trước; do đó tỷ lệ `36,57%` của nhóm phủ định phản ánh phần lỗi rơi vào nhóm theo thứ tự ưu tiên trên chứ không phải tổng số mọi lỗi có chứa từ phủ định.

| Nhóm lỗi (theo thứ tự ưu tiên loại trừ) | FP | FN | Tổng số lỗi | Tỷ lệ / 1.091 lỗi |
|---|---:|---:|---:|---:|
| `Điểm số gần ngưỡng` (`±0,08` quanh `0,3631`, ưu tiên 1) | 117 | 125 | 242 | 22,18% |
| `Có từ phủ định` (ưu tiên 2) | 222 | 177 | 399 | 36,57% |
| `Văn bản từ 25 từ` (ưu tiên 3) | 129 | 84 | 213 | 19,52% |
| `Nhóm khác / chưa phân loại` (ưu tiên 4) | 133 | 104 | 237 | 21,72% |
| **Tổng cộng** | **601** | **490** | **1.091** | **100,00%** |

Như minh họa ở Hình 16 và các ví dụ cụ thể trong Bảng 3.10, các trường hợp dự đoán sai có những đặc điểm quan sát được điển hình như: bình luận ngắn chứa từ phủ định (`not shocking true`), bình luận dài từ `25` từ trở lên chứa các từ có hệ số dương trong mô hình (`poor`, `hatred`), hoặc các câu có xác suất dự đoán nằm sát ranh giới `0,3631` (`0,2836`). Cần phân biệt hệ số mô hình (`w`) với mức đóng góp thực tế của từng đặc trưng vào hàm quyết định (`w × x` sau khi nhân giá trị TF-IDF); do chưa phân rã đóng góp riêng lẻ cho từng mẫu, các từ có hệ số dương trong Bảng 3.10 chỉ được ghi nhận như đặc điểm quan sát chứ không kết luận nguyên nhân trực tiếp dẫn tới dự đoán sai.

<!-- FIG:04_BAO_CAO/figures/fig_error_groups.png|Hình 16. Phân bố 4 nhóm lỗi mô tả trên tập Test theo thứ tự ưu tiên loại trừ.|5.6 -->

| Văn bản mẫu | Nhãn tham chiếu | Dự đoán | Score | Nhóm lỗi | Đặc điểm quan sát |
|---|---:|---:|---:|---|---|
| `strange that you can not see politicizing asat modi...` | 1 | 0 | 0,2836 | Điểm số gần ngưỡng | Cách ngưỡng `0,3631` chỉ `0,0796` (`<= 0,08`) |
| `not shocking true` | 0 | 1 | 1,0000 | Có từ phủ định | Chứa `not` và nằm xa ngưỡng quyết định |
| `rahul for love affection modi for hatred violence...` | 0 | 1 | 0,9819 | Văn bản từ 25 từ | Văn bản dài `>= 25` từ, có xuất hiện các từ mang hệ số dương (`poor`: `+19,02`, `hatred`: `+0,82`) |
| `ozzie fucking vivid` | 0 | 1 | 1,0000 | Nhóm khác / chưa phân loại | `< 25` từ, không thuộc danh sách phủ định, xa ngưỡng |

## 3.9. Thực nghiệm Twitter-RoBERTa và đánh giá ngoài miền trên Sentiment140
Để kiểm chứng khoảng cách giữa mô hình tuyến tính học trên miền chính trị với một mô hình Transformer tiền huấn luyện trên tweet đa chủ đề, mô hình `Pre-trained Twitter-RoBERTa` được chạy suy luận trực tiếp trên CPU mà không tinh chỉnh thêm trên dữ liệu đề tài (`batch_size=32`, pilot `1.000` mẫu mất `65,99s`). Trên tập `Validation` nội miền, mô hình này chỉ đạt `F1 = 0,4935` tại ngưỡng `0,4790` (`Test F1 = 0,4937`), thấp hơn nhiều so với `Logistic Regression` nên không được chọn triển khai cho bài toán nội miền.

Tuy nhiên, kết quả giữa hai mô hình đảo chiều trên bộ tweet thực tế gán nhãn thủ công `Sentiment140` (`testdata.manual.2009.06.14.csv`, Go et al., 2009). Nghiên cứu phân tách rõ ba phiên bản của bộ kiểm thử này: Tập A gồm đầy đủ `498` câu thô (`177` Negative, `139` Neutral, `182` Positive); Tập B gồm `359` câu thô được lọc từ Tập A sau khi bỏ lớp Neutral; và Tập C (`sentiment140_test.csv`) gồm `359` câu đã tiền xử lý sẵn, khớp nhãn với Tập B nhưng không hoàn toàn giống văn bản thô (`358/359` câu khớp sau chuẩn hóa).

Để bảo đảm đánh giá ngoài miền không bị tối ưu hóa theo tập kiểm thử, nghiên cứu giữ nguyên ngưỡng quyết định đã lựa chọn trên `Validation` nội miền: `0,3631495` đối với `Logistic Regression` và `0,478956` đối với `Pre-trained Twitter-RoBERTa`. Các ngưỡng này được áp dụng trực tiếp trên `Sentiment140`, không tìm kiếm lại ngưỡng tối ưu trên Tập A hoặc Tập B.

| Mô hình | Tập dữ liệu | N | Precision | Recall | F1 | Average Precision (AP) | ROC-AUC |
|---|---|---:|---:|---:|---:|---:|---:|
| Logistic Regression (Baseline) | Tập A (498 đầy đủ) | 498 | 0,7732 | 0,4237 | 0,5474 | 0,6659 | 0,7291 |
| **Pre-trained Twitter-RoBERTa** | Tập A (498 đầy đủ) | 498 | **0,9408** | **0,8079** | **0,8693** | **0,9437** | **0,9649** |
| Logistic Regression (Baseline) | Tập B (359, lọc từ Tập A) | 359 | 0,8523 | 0,4237 | 0,5660 | 0,8120 | 0,8129 |
| **Pre-trained Twitter-RoBERTa** | Tập B (359, lọc từ Tập A) | 359 | **0,9662** | **0,8079** | **0,8800** | **0,9710** | **0,9741** |

Như thể hiện trong Bảng 3.11, Hình 17, Hình 18 và ma trận nhầm lẫn nhị phân ở Hình 19, `Pre-trained Twitter-RoBERTa` vượt `Logistic Regression` tới `+0,3219` `F1` trên Tập A (`95% CI [0,2604; 0,3889]`) và `+0,3140` trên Tập B (`95% CI [0,2482; 0,3830]`); kết quả ghi nhận thêm trên Tập C cũng cho xu hướng tương tự (`0,8731` so với `0,5627`). Trong khi đó, `Logistic Regression` tuy giữ được `Precision` khá cao (`0,7732` trên Tập A) nhưng `Recall` giảm xuống `0,4237`, bỏ sót `102` trong `177` mẫu Tiêu cực. Kết quả này gợi ý rằng các đặc trưng học được từ miền chính trị có thể chưa bao phủ đầy đủ những cách diễn đạt tiêu cực phổ biến trong tweet đời thường.

<!-- FIG:04_BAO_CAO/figures/fig_s140_comparison.png|Hình 17. So sánh Logistic Regression (Baseline) và Pre-trained Twitter-RoBERTa trên Sentiment140 Tập A (498) và Tập B (359).|6.0 -->

<!-- FIG:04_BAO_CAO/figures/fig_s140_pr_roc.png|Hình 18. Đường cong Precision–Recall (AP) và ROC trên Sentiment140 Tập A (498 mẫu).|6.0 -->

<!-- FIG:04_BAO_CAO/figures/fig_s140_cm.png|Hình 19. Ma trận nhầm lẫn nhị phân 2 × 2 của Logistic Regression (Baseline) và Pre-trained Twitter-RoBERTa trên Sentiment140 Tập A (498 mẫu).|5.6 -->

Khi đánh giá theo đúng bài toán phân loại 3 lớp gốc của `Twitter-RoBERTa` (`argmax` trên `Negative / Neutral / Positive`) trên Tập A (Bảng 3.12), mô hình đạt `macro F1 = 0,8657` và nhận diện cân bằng cả ba sắc thái cảm xúc (`0,8761` cho Negative, `0,8403` cho Neutral và `0,8806` cho Positive).

| Lớp / Trung bình | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| `Negative (0)` | 0,9416 | 0,8192 | 0,8761 | 177 |
| `Neutral (2)` | 0,8121 | 0,8705 | 0,8403 | 139 |
| `Positive (4)` | 0,8513 | 0,9121 | 0,8806 | 182 |
| `macro avg` | 0,8683 | 0,8673 | 0,8657 | 498 |
| `weighted avg` | 0,8724 | 0,8675 | 0,8678 | 498 |

*Ghi chú: Các mã `0`, `2` và `4` trong ngoặc là nhãn gốc của Sentiment140; đầu ra ba lớp của RoBERTa (`0: Negative`, `1: Neutral`, `2: Positive`) được ánh xạ tương ứng sang các mã này trước khi đối chiếu với nhãn tham chiếu.*

Sự đảo chiều hiệu năng quan sát được giữa miền chính (`LR 0,9185` vs `RoBERTa 0,4935`) và `Sentiment140` (`LR 0,5474` vs `RoBERTa 0,8693`) cho thấy hiệu năng mô hình chịu tác động đồng thời của độ lệch miền dữ liệu (*Domain Shift*: khác biệt phân bố chủ đề và từ vựng giữa bình luận chính trị với tweet đời thường) và độ lệch ngữ nghĩa/quy ước nhãn (*Label Shift / Label Semantics*: khác biệt giữa nhãn proxy từ điển với nhãn cảm xúc do con người gán). Thiết kế thực nghiệm hiện tại chưa định lượng tách biệt mức đóng góp riêng rẽ của từng yếu tố.

## 3.10. Thực nghiệm mở rộng đa miền
Từ phát hiện sụt giảm `Recall` của `Logistic Regression` trên tweet đời thường, nghiên cứu đặt câu hỏi liệu việc trộn thêm dữ liệu từ `sentiment140_train.csv` vào tập huấn luyện có giúp mô hình tuyến tính tổng quát hóa tốt hơn mà vẫn giữ vững chất lượng trên miền chính hay không. Để tạo tập đánh giá cho miền đời thường mà không rò rỉ dữ liệu, nghiên cứu làm sạch `sentiment140_train.csv`, loại bỏ toàn bộ bản ghi trùng khóa hoặc trùng chữ ký gần đúng (`near_sig`) với tập chính và `sentiment140_test.csv`, lấy mẫu phân tầng `82.000` dòng (`random_state = 42`), rồi chia `70 / 15 / 15` theo nhóm `near_sig` thành phần huấn luyện bổ sung, tập `Validation` miền đời thường và tập `Test` miền đời thường. Cần lưu ý rằng nhãn tham chiếu của phần `Validation` miền đời thường này là **nhãn tự động dựa trên biểu tượng cảm xúc** của `sentiment140_train.csv`, không phải nhãn thủ công của con người như Tập A/B (`498`/`359` mẫu); do đó mức tăng `F1` trên tập này không đồng nghĩa với việc tăng tương ứng độ chính xác theo nhãn con người.

Thí nghiệm khảo sát ba tỷ lệ trộn `r ∈ {0,1; 0,2; 0,4}` (tỷ lệ mẫu miền đời thường bổ sung so với `Train` chính trị) và chọn tỷ lệ có `F1` trên tập `Validation` gộp cao nhất, đồng thời áp dụng quy tắc ưu tiên `r` nhỏ hơn khi chênh lệch `F1` gộp nằm trong phạm vi `0,002` (Bảng 3.13 và Hình 20).

| Tỷ lệ `r` | Mẫu miền đời thường (`Train`) | Giá trị `C` tối ưu | Ngưỡng Validation gộp | F1 trên tập Validation gộp | F1 trên Validation chính trị | F1 trên Validation miền đời thường | Tăng miền đời thường vs Cũ | Trạng thái kiểm định Bootstrap 95% |
|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **0,2 (chọn)** | 27.434 | 1,0 | 0,3161 | **0,8097** | 0,8659 | 0,7519 | +0,2954 | Có ý nghĩa (cờ Boolean `True`) |
| 0,1 | 13.717 | 1,0 | 0,3153 | 0,8064 | 0,8862 | 0,7237 | +0,2670 | Có ý nghĩa (cờ Boolean `True`) |
| 0,4 | 54.869 | 1,0 | 0,3393 | 0,7989 | 0,8236 | 0,7740 | +0,3173 | Có ý nghĩa (cờ Boolean `True`) |

Cấu hình `r = 0,2` đạt `F1` trên tập `Validation` gộp cao nhất (`0,8097`) nên được đưa vào kiểm tra theo bộ ba điều kiện tuyển chọn đa miền trên `Validation` (Bảng 3.14). Mặc dù mô hình đa miền giúp `F1` trên miền đời thường tăng thêm `+0,2953` (trung bình Bootstrap `+0,2954`, cờ kiểm định Bootstrap `95%` lưu trạng thái `True`, thỏa điều kiện A) và nâng `F1` trên tập `Validation` gộp từ `0,7330` (đọc từ tệp `binary_multidomain_comparison.csv`) lên `0,8097` (thỏa điều kiện C), hiệu năng trên miền chính trị lại giảm `-0,0526` (`0,9185` xuống `0,8659`), vượt quá ngưỡng suy giảm tối đa cho phép là `0,01` (không đạt điều kiện B).

| Điều kiện (`Quy tắc lựa chọn A/B/C` trên Validation) | Baseline cũ | Mô hình mới (`r=0,2`) | Chênh lệch / Ngưỡng | Trạng thái |
|---|---:|---:|---|---|
| **(A)** Tăng `F1` Validation miền đời thường & kiểm định Bootstrap `95%` | 0,4566 | 0,7519 | Quan sát `+0,2953`, Bootstrap `+0,2954` (trạng thái kiểm định `95%`: cờ Boolean `True`*) | **ĐẠT (`True`)** |
| **(B)** `F1` Validation chính trị giảm `<= 0,01` | 0,9185 | 0,8659 | `-0,0526` (yêu cầu `>= 0,9085`) | **KHÔNG ĐẠT (`False`)** |
| **(C)** `F1` Validation gộp `>=` cũ | 0,7330 | 0,8097 | `+0,0767` (từ `binary_multidomain_comparison.csv`) | **ĐẠT (`True`)** |

*Ghi chú: Tệp kết quả lưới tỷ lệ `r` (`binary_multidomain_r_grid.csv`) chỉ lưu cờ Boolean xác nhận trạng thái kiểm định Bootstrap `95%` mà không lưu cận dưới và cận trên dạng số, nên báo cáo không suy diễn khoảng tin cậy số học. Giá trị `F1` Validation gộp cũ `0,7330` được đọc từ tệp `binary_multidomain_comparison.csv`. Do các tệp kết quả đã lưu không ghi tách riêng số mẫu của tập `Validation` miền đời thường và `Validation` gộp (chỉ lưu `29.356` mẫu `Validation` nội miền), báo cáo không tự suy diễn số mẫu cụ thể cho hai phần này.*

Do không thỏa đồng thời cả ba điều kiện trên `Validation`, mô hình đa miền không được lựa chọn để triển khai và `Logistic Regression` miền chính tiếp tục được giữ lại (tập chia nội miền hiện chỉ lưu `29.356` mẫu chính trị; số mẫu gộp ghi nhận theo nhật ký thực nghiệm đa miền). Đối chiếu hậu nghiệm trên `Test` xác nhận cùng sự đánh đổi hai miền: `Test political` giảm từ `0,9164` xuống `0,8628`, còn `Test general` tăng từ `0,4336` lên `0,7469`.

<!-- FIG:04_BAO_CAO/figures/fig_multidomain_r_curve.png|Hình 20. Ảnh hưởng của tỷ lệ trộn đa miền r đến F1 Validation trên miền chính trị, miền đời thường và tập gộp.|5.6 -->

---

# CHƯƠNG 4. THIẾT KẾ VÀ XÂY DỰNG ỨNG DỤNG WEB

## 4.1. Mục tiêu, kiến trúc và quy trình tích hợp mô hình
Ứng dụng web đưa mô hình đã chọn từ notebook vào giao diện trực quan để phân tích bình luận đơn lẻ và xử lý tệp dữ liệu theo lô. Kiến trúc gồm giao diện web kết nối với tầng dịch vụ suy luận và mô-đun lưu trữ lịch sử tùy chọn qua SQL Server, được minh họa trong Hình 21.

<!-- FIG:04_BAO_CAO/figures/diag_web_architecture.png|Hình 21. Sơ đồ kiến trúc và luồng xử lý dự đoán của ứng dụng web TextSense.|6.0 -->

Tại tầng suy luận, hệ thống nạp trực tiếp tệp mô hình `Logistic Regression` đã lưu từ notebook sau khi đối chiếu mã băm `SHA-256` cố định, không tự động chuyển sang mô hình khác nếu thiếu tệp hoặc sai phiên bản. Mọi văn bản đầu vào đều đi qua đúng hàm chuẩn hóa `textsense_clean_v3_context` như lúc huấn luyện, sau đó qua bộ biến đổi `TF-IDF` (`40.000` chiều) và hàm `predict_proba` để trả về `decision_score` cho lớp `1`. Nhãn Tiêu cực được gán khi `decision_score > 0,3631495085851217`; ngưỡng này giữ nguyên giá trị tối ưu từ `Validation` để bảo đảm nhất quán giữa thực nghiệm và triển khai, còn mức phần trăm hiển thị trên giao diện được suy trực tiếp từ giá trị `decision_score` chưa hiệu chỉnh của mô hình.

## 4.2. Chức năng giao diện thực tế
Giao diện phân tích bình luận đơn lẻ (Hình 22) cho phép người dùng nhập trực tiếp một bình luận tiếng Anh, nhận ngay kết quả phân loại nhị phân cùng điểm quyết định và xem lại nội dung đã gửi. Hệ thống hỗ trợ tách bình luận theo từng vế câu để hiển thị mức độ sắc thái tham khảo theo mệnh đề; phần phân tích từng vế này chỉ hỗ trợ diễn giải cho người dùng, không xác định đóng góp nhân quả của từng mệnh đề vào dự đoán toàn văn bản và không ghi đè nhãn dự đoán trên toàn bộ câu.

<!-- FIG:04_BAO_CAO/figures/ui_single_analysis.png|Hình 22. Giao diện phân tích bình luận đơn lẻ trên ứng dụng web TextSense.|6.0 -->

Đối với nhu cầu xử lý dữ liệu lớn, chức năng phân tích hàng loạt (Hình 23) tiếp nhận tệp định dạng CSV hoặc Excel (`.xlsx`) với giới hạn dung lượng `100 MB` hoặc `300.000` dòng. Trước khi chạy dự đoán, hệ thống thực hiện kiểm tra định dạng tệp, cho phép người dùng chọn đúng cột chứa văn bản bình luận và xem trước dữ liệu mẫu. Sau khi hoàn tất phân loại toàn bộ bảng dữ liệu, người dùng có thể theo dõi thống kê tổng hợp trực quan, lưu phiên phân tích nếu kết nối SQL Server, hoặc tải xuống tệp kết quả CSV/Excel kèm đầy đủ nhãn và điểm số dự đoán của từng dòng.

<!-- FIG:04_BAO_CAO/figures/ui_batch_analysis.png|Hình 23. Giao diện tải tệp CSV (sentiment140_test.csv, 359 dòng) và phân loại hàng loạt.|6.0 -->

## 4.3. Kiểm thử ứng dụng và phạm vi sử dụng
Để bảo đảm ứng dụng vận hành đúng với mô hình nghiên cứu và xử lý an toàn các tình huống biên, hệ thống đã được kiểm thử chức năng toàn trình và đối chiếu trực tiếp với notebook (Bảng 4.1). Kết quả xác nhận `0` sai lệch giữa phép chuẩn hóa, điểm số xác suất (`sai số < 1e-9`) và nhãn dự đoán trên `20` mẫu `Test` lẫn `6` câu thô chứa dấu nháy cong và viết tắt tiếng Anh. Các kiểm thử đơn vị, kiểm thử HTTP, mô phỏng SQL Server và xử lý đầu vào lỗi (chuỗi rỗng, sai định dạng tệp, thiếu tệp mô hình) đều đạt trạng thái hoàn thành.

| Nhóm kiểm thử | Đầu vào & Phạm vi | Kết quả thực tế | Trạng thái |
|---|---|---|---|
| Phân loại đơn câu & vế câu | Câu đơn tiếng Anh, kiểm tra không ghi đè dự đoán chính | Khớp giữa tầng suy luận và API dự đoán | **ĐẠT** |
| Xử lý hàng loạt CSV / XLSX & Export | Tệp mẫu CSV/Excel, xuất CSV/XLSX | Đọc/ghi đúng nhãn và điểm số | **ĐẠT** |
| Trường hợp biên & lỗi đầu vào | Chuỗi rỗng, sai định dạng, thiếu mô hình | Trả lỗi có kiểm soát, không fallback ngầm | **ĐẠT** |
| Đồng bộ notebook và ứng dụng web | `20` mẫu Test + `6` câu thô dấu nháy cong & viết tắt (`I don’t`, `I'm`, `It's`) | Khớp `20/20` và `6/6` (chuẩn hóa, score `< 1e-9`, nhãn) | **ĐẠT** |
| Kiểm thử toàn trình ứng dụng web | Kiểm thử đơn vị, HTTP và mô phỏng SQL Server | Đạt toàn bộ ca kiểm thử | **ĐẠT** |

Phép kiểm thử đồng bộ trên `26` câu (`20` mẫu `Test` và `6` câu thô) xác nhận ứng dụng web và notebook cho cùng kết quả chuẩn hóa, điểm số và nhãn trên tập mẫu kiểm tra này (không khẳng định tính tương đương cho mọi đầu vào ngoài phạm vi kiểm thử; đồng thời cả hai luồng đều dùng `textsense_clean_v3_context`, vốn chưa đồng nhất giữa dấu nháy thẳng và dấu nháy cong như đã nêu ở mục 2.4). Về phạm vi áp dụng thực tế, ứng dụng phù hợp nhất với các bình luận tiếng Anh tương đồng miền huấn luyện, trong khi độ nhạy có thể giảm khi xử lý tweet đời thường khác miền như đã phân tích ở Chương 3.

---

# CHƯƠNG 5. KẾT LUẬN, HẠN CHẾ VÀ HƯỚNG PHÁT TRIỂN

## 5.1. Kết luận
Nghiên cứu đã xây dựng và kiểm thử quy trình phân loại bình luận tiêu cực (TextSense) gồm các thành phần từ khám phá dữ liệu, huấn luyện mô hình đến tích hợp ứng dụng web. Ở bước xử lý và khám phá dữ liệu, việc làm sạch `200.229` bình luận thô xuống còn `195.898` bản ghi hợp lệ kết hợp thống kê mô tả và `smoothed log-odds` cho thấy lớp Tiêu cực dài hơn lớp Không tiêu cực (`trung bình 26,10` từ so với `20,86` từ) và gắn với nhóm từ phê phán trực tiếp (`poor`, `hate`, `fake`, `bad`, `wrong`), trong khi các từ khóa chính trị xuất hiện dày đặc ở cả hai lớp nên không thể dùng làm dấu hiệu đơn lẻ.

Về thiết kế mô hình, việc gom nhóm theo chữ ký từ vựng `near_sig` khi chia tập `70 / 15 / 15` và tách riêng quá trình fit `TF-IDF` bên trong từng fold kiểm định chéo đã ngăn chặn rò rỉ dữ liệu gần trùng lặp theo hai khóa đã kiểm tra. Thực nghiệm cho thấy biểu diễn kết hợp từ và chuỗi ký tự con (`40.000` đặc trưng) giúp nâng cao `Average Precision`, đồng thời phương án giữ phân bố tự nhiên kết hợp tối ưu ngưỡng trên `Validation` cho kết quả cân bằng và gọn nhẹ hơn các kỹ thuật lấy mẫu lại.

Trong giai đoạn so sánh và lựa chọn mô hình, hai thuật toán tuyến tính điều chuẩn `L1` dẫn đầu trên không gian đặc trưng thưa cao chiều, đạt `F1` cao hơn `MLP`, `Random Forest`, `Multinomial Naive Bayes` và mốc từ điển `VADER`. `Logistic Regression (L1, C = 2,0)` được chọn triển khai nhờ đạt `Val F1 = 0,9185` (chênh `+0,0009` so với `LinearSVC`, khoảng tin cậy Bootstrap chứa `0`) đồng thời cung cấp trực tiếp xác suất `predict_proba`; trên tập `Test`, mô hình đạt `F1 = 0,9164` và `Average Precision = 0,9554`. Ngoài ra, việc đối chiếu với `Pre-trained Twitter-RoBERTa` trên `Sentiment140` và thí nghiệm trộn dữ liệu đa miền cho thấy sự đánh đổi giữa hiệu năng nội miền và khả năng tổng quát hóa ngoài miền, làm căn cứ giữ mô hình đơn miền khi triển khai.

Cuối cùng, mô hình được chọn đã được tích hợp vào ứng dụng web hỗ trợ phân tích đơn câu, phân tích tham khảo theo từng vế, xử lý hàng loạt tệp CSV/Excel và xuất báo cáo. Kết quả kiểm thử toàn trình và đối chiếu trực tiếp xác nhận ứng dụng cho cùng kết quả chuẩn hóa, điểm số và nhãn với notebook trên tập mẫu kiểm tra.

## 5.2. Hạn chế của nghiên cứu
Bên cạnh các kết quả đạt được, nghiên cứu vẫn tồn tại bốn giới hạn cần được nhìn nhận khách quan khi diễn giải kết quả:
1. Bản chất nhãn proxy và phạm vi chủ đề: Tập dữ liệu chính xoay quanh chủ đề chính trị Ấn Độ với nhãn cảm xúc sinh tự động bằng công cụ từ điển, nên điểm số cao nội miền phản ánh mức độ học khớp quy ước gán nhãn của tập dữ liệu hơn là sự đồng thuận hoàn toàn theo cảm nhận con người.
2. Độ lệch miền và quy mô kiểm thử ngoài miền: Bộ tweet thực tế là `Sentiment140 manual test` (`498` câu, do tác giả bộ dữ liệu gán nhãn thủ công); `498` câu không đại diện cho mọi tweet thực tế trên mạng xã hội, đồng thời dữ liệu huấn luyện mở rộng `sentiment140_train.csv` dựa trên biểu tượng cảm xúc vẫn chứa nhiễu nhãn.
3. Khác biệt ngân sách tinh chỉnh, độ nhạy tiền xử lý và tính độc lập của tập `Test`: `Logistic Regression`, `LinearSVC` và `Naive Bayes` được tinh chỉnh qua `5-fold CV` trong khi `Random Forest` và `MLP` chỉ khảo sát trên lưới nhỏ tại `Validation` (riêng `MultinomialNB` đạt `alpha = 0,05` tại biên dưới lưới); đồng thời, tập `Test` đã được quan sát qua các vòng thử nghiệm trước nên không phải tập holdout chưa từng tiếp xúc. Ngoài ra, hàm `textsense_clean_v3_context` chưa chuẩn hóa dấu nháy cong (`’`) sang nháy thẳng (`'`) trước khi mở rộng viết tắt (dẫn tới `"She wasn't happy"` và `"She wasn’t happy"` cho hai dự đoán khác nhau), và xác suất đầu ra trên web chưa qua hiệu chỉnh *calibration*.
4. Tích hợp toàn trình và giấy phép nguồn: Phiên bản `TextSense_Notebook_v2.ipynb` tích hợp trực tiếp cả tiền xử lý nội tuyến, cơ sở dữ liệu SQL, suy luận `Twitter-RoBERTa` và thí nghiệm đa miền trong cùng một notebook (sử dụng cờ `FORCE_RERUN_*` để tái sử dụng hoặc chạy lại trên CPU); giấy phép gốc của bộ Kaggle `cosmos98` chưa được công bố kèm tệp dữ liệu.

## 5.3. Hướng phát triển
Trong các nghiên cứu tiếp theo, dự án có thể mở rộng theo ba hướng thực tiễn: (1) xây dựng một tập holdout mới đa chủ đề và đa thời điểm được gán nhãn thủ công bởi nhiều người đánh giá độc lập; (2) tinh chỉnh trực tiếp các mô hình ngôn ngữ tiền huấn luyện như `Twitter-RoBERTa` trên dữ liệu đa miền gán nhãn chuẩn để cải thiện khả năng xử lý mỉa mai và phủ định phức tạp; và (3) áp dụng hiệu chỉnh xác suất (*probability calibration*) kết hợp ngưỡng quyết định thích nghi theo miền khi triển khai ở quy mô rộng hơn.

---

# TÀI LIỆU THAM KHẢO

Barbieri, F., Camacho-Collados, J., Espinosa-Anke, L., & Neves, L. (2020). TweetEval: Unified benchmark and comparative evaluation for tweet classification. *Findings of the Association for Computational Linguistics: EMNLP 2020*, 1644–1650. https://doi.org/10.18653/v1/2020.findings-emnlp.148

Breiman, L. (2001). Random forests. *Machine Learning*, *45*(1), 5–32. https://doi.org/10.1023/A:1010933404324

Cardiff NLP. (2022). *Twitter-RoBERTa-base for sentiment analysis – updated* [Pre-trained model]. Hugging Face. https://huggingface.co/cardiffnlp/twitter-roberta-base-sentiment-latest

Chaithanya Kumar A. (2019). *Twitter and Reddit sentimental analysis dataset* [Dataset]. Kaggle. https://www.kaggle.com/datasets/cosmos98/twitter-and-reddit-sentimental-analysis-dataset

Cortes, C., & Vapnik, V. (1995). Support-vector networks. *Machine Learning*, *20*(3), 273–297. https://doi.org/10.1007/BF00994018

Efron, B., & Tibshirani, R. J. (1993). *An introduction to the bootstrap*. Chapman & Hall/CRC. https://doi.org/10.1201/9780429246593

Go, A., Bhayani, R., & Huang, L. (2009). *Twitter sentiment classification using distant supervision* [CS224N project report]. Stanford University. https://cs.stanford.edu/people/alecmgo/papers/TwitterDistantSupervision09.pdf

Hutto, C., & Gilbert, E. (2014). VADER: A parsimonious rule-based model for sentiment analysis of social media text. *Proceedings of the International AAAI Conference on Web and Social Media*, *8*(1), 216–225. https://doi.org/10.1609/icwsm.v8i1.14550

Loureiro, D., Barbieri, F., Neves, L., Espinosa Anke, L., & Camacho-Collados, J. (2022). TimeLMs: Diachronic language models from Twitter. *Proceedings of the 60th Annual Meeting of the Association for Computational Linguistics: System Demonstrations*, 251–260. https://doi.org/10.18653/v1/2022.acl-demo.25

Manning, C. D., Raghavan, P., & Schütze, H. (2008). *Introduction to information retrieval*. Cambridge University Press. https://nlp.stanford.edu/IR-book/

Monroe, B. L., Colaresi, M. P., & Quinn, K. M. (2008). Fightin' words: Lexical feature selection and evaluation for identifying the content of political conflict. *Political Analysis*, *16*(4), 372–403. https://doi.org/10.1093/pan/mpn018

Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research*, *12*(85), 2825–2830. https://jmlr.org/papers/v12/pedregosa11a.html

Rumelhart, D. E., Hinton, G. E., & Williams, R. J. (1986). Learning representations by back-propagating errors. *Nature*, *323*(6088), 533–536. https://doi.org/10.1038/323533a0

---

# PHỤ LỤC

## Phụ lục A. Môi trường và lưới siêu tham số đầy đủ
- Môi trường chính: Python `3.14.8`, `scikit-learn 1.9.1`, `SEED = 42`; suy luận `Twitter-RoBERTa` thực hiện trên PyTorch CPU (16 luồng).
- Lưới tham số: `Logistic Regression` (`l1_ratio ∈ {0.0, 1.0}`, `C ∈ {0.2, 0.5, 1.0, 2.0, 5.0}`, `class_weight ∈ {None, 'balanced'}`); `LinearSVC` (`penalty ∈ {'l1', 'l2'}`, `C ∈ {0.1, 0.25, 0.5, 1.0, 2.0}`, `class_weight ∈ {None, 'balanced'}`); `Naive Bayes` (`MultinomialNB` / `ComplementNB`, `alpha ∈ {0.05, 0.2, 0.5, 1.0, 2.0, 5.0}`); `Random Forest` & `MLP` (3 cấu hình trên `Validation`).

## Phụ lục B. Cơ sở dữ liệu SQL tự chủ (`SQL Server` và `SQLite` dự phòng)
Trong `TextSense_Notebook_v2.ipynb`, biến `USE_SQL_SERVER` mặc định bằng `True` để kết nối `localhost / TextSenseDB` (Windows Authentication), tự động nạp dữ liệu sạch vào `dbo.Tweets`, ghi nhật ký vào `dbo.TrainingRuns` và chạy truy vấn `Q1`:

`SELECT Source AS source, COUNT(*) AS tong_so_mau, SUM(BinaryLabel) AS so_tieu_cuc FROM dbo.Tweets GROUP BY Source ORDER BY Source`

Nếu môi trường thực thi không cài sẵn SQL Server hoặc thiếu ODBC Driver, notebook tự động chuyển sang cơ sở dữ liệu SQLite cục bộ (`textsense_sql.db`) với cùng lược đồ `Tweets`, `TweetTokens`, `TrainingRuns` và thực thi đầy đủ các câu lệnh SQL tương đương (không bỏ qua bước SQL). Ngoài ra, truy vấn `Q3` luôn chạy trên `sqlite3` trong bộ nhớ (`:memory:`).

## Phụ lục C. Hướng dẫn thực thi notebook (`TextSense_Notebook_v2.ipynb`)
| Chế độ | Điều kiện chạy | Thao tác thực hiện | Kết quả thu được |
|---|---|---|---|
| 1. Xem kết quả đã lưu | Mở `TextSense_Notebook_v2.ipynb` bằng Jupyter / VS Code | Đọc trực tiếp các ô mã và bảng kết quả | Theo dõi toàn bộ quy trình tự chủ không phụ thuộc script `.py` rời |
| 2. Chạy toàn trình (học máy + SQL + đa miền) | Môi trường Python `3.14.8` (`.venv-1`), dữ liệu gốc CSV | Chọn `Restart & Run All` | Tự động làm sạch (nội tuyến), nạp SQL (`SQL Server` hoặc `SQLite`), huấn luyện 5 mô hình chính, đánh giá Test và chạy thí nghiệm đa miền (`FORCE_RERUN_MULTIDOMAIN=True` để chạy lại từ đầu) |
| 3. Chạy toàn trình gồm `Twitter-RoBERTa` | Môi trường `.venv_dl` (`torch` + `transformers`) | Đặt `TEXTSENSE_RERUN_ROBERTA=1` rồi chạy `Restart & Run All` | Chạy trực tiếp suy luận `Twitter-RoBERTa` trên Validation (`29.356`), Test (`29.370`) và `Sentiment140` (`498`/`359`/`3 lớp`) ngay trong notebook |

## Phụ lục D. Phân nhóm lỗi bổ sung trên tập Test
| Nhóm lỗi (thứ tự ưu tiên loại trừ) | Quy tắc phân loại | FP | FN | Tổng |
|---|---|---:|---:|---:|
| 1. Điểm số gần ngưỡng | `abs(score - 0.3631) <= 0.08` | 117 | 125 | 242 |
| 2. Có từ phủ định | Khớp từ khóa phủ định (`not`, `no`, `never`, `cannot`, ...) | 222 | 177 | 399 |
| 3. Văn bản từ 25 từ | Số từ `>= 25` | 129 | 84 | 213 |
| 4. Nhóm khác / chưa phân loại | Không thuộc 3 nhóm trên | 133 | 104 | 237 |
