# Tuần 3 · Giám sát Lambda ngày 23/12/2026

**Một lần quét đã được đối chiếu từ Lambda đến S3.** Lúc 23:22:40 (UTC+7), hàm `cost-opt-resource-scanner` chạy trong 4.650,29 ms. Lambda Test, CloudWatch Logs và JSON đọc lại từ S3 có cùng Request ID, thời điểm bắt đầu và số lượng tài nguyên. Trong cùng khung giờ, biểu đồ Lambda ghi nhận một lần gọi.

[Dữ liệu giám sát (CSV)](./lambda-monitoring.csv) · [Theo dõi thử nghiệm S3 Lifecycle](./lifecycle.md)

## Đối chiếu lần chạy

Dùng bí danh `W3-D2-01` cho lần chạy này trong báo cáo công khai. Ảnh gốc và Request ID đầy đủ được lưu trong hồ sơ riêng.

| Minh chứng | Quan sát | Kết luận |
|---|---|---|
| W3-04 · Lambda Test | Sự kiện đồng bộ `week3-monitoring-test`, đầu vào `{}`, phiên bản `$LATEST`. Lambda báo `Succeeded`. | Hàm trả kết quả cho người gọi. |
| W3-05 · CloudWatch Logs | `START`, bản ghi JSON, `END` và `REPORT` cùng Request ID. `scan_status=ok`, `export_status=ok`, `error_groups=[]`. | Scanner báo quét và ghi S3 thành công. |
| W3-06 · S3 | Mở JSON tại `resource-inventory/2026/12/23/<request-id>.json`. Trường `request_id` khớp tên tệp và log, `status=ok`, `errors={}`. | Đã đọc lại báo cáo và kiểm tra số liệu bên dưới. |
| W3-07 · Metrics | Một lần gọi ở khoảng 16:22 UTC. Duration hiển thị xấp xỉ 4.650 ms. | Thời gian và độ dài lần chạy phù hợp với log. Biểu đồ tổng hợp theo thời gian, không dùng để đối chiếu Request ID. |

### Minh chứng từ AWS Console

Hai ảnh được cắt từ ảnh gốc và che mã định danh. Có thể đối chiếu thời gian thực thi, thời gian tính phí và bộ nhớ giữa phần Summary và dòng REPORT.

**W3-04 · Lambda Test** — Hàm chạy trong 4.650,29 ms và dùng tối đa 113 MB.

![Tóm tắt lần chạy Lambda với bộ nhớ cấu hình 256 MB và thời gian tính phí 4.998 ms](./images/w3-04-lambda.png)

**W3-05 · CloudWatch Logs** — Bản ghi JSON giữa START và END cho thấy cả bước quét và bước ghi S3 đều trả về `ok`.

![CloudWatch Logs ghi nhận một EC2, hai EBS, không có nhóm lỗi và dòng REPORT khớp với Lambda Test](./images/w3-05-cloudwatch.png)

### Thời gian và tài nguyên của Lambda

| Chỉ số | Giá trị | Nguồn |
|---|---:|---|
| Duration | 4.650,29 ms | REPORT |
| Billed Duration | 4.998 ms | REPORT |
| Init Duration | 347,47 ms | REPORT |
| Bộ nhớ tối đa đã dùng | 113/256 MB (44,14%) | REPORT |
| Invocations (Sum) | 1 | Metrics |
| Duration (Min / Average / Max) | 4.650 / 4.650 / 4.650 ms | Metrics, làm tròn |
| Errors (Max) | 0 | Metrics |
| Throttles (Max) | 0 | Metrics |
| Success rate (Min) | 100% | Metrics |
| Concurrent executions (Max) | 1 | Metrics |

Ảnh W3-07 hiển thị **Max** cho Errors và Throttles. Chưa thu thập riêng **Sum** theo kế hoạch. Tỷ lệ thành công chỉ phản ánh khung quan sát này. Một lần chạy chưa đủ để đánh giá độ ổn định hoặc kết luận về hiệu năng.

## Kết quả kiểm kê

Trong vùng `us-east-1`, scanner lọc đồng thời theo thẻ `Project` và `Owner`. Số lượng trong log khớp với nội dung JSON trên S3.

| Tài nguyên | Kết quả lúc quét |
|---|---|
| EC2 | 1 máy `t3.micro` đang chạy |
| EBS | 2 volume gp3. Ổ 8 GiB đang gắn, ổ 1 GiB ở trạng thái `available` và được đánh dấu `unused`. |
| Elastic IP và snapshot | 0 EIP, 0 snapshot trong phạm vi quét |

Ổ 1 GiB cần được rà soát trước khi quyết định xử lý. Không thực hiện xóa hay đổi kích cỡ trong lần thử này.

### Dữ liệu để cân nhắc đổi kích cỡ EC2

Trong khoảng từ 16:00 UTC ngày 16/12 đến trước 16:00 UTC ngày 23/12, chỉ **4/168 khung giờ** có đủ các chỉ số cùng lúc. Trên dữ liệu có sẵn, CPU trung bình 0,397%, cao nhất 1,912%, CPUCreditBalance thấp nhất 39,62. NetworkIn và NetworkOut lần lượt là 6.818.404 và 387.602 byte.

Giữ `t3.micro` với quyết định `insufficient_data` vì chưa đạt ngưỡng 135 khung giờ của đồ án. Không tính các giờ thiếu dữ liệu là tải bằng 0.

## Mã nguồn và kiểm thử

- [inventory.py](../../src/resource_scanner/inventory.py) áp dụng cả hai bộ lọc thẻ khi truy vấn, kể cả EBS và AMI. Nếu không thấy volume nguồn trong phạm vi này, scanner ghi `unknown`. Không thể kết luận volume đã bị xóa.
- [lambda_function.py](../../src/resource_scanner/lambda_function.py) ghi Request ID, key S3, nhóm lỗi và trạng thái quét, xuất riêng. Nếu một API bị từ chối, kết quả có thể là `partial` dù Lambda không báo lỗi thực thi. Cần kiểm tra cả `errors` và trạng thái từng tài nguyên.
- **13/13 kiểm thử cục bộ đạt** với AWS API mô phỏng. Các ca lỗi khi quét và khi ghi S3 được kiểm tra trong [test_lambda.py](../../tests/test_lambda.py). [test_inventory.py](../../tests/test_inventory.py) kiểm tra phạm vi và phụ thuộc snapshot. Lần chạy AWS này chỉ xác nhận đường chạy thành công.
- Cấu hình quan sát được gồm Python 3.12, x86_64, `lambda_function.lambda_handler`, 256 MB, timeout 30 giây và `LabRole`. Không có biến môi trường tùy chỉnh. Phiên Console bị từ chối `iam:GetPolicy` khi xem chi tiết quyền. Không thay đổi IAM.

Minh xác nhận đã End Lab. Trạng thái EC2 sau khi kết thúc phiên chưa được kiểm tra riêng. Thử nghiệm Lifecycle ngày 22/12 vẫn chờ kiểm chứng từ 07:00 ngày 24/12 (UTC+7).
