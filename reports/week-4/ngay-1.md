# Tuần 4 · Kiểm tra hai lần quét theo lịch ngày 30/12/2026

Em đã đối chiếu đủ **2/2 lần chạy**. Với từng lần, Request ID trên CloudWatch trùng với tên tệp S3 và trường `request_id` trong JSON. Tuần 3 em mới đối chiếu được một trong hai tệp. Trong bản chia sẻ, em thay Request ID, khóa S3 tương ứng, mã tài nguyên và giá trị thẻ Owner bằng bí danh.

## Kết quả trên AWS Learner Lab

Em dùng lại lịch EventBridge Scheduler tại `us-east-1`, chu kỳ 5 phút, gọi Lambda với đầu vào `{}`. Lịch hiển thị Enabled khi cập nhật lúc 22:14:59 và Disabled lúc 22:20:56. Các mốc dưới đây theo giờ Việt Nam.

| Báo cáo | Lambda bắt đầu | S3 ghi nhận | Thực thi | Bộ nhớ tối đa |
|---|---|---|---:|---:|
| [Lần 1](scan-1.json) | 22:15:39 | 22:15:45 | 4.509,78 ms | 113 MB |
| [Lần 2](scan-2.json) | 22:20:00 | 22:20:02 | 1.289,68 ms | 114 MB |

Trong cả hai lần, CloudWatch ghi `scan_status` và `export_status` đều là `ok`. Hai JSON có cùng dữ liệu tài nguyên và không ghi nhận lỗi. [Bảng đối chiếu CSV](doi-chieu.csv) dùng UTC cho thời điểm quét và UTC+7 cho thời điểm S3 ghi nhận tệp.

## Quyết định sau khi kiểm tra

Trong phạm vi hai thẻ Project và Owner, em ghi nhận một EC2 t3.micro đang chạy, một volume gp3 8 GiB đang gắn và một volume gp3 1 GiB chưa gắn. Không có Elastic IP hoặc snapshot trong phạm vi này. Em giữ volume 1 GiB để xác minh nhu cầu lưu dữ liệu trước khi quyết định xóa.

Hai báo cáo dùng chung kỳ đo từ 22h ngày 23/12 đến trước 22h ngày 30/12. Chỉ 3/168 khung giờ có đủ chỉ số, thấp hơn ngưỡng 135 giờ của dự án. Dù CPU trung bình trong các giờ có dữ liệu là 0,4234%, em giữ cấu hình t3.micro. Sau khi kiểm thử, em đã tắt lịch và xác nhận EC2 ở trạng thái Stopped.

Em đã chọn End Lab sau khi xác nhận EC2 dừng. Em giữ cả hai volume và chưa ghi nhận khoản tiết kiệm thực tế.

## Phân công và sử dụng AI

Em thao tác trên Console, kiểm tra trạng thái tài nguyên và tải hai báo cáo. Codex hỗ trợ chạy 17 ca kiểm thử cục bộ (17/17 đạt), đối chiếu ảnh và JSON, lập bảng, ẩn mã định danh và soạn bản nháp.
