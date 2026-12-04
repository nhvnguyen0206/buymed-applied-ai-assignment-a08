# Bài thực hành A08
## Các file trong bài nộp

- File bai1.py là mã code bài 1. Các file clean.csv, excluded.csv, summary.json là kết quả chạy bài 1.
- File bai2_v1.py là mã code bài 2 v1, test_bai2_v1.py là file code kiểm thử bài 2. File ketqua_bai2.json là kết quả chạy Bài 2 trên `sample_v1.json`
- File bai3_v2.py là mã code bài 3 v2 thêm `eligible`, test_bai3_v2.py là file code kiểm thử bài 3. File ketqua_bai3.json là kết quả chạy Bài 3 trên `sample_v2.json`
- File report.txt là báo cáo và giải thích cho Bài 1, 2, 3.

## Cách chạy

Chạy mọi lệnh từ thư mục gốc (thư mục chứa README.md).

### Bài 1
python3 bai1.py --orders data/orders.csv --out .

Ghi `clean.csv`, `excluded.csv`, `summary.json` vào thư mục hiện tại. Kết quả: 20 đơn hợp lệ, doanh thu 9,844,400 VND, 30 dòng bị loại.

### Bài 2 (v1)
python3 bai2_v1.py data/sample_v1.json                  # đọc file
cat data/sample_v1.json | python3 bai2_v1.py            # đọc stdin
python3 bai2_v1.py data/sample_v1.json > ketqua_bai2.json
python3 test_bai2_v1.py                                 # kiểm thử

### Bài 3 (v2)
python3 bai3_v2.py data/sample_v2.json                  # đọc file
cat data/sample_v2.json | python3 bai3_v2.py            # đọc stdin
python3 bai3_v2.py data/sample_v2.json > ketqua_bai3.json
python3 test_bai3_v2.py                                 # kiểm thử

`test_bai3_v2.py` gọi cả `bai2_v1.py`, nên hai file này phải nằm cùng thư mục.

## Kết quả chạy thực tế
- Bài 1: 20 đơn hợp lệ, doanh thu 9,844,400 VND nằm trong (`summary.json`).
- Bài 2: S1 = 30,000, S2 = 30,001, S3 = 589,999 (`ketqua_bai2.json`).
- Bài 3: cùng kết quả với Bài 2 vì trong mẫu `eligible = subtotal` (`ketqua_bai3.json`).
- Kiểm thử đều OK.

## Giả định và giới hạn
Bài 1
- Mỗi dòng chỉ ghi một lý do loại, theo thứ tự ưu tiên của đề: DUPLICATE, STATUS, MISSING_AMOUNT, NEGATIVE_AMOUNT, CURRENCY.
- USD đổi bằng `amount x 24,800`. EUR và tiền tệ khác bị loại, không đổi.
- Kết luận về khách hàng cao nhất chỉ dựa trên 20 đơn nên không chắc chắn (xem `report.txt`).

Bài 2 và 3
- Dùng phép chia nguyên (`//`) để làm tròn xuống. Dùng `type(x) is int` để loại boolean.
- `id` không bị kiểm tra, giữ nguyên giá trị nhận được
- Đầu vào không phải JSON hợp lệ hoặc không phải mảng: chương trình dừng và báo lỗi.
- v2 không nhận đầu vào thiếu `eligible`
- Kiểm thử dùng các mốc biên và giá trị đại diện, không chạy hết mọi giá trị đến 1,000,000,000.

## Cách kiểm tra kết quả
- Bài 1: số dòng 20 + 30 = 50; tổng `clean.csv` = `summary.json` = tổng theo khách hàng; cầu nối từ số nháp 21,160,156 về 9,844,400 khớp từng đồng (chi tiết trong `report.txt`).
- Bài 2 và 3: kiểm thử tự động ở các mốc biên, tính toán lại một số trường hợp, và so sánh v1 với v2 khi `eligible = subtotal`.

## Cách sử dụng AI
Em có dùng AI để lập trình để tăng tốc phần viết code khung, test case và nháp tài liệu; phần phân tích yêu cầu, kiểm tra dữ liệu, chỉnh sửa và kiểm chứng cuối cùng do em làm.

Cách làm với AI: Sau khi tự đọc đề và kiểm tra các file dữ liệu mẫu (orders.csv, sample_v1.json, sample_v2.json), em chốt cấu trúc thư mục, cách code và đưa từng quy tắc cụ thể để AI sinh mã nguồn, test và nháp giải thích.
Review và chỉnh sửa: Em đọc lại toàn bộ mã nguồn, sửa lại code và tự ghi lại phần báo cáo cho đúng ý, tự chạy kiểm thử trên máy, sửa các lỗi đường dẫn/tên file và tự tay đối chiếu lại từng con số (cầu nối 21,160,156 => 9,844,400 VND; đối chiếu v1 và v2).

Em nắm rõ và sẵn sàng giải thích toàn bộ quyết định kỹ thuật trong bài.