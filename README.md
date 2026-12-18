# aws-cost-optimization

Đồ án tối ưu chi phí trên AWS Academy Learner Lab. Dự án sử dụng Cost Explorer để phân tích chi phí, Lambda để kiểm kê tài nguyên, CloudWatch để đo mức sử dụng EC2 và S3 để lưu kết quả. Các số liệu này hỗ trợ đề xuất điều chỉnh kích cỡ EC2 (rightsizing) và ước tính mức tiết kiệm.

## Cấu trúc thư mục

```text
aws-cost-optimization/
├── docs/                   # Hướng dẫn triển khai và tài liệu kỹ thuật
│   └── architecture/       # Sơ đồ kiến trúc tuần 1 (HTML và PNG)
├── src/
│   └── resource_scanner/    # Mã Python cho Lambda kiểm kê tài nguyên
├── infra/                  # Cấu hình và kiểm tra môi trường AWS
│   ├── ec2/
│   │   └── user-data.sh    # Khởi tạo trang web Apache trên EC2
│   └── lambda/
│       └── learner_lab_smoke_test.py  # Kiểm tra Lambda trên Learner Lab
├── scripts/                # Công cụ chạy thủ công để thu thập và tổng hợp số liệu
├── tests/                  # Kiểm thử mã nguồn
├── reports/                # Báo cáo theo tuần và bảng ước tính chi phí
├── .gitignore
└── README.md
```

Các thư mục có `.gitkeep` là khung để bổ sung mã nguồn, cấu hình, kiểm thử và báo cáo khi thực hiện đồ án.

## Tài liệu

- [Sơ đồ kiến trúc tuần 1 (PNG)](docs/architecture/so-do-kien-truc-tuan-1.png)

## Khởi tạo trang web trên EC2

Khi tạo instance Amazon Linux 2023, mở **Advanced details → User data** và dán nội dung của [user-data.sh](infra/ec2/user-data.sh). Script cài Apache, ghi trang web vào `/var/www/html/index.html` và bật dịch vụ `httpd`.

## Kiểm tra Lambda trên Learner Lab

[learner_lab_smoke_test.py](infra/lambda/learner_lab_smoke_test.py) là hàm chạy thử để xác nhận Lambda có thể gọi `DescribeInstances`. Hàm kiểm kê chính thức của đồ án nằm trong `src/resource_scanner/`.

1. Đưa tệp Python vào một hàm Lambda, đặt handler là `learner_lab_smoke_test.lambda_handler` và dùng execution role có quyền `ec2:DescribeInstances`.
2. Chạy thử với sự kiện `{}`. Hàm truy vấn EC2 ở `us-east-1` và lọc theo tag `Project=CostOptimization`.
3. Kiểm tra kết quả có `statusCode: 200` và trường `total_instances`. Giá trị `0` cho biết truy vấn thành công và bộ lọc trả về danh sách rỗng.

## Tuần 2

[Xem báo cáo và các commit](reports/week-2/README.md) · [Kết quả CloudWatch và chi phí](reports/week-2/analysis.md)

Chạy từ thư mục gốc bằng PowerShell với Python 3.11 hoặc 3.12. Matplotlib chỉ dùng để xuất hình.

```powershell
python -m pip install boto3 matplotlib
$env:PYTHONPATH = "src/resource_scanner;."
python -m unittest discover -s tests -v
python scripts/analysis_demo.py
python scripts/evidence.py
python scripts/lab.py package
```

Gói scanner.zip có handler `lambda_function.lambda_handler`. Sự kiện `{}` trả về thống kê. Dùng `{"details":true}` để xem chi tiết. Có thể cấu hình REPORT_BUCKET và OWNER. Kiểm tra trường errors khi status là partial vì số 0 có thể do thiếu quyền.

Với thông tin xác thực Lab tạm thời ngoài repo, chạy `python scripts/lab.py check` trước. Lệnh `python scripts/lab.py deploy` thay mã hàm hiện có, đặt 60 giây và 256 MB, gọi thử và đọc lại JSON. Lệnh riêng `python scripts/lab.py lifecycle` kiểm tra rule và tạo hai mẫu dưới demo-expire/week-2/ và demo-control/. Ghi lại hai key để kiểm tra sau hạn và dọn mẫu đối chứng thủ công. Các lệnh này cần quyền tương ứng trên Lab.