# SENTIMENT140 SOURCE AUDIT

## 1. Kết quả rà soát cục bộ và khôi phục từ nguồn gốc
- **Rà soát thư mục dự án:** Trước khi tải bổ sung, workspace chỉ có:
  - `01_TRAIN_MODEL/data/raw/sentiment140_train.csv`: `1.523.975` dòng (`0: 767.059`, `1: 756.916`).
  - `01_TRAIN_MODEL/data/raw/sentiment140_test.csv`: `359` dòng (`0: 177`, `1: 182`).
  - Không có sẵn bản gốc 498 dòng trong workspace.
- **Khôi phục từ nguồn gốc Stanford:** Tải từ `https://cs.stanford.edu/people/alecmgo/trainingandtestdata.zip` (tệp `testdata.manual.2009.06.14.csv`, lưu tại `01_TRAIN_MODEL/data/external/sentiment140_test_full.csv`, **không ghi đè** `sentiment140_test.csv`).

## 2. Cấu trúc, nhãn và đối chiếu 359 vs 498 mẫu
- **Số dòng thô (`testdata.manual.2009.06.14.csv`):** **498 dòng**, 6 cột (`target`, `id`, `date`, `query`, `user`, `text`).
- **Phân bố nhãn gốc (`original_label`):**
  - `0` (Negative): **177** (`35,54%`)
  - `2` (Neutral): **139** (`27,91%`)
  - `4` (Positive): **182** (`36,55%`)
- **Ánh xạ nhị phân TextSense (`binary_label`):**
  - `0` (Negative) → **`1` (Tiêu cực)**: **177** mẫu (`35,54%`)
  - `2` (Neutral) và `4` (Positive) → **`0` (Không tiêu cực)**: **321** mẫu (`64,46%`)
- **Quan hệ giữa 359 và 498 mẫu:**
  - Khi lọc bỏ đúng **139 dòng `Neutral (2)`**, còn lại đúng **359 dòng** theo cùng thứ tự dòng, **khớp 100% nhãn (`EXACT_359_SUBSET_LABEL_MATCH = True`)**.
  - Khác biệt văn bản giữa `sentiment140_test.csv` và `testdata.manual.2009.06.14.csv` là do `sentiment140_test.csv` đã qua bước tiền xử lý trước (bỏ `@mention`, bỏ chữ số, viết thường, bỏ dấu câu/emoticon), còn `sentiment140_test_full.csv` giữ nguyên câu thô gốc.
- **Trùng lặp & rò rỉ sau chuẩn hóa:**
  - Trùng lặp văn bản thô: **0** | Trùng lặp `token_key`: **0** | Nhãn mâu thuẫn: **0**.
  - Trùng `token_key` với bộ chính (`195.898` dòng Twitter/Reddit): **0**.
  - Trùng `near_sig` với bộ chính (`195.898` dòng Twitter/Reddit): **0**.

## 3. Nguồn gốc nhãn và vấn đề giấy phép
- **Bản chất nhãn:** Khác với tập huấn luyện 1,6 triệu dòng (`training.1600000.processed.noemoticon.csv`, gán tự động theo biểu tượng cảm xúc), tập `testdata.manual.2009.06.14.csv` (`498` dòng) được **tác giả bộ Sentiment140 gán nhãn thủ công** (Go, Bhayani, & Huang, 2009, Stanford CS224N). Tuy nhiên, đây **không phải** dữ liệu do nhóm đồ án tự thu thập.
- **Giấy phép:** Bộ Sentiment140 không kèm tệp giấy phép mã nguồn mở chuẩn (như MIT/Apache 2.0); được chia sẻ phục vụ nghiên cứu học thuật và chịu ràng buộc điều khoản sử dụng dữ liệu Twitter/X. Do đó, giữ ở thư mục ngoại vi phục vụ đánh giá nghiên cứu, không tuyên bố quyền tái phân phối công khai.
- **Kết luận khả năng sử dụng:** Đủ điều kiện và sạch 100% (`0` trùng, `0` rò rỉ) để đánh giá cả **Tập A (498 mẫu nhị phân đầy đủ)**, **Tập B (359 mẫu không có Neutral)** và **bài toán 3 lớp (`Negative / Neutral / Positive`)**.
