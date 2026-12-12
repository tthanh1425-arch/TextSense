# SENTIMENT140 SOURCE AUDIT FINAL

## 1. Phân biệt rõ nguồn gốc nhãn của ba tập Sentiment140
- **1.600.000 mẫu Train chuẩn (`training.1600000.processed.noemoticon.csv`):** Nhãn sinh tự động bằng biểu tượng cảm xúc (*distant supervision*). Tệp `01_TRAIN_MODEL/data/raw/sentiment140_train.csv` hiện có trong dự án gồm **1.523.975 dòng** (`0: 767.059`, `1: 756.916`, `0` NaN, `4.143` câu trùng chính xác) sau quá trình chuẩn bị dữ liệu trước đó; **chưa xác minh được đầy đủ nguyên nhân chênh lệch `76.025` mẫu** so với quy mô `1.600.000` mẫu của bộ dữ liệu gốc.
- **498 mẫu Test chuẩn (`testdata.manual.2009.06.14.csv` → `01_TRAIN_MODEL/data/external/sentiment140_test_full.csv`):** Được **các tác giả bộ Sentiment140 gán nhãn thủ công** (Go, Bhayani, & Huang, 2009), gồm 3 lớp: `0` (Negative: **177**), `2` (Neutral: **139**), `4` (Positive: **182**). Đây **không phải** nhãn tạo tự động bằng biểu tượng cảm xúc và **không phải** dữ liệu do nhóm đồ án tự thu thập.
- **359 mẫu (`01_TRAIN_MODEL/data/raw/sentiment140_test.csv`):** Tập con sau khi loại bỏ `139` mẫu Neutral khỏi tập `498` (`0: 177`, `1: 182`). Các mẫu này **kế thừa nhãn thủ công từ bộ kiểm thử gốc**, không phải nhãn tạo tự động bằng biểu tượng cảm xúc.

## 2. Xác minh quan hệ 359 và 498 mẫu
- `exact_359_label_match = true`: Nhãn của 359 dòng khớp 100% theo thứ tự với 359 dòng `0/4` của bản 498.
- `exact_359_text_match = false` trên văn bản thô: Do `sentiment140_test.csv` đã qua bước tiền xử lý trước (loại `@mention`, chữ số, viết thường, dấu câu/emoticon).
- Sau khi áp dụng cùng phép loại `@mention`/chữ số/dấu câu lên bản 498 (`0/4`), khớp **`358/359` dòng** (1 dòng duy nhất khác do sở hữu cách `'s` dính sau `@mention`).
- **Trùng lặp & rò rỉ trên bản 498:** `0` trùng văn bản thô, `0` trùng `token_key`, `0` nhãn mâu thuẫn, `0` trùng `token_key` và `0` trùng `near_sig` với bộ chính (`195.898` dòng Twitter/Reddit).

## 3. Ánh xạ nhị phân & điều kiện sử dụng
- **Ánh xạ nhị phân TextSense:** `0` (Negative) → `1` (Tiêu cực); `2` (Neutral) và `4` (Positive) → `0` (Không tiêu cực). Giữ nguyên cột `original_label` và `binary_label`.
- **Giấy phép:** Bộ Sentiment140 không kèm giấy phép mã nguồn mở chuẩn; chia sẻ phục vụ nghiên cứu học thuật và chịu điều khoản dữ liệu Twitter/X, không tuyên bố quyền tái phân phối công khai.
