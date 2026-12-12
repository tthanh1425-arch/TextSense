# HƯỚNG DẪN DỮ LIỆU (`02_DATA`)

Dữ liệu thô của dự án được lưu tại `01_TRAIN_MODEL/data/raw/` (giữ nguyên đường dẫn để các notebook và script đọc trực tiếp không lỗi):
- `Twitter_Data.csv`, `Reddit_Data.csv`: Dữ liệu chính (Kaggle `cosmos98`, nhãn proxy tự động `-1 / 0 / +1`).
- `sentiment140_test.csv`: `359` mẫu tiền xử lý sẵn — là tập con không có `Neutral` của bộ kiểm thử Sentiment140 gốc `498` mẫu (`testdata.manual.2009.06.14.csv`, do tác giả Sentiment140 gán nhãn thủ công; kế thừa nhãn thủ công, không phải nhãn emoticon).
- `sentiment140_train.csv`: `1.523.975` dòng dùng riêng cho phụ lục thí nghiệm đa miền (nhãn tự động từ biểu tượng cảm xúc; chưa xác minh đầy đủ nguyên nhân chênh `76.025` dòng so với `1.600.000` mẫu của bộ gốc).
- `01_TRAIN_MODEL/data/external/sentiment140_test_full.csv`: `498` mẫu gốc đầy đủ (`177` Negative, `139` Neutral, `182` Positive) khôi phục từ `testdata.manual.2009.06.14.csv` — là tập đánh giá ngoài miền chính thức.

**Lưu ý bản quyền & tái phân phối:** Do điều khoản giấy phép gốc của nguồn Kaggle `cosmos98` và Sentiment140 chưa được xác minh đầy đủ, không tuyên bố quyền tái phân phối công khai các tệp CSV thô này. Chi tiết xem [docs/DATA_DICTIONARY.md](../docs/DATA_DICTIONARY.md) và [docs/LIMITATIONS.md](../docs/LIMITATIONS.md).
