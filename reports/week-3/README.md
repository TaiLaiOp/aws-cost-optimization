# Tuần 3 · Giám sát và tối ưu chi phí AWS

**Giữ t3.micro và kiểm tra nhu cầu sử dụng volume gp3 1 GiB trước khi đề xuất thay đổi.** Phép thử trên EC2 ghi nhận 2.897 yêu cầu thành công ở 4,826 RPS. Khoảng quan sát vẫn ngắn. Chưa resize hoặc xóa tài nguyên để tính tiết kiệm.

| Ngày thực hiện | Thời gian | Kết quả và minh chứng |
|---|---:|---|
| 22/12/2026 | 50 phút | [Tạo hai mẫu Lifecycle](./lifecycle.md) · W3-01–03 |
| 23/12 | 3 giờ | [Đối chiếu Lambda, CloudWatch và S3](./monitoring.md) · W3-04–07 |
| 24/12 | 0 giờ | Chuyển phần việc sang 25/12 |
| 25/12 | 4 giờ 30 phút | [EventBridge](./eventbridge.md), [xác minh Lifecycle](./lifecycle.md), [hiệu năng](./performance.md), [chi phí](./cost-rightsizing.md) và kết thúc thử nghiệm · W3-08–17 |
| **Tổng** | **8 giờ 20 phút** | Thời gian thực tế đến 25/12 |

## Kết quả ngày 3 và 4

- Mẫu thuộc phạm vi hết hạn đã biến mất, bản đối chứng còn nguyên. Lịch 5 phút tạo hai báo cáo S3. Lần đầu có Request ID khớp CloudWatch.
- Apache đạt p95 551,168 ms, tỷ lệ lỗi 0%. RAM đã dùng tăng từ 166 lên 175 MiB giữa hai lần đọc.
- Cost Explorer ghi 0,4760894082 USD toàn tài khoản trong bản xuất 01–25/12. EBS gp3 chiếm 66,60%. [CSV chi phí](./cost.csv) · [CSV HTTP](./performance.csv).
- Scheduler đã Disabled, quy tắc SSH tạm đã gỡ và EC2 đã Stopped. Giữ nguyên hai volume và phạm vi Lifecycle. Minh xác nhận đã kết thúc phiên bằng End Lab ngày 25/12/2026. Ảnh gốc lưu riêng.

## Khai báo AI và lịch sử

Minh thao tác AWS Console, kiểm tra kết quả, cung cấp ảnh, CSV và thời gian thực tế. Theo yêu cầu “giúp triển khai cùng lúc day3 và day 4” và “đồng ý thực hiện báo cáo tổng hợp d3d4”, Codex hỗ trợ hướng dẫn, viết [mã đo](../../scripts/performance_test.py) và [kiểm thử](../../tests/test_performance.py), chạy phép đo được duyệt, đối chiếu CSV, tạo biểu đồ và soạn các tài liệu liên kết ở trên cùng [hướng dẫn EventBridge](../../infra/eventbridge/README.md). Kiểm thử cục bộ tách biệt với phép đo trên EC2.

Codex thực hiện Git theo phê duyệt của Minh. Các commit đã đẩy trước phiên 25/12 gồm [mẫu Lifecycle](https://github.com/TaiLaiOp/aws-cost-optimization/commit/40edab782d1255ad8895476ba5125b2ae9fcedd0), [scanner và kiểm thử](https://github.com/TaiLaiOp/aws-cost-optimization/commit/8df96166a646afd270f4f117b80a29996bf73989) và [giám sát](https://github.com/TaiLaiOp/aws-cost-optimization/commit/772122448d4c11e7f7151974d3088ca070a09912).

## Tuần 4

Kiểm tra tích hợp từ lịch đến JSON, đo lại ở cùng thông lượng nếu đủ điều kiện, hoàn thiện báo cáo và chuẩn bị demo tối đa 10 phút. Trình bày cách lọc tài nguyên, đối chiếu log, tính p95 và phân biệt số tiền quan sát với dự toán tháng.
