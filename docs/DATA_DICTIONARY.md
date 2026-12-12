# DATA DICTIONARY — TEXTSENSE

## 1. Dữ liệu chính (`01_TRAIN_MODEL/data/raw/`)
- **`Twitter_Data.csv`** & **`Reddit_Data.csv`** (nguồn Kaggle `cosmos98`; nhãn gốc `-1 / 0 / +1` do công cụ từ điển cảm xúc tạo tự động — điều khoản giấy phép gốc chưa được công bố đầy đủ trong tệp CSV):
  - `clean_text` / `clean_comment`: nội dung bình luận tiếng Anh trước chuẩn hóa.
  - `category` (`-1`, `0`, `+1`): nhãn cảm xúc gốc (`-1` = Tiêu cực, `0` = Trung tính, `+1` = Tích cực).
  - `label` (`0`, `1`): nhãn nhị phân mục tiêu (`-1 → 1` Tiêu cực; `0, +1 → 0` Không tiêu cực).
- **Tổng hợp sau làm sạch:** `195.898` dòng (`22,02%` nhãn `1`, `77,98%` nhãn `0`).
- **Chia tập `70 / 15 / 15` theo nhóm `near_sig`:**
  - `outputs/splits/binary/train.csv`: `137.172` dòng
  - `outputs/splits/binary/validation.csv`: `29.356` dòng
  - `outputs/splits/binary/test.csv`: `29.370` dòng

## 2. Dữ liệu ngoài miền
- **`sentiment140_test_full.csv`** (`498` dòng, khôi phục từ nguồn gốc Stanford `testdata.manual.2009.06.14.csv`): Nhãn gốc `0` (Negative: `177`), `2` (Neutral: `139`), `4` (Positive: `182`) — do tác giả Sentiment140 gán nhãn thủ công (không phải dữ liệu do nhóm tự thu thập). Ánh xạ nhị phân TextSense: `0 → 1`, `2 & 4 → 0`.
- **`sentiment140_test.csv`** (`359` dòng): Tập con đã tiền xử lý trước của `498` mẫu sau khi loại bỏ `139` dòng Neutral (`0: 177`, `1: 182`; khớp nhãn `100%`, khớp văn bản sau chuẩn hóa `358/359`), kế thừa nhãn thủ công từ bộ kiểm thử gốc.
- **`sentiment140_train.csv`** (`1.523.975` dòng; chênh `76.025` dòng chưa rõ nguyên nhân so với `1.600.000` mẫu gốc): Nhãn sinh tự động từ biểu tượng cảm xúc; chỉ dùng trong thí nghiệm thăm dò đa miền tại `TextSense_Appendix_Exploratory_Experiments.ipynb`.

## 3. Dữ liệu lưu trữ kiểm toán (loại bỏ khỏi nghiên cứu)
- `archive/synthetic_ai_generated/AI_GENERATED_SYNTHETIC_DATA_NOT_FOR_EVALUATION.csv` (bản sao lưu từ `real_world_eval_tweets.csv`): Dữ liệu tổng hợp do AI tạo, **không sử dụng** cho đánh giá hiệu năng hay báo cáo chính thức.
