# Thử lịch quét bằng Amazon EventBridge Scheduler

Mục tiêu là gọi Lambda hiện có trong một phiên Learner Lab ngắn và lưu bằng chứng trước khi tắt lịch. [Hướng dẫn AWS về Scheduler và Lambda](https://docs.aws.amazon.com/lambda/latest/dg/with-eventbridge-scheduler.html) mô tả cách gọi bất đồng bộ và quyền của vai trò thực thi.

## Chuẩn bị

1. Mở phiên Lab mới tại `us-east-1`. Kiểm tra hàm `cost-opt-resource-scanner` và bucket báo cáo của dự án. Scanner chỉ kiểm kê tài nguyên có cả hai thẻ Project và Owner của dự án.
2. Xem Lambda → Configuration → Triggers, EventBridge → Schedules và Scheduled rules (legacy). Nếu lịch demo đã tồn tại, kiểm tra lịch đó trước khi tạo bất cứ lịch mới nào. Lịch thử ngày 25/12 đã được tắt và có thời điểm kết thúc cố định.
3. Chỉ thử lại khi đã được duyệt. Nếu tái sử dụng lịch cũ, cập nhật thời điểm kết thúc cho phiên mới trước khi bật.

## Cấu hình qua Console

Trong EventBridge → Scheduler → Schedules, mở lịch hiện có để chỉnh sửa hoặc chọn Create schedule nếu chưa có lịch tương ứng.

| Mục | Cấu hình cho phiên thử |
|---|---|
| Name / Group | `cost-opt-scanner-week3-demo` / `default` |
| Occurrence / Time zone | Recurring, Asia/Saigon (UTC+7) |
| Rate / Flexible time window | `rate(5 minutes)` / Off |
| Timeframe | Để trống giờ bắt đầu. Đặt giờ kết thúc trong phiên thử, ví dụ sau 30 phút. |
| Target | Templated targets → AWS Lambda → Invoke → `cost-opt-resource-scanner` |
| Payload | `{}` |
| State / Action after completion | Enabled khi bắt đầu thử / NONE |
| Retry / DLQ | Off / None |
| Encryption | Giữ mặc định |
| Permissions | Use existing role → `LabRole` nếu được phép |

Kiểm tra lại đích và giờ kết thúc trước khi lưu. Nếu Lab từ chối quyền hoặc yêu cầu tạo role mới, dừng thao tác đó. Lưu lỗi, giờ và trạng thái lịch. Không sửa IAM. Nếu phải chạy Test thủ công, ghi rõ cách chạy trong báo cáo.

## Đối chiếu và kết thúc

- Chụp cấu hình và trạng thái Enabled (W3-08). Trong thời gian thử không gọi Test thủ công. Ghi thời gian bằng cùng múi giờ.
- Tại CloudWatch Logs, mở `/aws/lambda/cost-opt-resource-scanner`. Đối chiếu Request ID từ START, JSON, END, REPORT với tên object tại `resource-inventory/YYYY/MM/DD/` theo UTC (W3-09). Kiểm tra `scan_status`, `export_status` và `error_groups`. Nếu có thể, mở lại JSON để kiểm tra nội dung.
- Sau khi thu đủ minh chứng, chọn Disable và xác nhận Disabled (W3-10). Nếu có lỗi, cũng kiểm tra và tắt lịch đã bật trước khi rời Lab. Giữ ảnh gốc ngoài repo.

[Kết quả phiên thử ngày 25/12](../../reports/week-3/eventbridge.md)
