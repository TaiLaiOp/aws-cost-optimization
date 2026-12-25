# Tuần 3 · Tự động quét tài nguyên bằng EventBridge

**Kết quả ngày 25/12/2026** — Lịch đã gọi scanner theo kết quả đối chiếu của phiên thử. S3 hiển thị hai báo cáo mới. Đã xác nhận lịch ở trạng thái **Disabled** sau thử nghiệm.

## Thiết lập

Trước khi tạo lịch, Console tại `us-east-1` hiển thị 0 Lambda trigger, 0 schedule và không có scheduled rule cũ. Lịch `cost-opt-scanner-week3-demo` thuộc nhóm `default`, dùng `rate(5 minutes)`, Flexible time window Off, đích `cost-opt-resource-scanner`, payload `{}` và vai trò có sẵn `LabRole`. Giờ kết thúc đặt lúc 10:20 (UTC+7).

[Hướng dẫn tái triển khai và tắt lịch](../../infra/eventbridge/README.md) · [Mốc kiểm thử thủ công ngày 23/12](./monitoring.md)

## Diễn biến ngày 25/12

| Giờ Việt Nam | UTC | Sự kiện | Minh chứng |
|---|---|---|---|
| 09:48:29 | 02:48:29 | Created date của lịch, Console hiển thị Enabled | W3-08 |
| 09:49:11,113 | 02:49:11,113 | Lambda ghi START cho lần chạy đầu | W3-09 |
| 09:49:15,392 | 02:49:15,392 | END và REPORT cùng Request ID | W3-09 |
| 09:49:16 | 02:49:16 | Last modified của JSON thứ nhất, tên tệp khớp Request ID | W3-09 |
| 09:53:33 | 02:53:33 | Last modified của JSON thứ hai, tên tệp khác | W3-09 |
| 09:55:51 | 02:55:51 | Last modified của lịch sau thao tác Disable, trạng thái Disabled | W3-10 |

## Kiểm chứng và giới hạn

Lần đầu có `status=ok`, `scan_status=ok`, `export_status=ok` và `error_groups=[]`. Scanner ghi nhận 1 EC2, 2 EBS (1 chưa sử dụng), 0 EIP và 0 snapshot. REPORT ghi thời gian chạy 4.278,47 ms, thời gian tính phí 4.651 ms, khởi tạo 372,39 ms và bộ nhớ tối đa 113/256 MB.

Trong `resource-inventory/2026/12/25/`, hai tệp JSON cùng hiển thị 1,7 KB, lớp Standard. Hai mốc Last modified cách nhau **4 phút 17 giây**. Chu kỳ cấu hình là 5 phút. Khoảng cách giữa hai lần ghi object không cho biết chính xác khoảng cách giữa hai lần gọi Lambda.

Người thực hiện xác nhận không nhấn Lambda Test trong khoảng 09:48–09:55. Lịch Enabled, thời điểm thực thi và tên tệp khớp log là căn cứ xác nhận tự động hóa theo tiêu chí đồ án. Log không ghi trực tiếp danh tính bên gọi. Với tệp thứ hai, chỉ xác nhận sự hiện diện trên S3, chưa đối chiếu log riêng hoặc nội dung. Ảnh gốc W3-08 đến W3-10 lưu riêng.
