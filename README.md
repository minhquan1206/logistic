# Portfolio Phân tích Dữ liệu Logistics (SQLite + Python + BI)

Pipeline phân tích dữ liệu đầu-cuối (end-to-end) được xây dựng từ 14 bảng dữ liệu thô (`data/raw/`), chuẩn hóa và đối chiếu vào SQLite (`data/output/logistics.db`), mô hình hóa qua các SQL view (`sql/views.sql`) và xuất ra các file CSV sẵn sàng cho công cụ BI (`exports/`).

## Nguồn dữ liệu
Bộ dữ liệu [Logistics Operations Database (2022–2024)](https://www.kaggle.com/datasets/yogape/logistics-operations-database) của tác giả yogape trên Kaggle, giấy phép MIT.

Đây là **dữ liệu mô phỏng** về một công ty vận tải hư cấu, nên các phát hiện bên dưới không phải số liệu của doanh nghiệp thật.

Để chạy lại, tải bộ dữ liệu và giải nén các file vào thư mục `data/raw/`.

## Chất lượng Dữ liệu & Đối chiếu
- **Kiểm tra Khóa ngoại (Foreign Key Audit):** 0 bản ghi mồ côi (orphan records) trên toàn bộ 13 mối quan hệ cha-con được kiểm tra.
- **Làm sạch bảng Cơ sở/Kho bãi (Facilities):** Chuẩn hóa các tọa độ nằm ngoài phạm vi hợp lệ (`latitude_clean`, `longitude_clean`) và gắn cờ các dòng bị lỗi định dạng giờ hoạt động (`operating_hours_flag`).
- **Làm sạch bảng Nhiên liệu (Fuel):** Tính toán lại các giá trị `price_per_gallon` bất thường từ công thức `total_cost / gallons` (`price_per_gallon_clean`, `price_anomaly_flag`).

## Các View Phân tích (`exports/`)
- `v_margin_by_booking.csv` (3 dòng): Doanh thu, chi phí nhiên liệu, lợi nhuận gộp sau nhiên liệu và tỷ suất biên nhiên liệu (%) theo từng loại đặt xe: `Dedicated`, `Contract`, và `Spot`.
- `v_facility_detention_sla.csv` (50 dòng): Thời gian chờ/lưu xe trung bình (detention minutes) và tỷ lệ giao hàng đúng hạn (on-time delivery rate) theo từng kho/cơ sở.
- `v_fleet_efficiency.csv` (92 dòng): Số dặm di chuyển, doanh thu, mức tiêu hao nhiên liệu trung bình (`average_mpg`), hiệu suất sử dụng, chi phí/thời gian dừng bảo dưỡng và số sự cố an toàn trên mỗi xe tải.

## Các Phát hiện Chính (Key Findings)
- **Cơ cấu Đặt xe (Booking Mix):** Nhóm `Dedicated` dẫn đầu về quy mô (42.337 chuyến; doanh thu ~$148,12 triệu; biên nhiên liệu 67,92%), khá tương đồng về tỷ suất biên nhiên liệu với `Spot` (68,11%) và `Contract` (68,00%).
- **SLA tại Kho/Cơ sở:** Nhóm 5 điểm trung chuyển có hiệu suất kém nhất (`FAC00040`, `FAC00015`, `FAC00048`, `FAC00014`, `FAC00042`) có thời gian chờ trung bình khoảng ~92,9–93,8 phút với tỷ lệ giao đúng hạn chỉ đạt 53,0%–56,7%.
- **Bảo dưỡng Đội xe:** Các xe có chi phí bảo dưỡng cao nhất (~$69,8 nghìn – $76,6 nghìn) vận hành trong khoảng 1,24 triệu – 1,40 triệu dặm với hiệu suất nhiên liệu ~6,47–6,52 MPG; riêng xe `TRK00044` nổi bật khi không ghi nhận sự cố nào (0 incidents) dù có số dặm chạy cao nhất trong top 5.

## Hướng dẫn Chạy
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python audit_full_schema.py
python clean_and_reconcile.py
python run_analytics.py