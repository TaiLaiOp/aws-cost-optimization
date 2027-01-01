# Báo cáo tuần 4 · Tối ưu lưu trữ EBS và đánh giá cấu hình EC2

*Cost Optimization with Cost Explorer, Trusted Advisor, and Rightsizing*

30/12/2026 – 01/01/2027 · Giờ Việt Nam (UTC+7) · AWS Academy Learner Lab · `us-east-1`

## Kết quả chính

Em đã xóa ổ gp3 thử nghiệm 1 GiB sau khi kiểm tra mục đích sử dụng. Lần quét sau xác nhận **ổ gốc 8 GiB vẫn gắn với EC2** và không còn ổ chưa gắn trong phạm vi dự án. Dung lượng giảm từ 9 xuống 8 GiB, tương ứng 11,11%. Với cùng thời gian sử dụng, chi phí dự kiến giảm **0,08 USD/tháng**.

Em giữ nguyên máy `t3.micro`. Trong 168 giờ theo dõi gần nhất, chỉ 5 giờ có đủ chỉ số để đánh giá cấu hình. Việc chuyển sang máy nhỏ hơn cần thêm dữ liệu về tải và độ trễ.

## Ngày 1 · 30/12/2026 · Kiểm chứng hai lần quét tự động

Ở [tuần 3](../week-3/eventbridge.md), em thấy hai tệp trên S3 nhưng mới đối chiếu được một tệp với nhật ký Lambda. Tuần này, em kiểm tra cả hai lần chạy bằng cách so sánh Request ID trong CloudWatch Logs với tên tệp và trường `request_id` trong JSON tải từ S3.

Em đặt EventBridge Scheduler gọi Lambda mỗi 5 phút. Hàm quét các tài nguyên có cả hai thẻ `Project` và `Owner` của dự án. Em kiểm tra riêng trạng thái quét và trạng thái ghi tệp để phát hiện trường hợp Lambda đọc được tài nguyên nhưng không lưu được kết quả.

| Báo cáo | Lambda bắt đầu | S3 ghi nhận | Quét / ghi S3 | Đối chiếu ID |
|---|---|---|---|---|
| [Lần 1](scan-1.json) | 22:15:39 | 22:15:45 | ok / ok | Khớp |
| [Lần 2](scan-2.json) | 22:20:00 | 22:20:02 | ok / ok | Khớp |

Cả hai lần đều ghi nhận một EC2, hai ổ gp3, không có Elastic IP hoặc snapshot trong phạm vi quét. Sau khi kiểm tra, em tắt lịch lúc 22:20:56, xác nhận EC2 đã dừng và kết thúc phiên Lab ngày 30/12.

[Nhật ký ngày 1](ngay-1.md) · [Bảng đối chiếu](doi-chieu.csv) · [Sơ đồ kiến trúc HTML, tải về để mở](../../docs/architecture/so-do-kien-truc-tuan-4.html)

## Ngày 2 · 31/12/2026 · Xác minh và xử lý ổ thử nghiệm

### Ổ nào có thể xóa?

Trạng thái `available` chỉ cho biết ổ chưa gắn vào máy tại thời điểm quét. Em đối chiếu ID, dung lượng, thẻ dự án và danh sách tài nguyên đính kèm trên Console với kết quả Lambda. Sau khi xác nhận ổ 1 GiB chỉ dùng cho thử nghiệm, em xóa thủ công trên Console rồi chạy lại cùng hàm với cùng bộ lọc. Lambda chỉ thực hiện kiểm kê.

| Chỉ tiêu | [Trước · 17:28:21](before-optimization.json) | [Sau · 19:00:13](after-optimization.json) |
|---|---|---|
| EC2 | 1 máy t3.micro đang chạy | Cùng máy, đang chạy |
| Ổ gốc gp3 | 8 GiB, `in-use` | Cùng ID, 8 GiB, `in-use` |
| Ổ thử nghiệm gp3 | 1 GiB, `available` | Không còn trong kết quả |
| Số ổ chưa gắn | 1 | 0 |
| Tổng dung lượng | 9 GiB | 8 GiB |

![So sánh dung lượng trước và sau khi xóa ổ thử nghiệm](ebs-comparison.png)

Hai mốc trên là thời điểm quét. Console xác nhận xóa đúng ID giữa hai lần quét. Em dùng bí danh nhất quán trong các tệp chia sẻ để người đọc kiểm tra được ổ nào còn lại.

[Kiểm kê trước khi xóa](truoc-toi-uu.md) · [Xác minh sau khi xóa](sau-toi-uu.md) · [Số liệu EBS](ebs-comparison.csv)

### Vì sao em giữ t3.micro?

Trong kỳ từ 19 giờ ngày 24/12 đến trước 19 giờ ngày 31/12, CPU trung bình là 0,422% và cao nhất là 1,842% trong các giờ có dữ liệu. Chỉ 5/168 giờ có đủ cả bốn chỉ số CPU, lưu lượng mạng vào, lưu lượng mạng ra và số dư CPU credit. [Quy tắc của dự án](../../src/resource_scanner/rightsizing.py) yêu cầu ít nhất 135 giờ nên kết quả là `insufficient_data`. Các kỳ quét chồng lấn nên em không cộng số giờ giữa các lần chạy.

Trong Learner Lab, em bị giới hạn quyền truy cập Trusted Advisor và Compute Optimizer. Em dùng dữ liệu CloudWatch và quy tắc của dự án để đánh giá. [Thử tải tuần 3](../week-3/performance.md) ghi nhận 2.897 yêu cầu HTTP thành công trong 10 phút, độ trễ p95 đạt 551,168 ms trên t3.micro. Để đánh giá máy nhỏ hơn, em cần thu thập đủ chỉ số rồi thử hai cấu hình ở cùng mức tải và so sánh p95, RAM và tỷ lệ lỗi.

### Chi phí dự kiến thay đổi bao nhiêu?

Em giữ nguyên một EC2 Linux t3.micro On-Demand ở Bắc Virginia, giả định chạy 730 giờ/tháng. Em nhập tổng dung lượng hai ổ là 9 GB theo đơn vị của AWS Pricing Calculator rồi giảm xuống 8 GB. Bảng dưới dùng số liệu chi tiết trước khi làm tròn.

| Khoản mục | Trước (USD/tháng) | Sau (USD/tháng) | Mức giảm |
|---|---:|---:|---:|
| EC2 · 730 giờ × 0,0104 USD | 7,592 | 7,592 | 0% |
| gp3 · 0,08 USD/GB-tháng | 0,720 | 0,640 | 11,11% |
| **EC2 và gp3** | **8,312** | **8,232** | **0,96%** |

Chênh lệch 0,08 USD/tháng tương đương **0,96 USD trong 12 tháng** nếu duy trì cấu hình. Mô hình chỉ tính EC2 và dung lượng gp3. Hai kịch bản đều khớp với [phép tính Python tuần 2](../week-2/cost.csv).

[Giả định và cách làm tròn](pricing-calculator.md) · [Hai kịch bản Calculator](pricing-comparison.csv) · [Biểu đồ dự toán](pricing-comparison.png)

## Ngày 3 · 01/01/2027 · Đối chiếu Cost Explorer và hoàn thành demo

Em xuất lại dữ liệu tháng 12 theo dịch vụ và theo loại sử dụng. Với cả 31 ngày, tổng tám loại sử dụng thuộc EC2-Other khớp với số liệu theo dịch vụ. Em tách gp3 khỏi EC2-Other để tránh cộng trùng.

![Phân bổ chi phí tháng 12 trong bản xuất ngày 01/01](cost-breakdown.png)

| Phạm vi bản xuất | Chi phí (USD) |
|---|---:|
| Toàn tài khoản tháng 12, 16 dịch vụ | 0,6654718757 |
| Trong đó, EC2-Other | 0,4767413030 |
| Riêng gp3 thuộc EC2-Other | 0,4767395304 |

gp3 chiếm **71,64%** tổng chi phí trong bản xuất. Số liệu này bao gồm các ổ gp3 của tài khoản. Riêng ngày 31/12, chi phí gp3 đã cập nhật từ 0 lên 0,0048387080 USD. Dữ liệu gộp theo ngày chưa tách được từng ổ hoặc hai khoảng thời gian trước và sau khi xóa. Vì vậy, em xác nhận được dung lượng đã giảm và vẫn cần kiểm chứng mức tiết kiệm trên hóa đơn.

[Phân tích Cost Explorer](cost-explorer.md) · [Chi phí từng ngày](cost-daily.csv)

Em đã quay video demo **9 phút 24 giây**. Phần trình bày đi từ sơ đồ hệ thống đến log, kết quả quét, quyết định giữ EC2 và cách tính chi phí. Video được lưu riêng.

## Tổng kết bốn tuần

| Tuần | Kết quả |
|---|---|
| 1 · Hạ tầng | Em dựng VPC, triển khai Apache trên EC2 và chuẩn bị hai ổ EBS có mục đích sử dụng khác nhau. |
| 2 · Kiểm kê | Em triển khai Lambda dùng Python và boto3 để lọc tài nguyên theo thẻ, đọc chỉ số và lưu JSON lên S3. |
| 3 · Kiểm thử | Em hẹn lịch quét, kiểm chứng S3 Lifecycle bằng mẫu đối chứng và đo hiệu năng Apache. |
| 4 · Tối ưu | Em đối chiếu đủ hai lần quét tự động, xóa ổ thử nghiệm, xác minh ổ gốc và so sánh hai dự toán. |

Qua thử nghiệm, em rút ra hai điều. Với ổ chưa gắn, em cần xác nhận mục đích lưu dữ liệu trước khi xóa. Với EC2, em cần xem độ đầy đủ của dữ liệu trước khi dựa vào CPU trung bình để đổi cấu hình.

## Phân công và sử dụng AI

Em trực tiếp thao tác trên AWS, xác minh mục đích ổ thử nghiệm, xóa ổ, xuất dữ liệu, cấu hình hai dự toán và quay video. Em sử dụng OpenAI Codex để hỗ trợ lập trình, chạy kiểm thử, đối chiếu JSON và CSV, ẩn mã định danh, lập biểu đồ. Bộ kiểm thử cục bộ đạt **17/17**. Em kiểm tra kết quả triển khai riêng qua Console, CloudWatch và S3.

## Nhật ký Git trước khi chốt báo cáo

| Ngày và giờ | Nội dung | Commit |
|---|---|---|
| 30/12 22:50:56 | Đối chiếu hai lần chạy theo lịch | [53bf75e](https://github.com/TaiLaiOp/aws-cost-optimization/commit/53bf75eef0238c955a8bf2484c019a6ba81cf0af) |
| 30/12 22:59:52 | Tổng hợp kết quả ngày 1 | [df08b75](https://github.com/TaiLaiOp/aws-cost-optimization/commit/df08b755f7b75b17849d4513023ad5109a0838d5) |
| 31/12 17:31:41 | Kiểm kê trước tối ưu | [f7130d0](https://github.com/TaiLaiOp/aws-cost-optimization/commit/f7130d0eb38ac7f52477e09bcb4843a6e21165e6) |
| 31/12 19:06:41 | Xác minh kết quả xóa EBS | [c53ba81](https://github.com/TaiLaiOp/aws-cost-optimization/commit/c53ba81c53af91fc81be2e26fbaa98476ea3e598) |
| 31/12 19:20:27 | Phân tích chi phí tháng 12 | [3229f5e](https://github.com/TaiLaiOp/aws-cost-optimization/commit/3229f5e8165af4fdfe89226a733d0bf9107c892e) |
| 31/12 19:42:15 | Đối chiếu hai dự toán | [3510043](https://github.com/TaiLaiOp/aws-cost-optimization/commit/35100430d33d65fd48b7abaa51d73623769b02b8) |
| 31/12 19:45:23 | Hoàn thiện sơ đồ kiến trúc | [fd95143](https://github.com/TaiLaiOp/aws-cost-optimization/commit/fd95143149039cbf24128ee14b9675b1f9bb4d64) |
| 01/01 11:55:12 | Cập nhật Cost Explorer ngày 01/01 | [943a841](https://github.com/TaiLaiOp/aws-cost-optimization/commit/943a8410acd3ab845a50232e96c435691245ef3b) |
