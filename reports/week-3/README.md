# Báo cáo tuần 3 · Giám sát và tối ưu chi phí AWS

**Thời gian báo cáo** · 22–25/12/2026 · Giờ Việt Nam (UTC+7)

**Môi trường** · AWS Academy Learner Lab · `us-east-1`

Tuần này, em kiểm chứng quy tắc S3 Lifecycle đã cấu hình ở tuần 2, kiểm tra kết quả quét tài nguyên trên Lambda và thử tự động hóa bằng EventBridge Scheduler. Em cũng đối chiếu số liệu hiệu năng của EC2 với chi phí ghi nhận trên Cost Explorer để xác định tài nguyên cần xem xét trước.

**Em đề xuất giữ `t3.micro` và ưu tiên kiểm tra nhu cầu sử dụng volume gp3 1 GiB chưa gắn vào máy.** Lần quét ngày 23/12 chỉ có 4 trong 168 khung giờ đủ dữ liệu. Phép thử ngày 25/12 bổ sung số đo RAM và độ trễ HTTP, nhưng thời gian đo khoảng 10 phút chưa đủ để kết luận máy nhỏ hơn sẽ đáp ứng tải dài hạn.

## Tiến độ trong tuần

| Ngày thực hiện | Thời gian | Kết quả và minh chứng |
|---|---:|---|
| Ngày 1 · 22/12/2026 | 50 phút | [Tạo hai mẫu Lifecycle](./lifecycle.md) · W3-01–03 |
| Ngày 2 · 23/12 | 3 giờ | [Đối chiếu Lambda, CloudWatch và S3](./monitoring.md) · W3-04–07 |
| Ngày 3 · 25/12 | 4 giờ 30 phút | [EventBridge](./eventbridge.md), [xác minh Lifecycle](./lifecycle.md), [hiệu năng](./performance.md), [chi phí](./cost-rightsizing.md) và kết thúc thử nghiệm · W3-08–17 |
| **Tổng** | **8 giờ 20 phút** | Thời gian thực tế đến 25/12 |

Em thực hành trong ba ngày 22, 23 và 25/12. Ngày 24/12 em không thực hành. Các mã W3-01 đến W3-17 dùng để tra cứu minh chứng trong hồ sơ thực hành. Em lưu riêng ảnh gốc và chỉ đưa các ảnh đã che thông tin tài khoản vào báo cáo công khai.

## Ngày 1 · Thiết lập thử nghiệm S3 Lifecycle

Ngày 22/12, em kiểm tra quy tắc `week-2-demo-only` trên bucket có Versioning ở trạng thái `Disabled`. Quy tắc đang bật và áp dụng thời hạn một ngày cho phiên bản hiện hành trong tiền tố `demo-expire/week-2/`. Em giữ nguyên cấu hình và tải hai bản sao của cùng một tệp lên hai vị trí để kiểm tra phạm vi tác động.

| Thuộc tính trên S3 | Mẫu thử | Mẫu đối chứng |
|---|---|---|
| Tiền tố | `demo-expire/week-2/` | `demo-control/` |
| Lần sửa cuối ngày 22/12 | 23:26:28 | 23:34:17 |
| Kích thước | 153 B | 153 B |
| Quy tắc hết hạn | `week-2-demo-only` | Không hiển thị |
| Thời điểm đủ điều kiện hết hạn | 07:00 ngày 24/12 | Không hiển thị |

Hai đối tượng trên S3 có cùng ETag. Bản lưu trên máy có kích thước 124 B, chênh lệch với 153 B trên S3. Em chưa xác định được nguyên nhân nên sử dụng số liệu từ AWS Console để so sánh hai đối tượng. Cuối ngày 1, em xác nhận quy tắc chỉ áp dụng cho mẫu thử và giữ trạng thái chờ kiểm chứng việc xóa.

[Bảng theo dõi hai mẫu từ ngày 22 đến 25/12](./lifecycle.csv)

## Ngày 2 · Kiểm tra Lambda, CloudWatch và S3

Ngày 23/12, em kiểm tra phiên bản mới của chương trình quét tài nguyên. [Bộ lọc tài nguyên](../../src/resource_scanner/inventory.py) yêu cầu đồng thời hai thẻ `Project` và `Owner` của dự án. Khi không tìm thấy volume nguồn của một snapshot trong phạm vi quét, chương trình trả về `unknown` để tránh kết luận nhầm rằng có thể xóa snapshot. [Hàm Lambda](../../src/resource_scanner/lambda_function.py) ghi riêng trạng thái quét và trạng thái xuất báo cáo lên S3.

Trước khi triển khai, bộ kiểm thử trên máy cá nhân đạt **13/13 ca mô phỏng**. Gói ZIP chứa ba tệp Python ở thư mục gốc. Em tải gói lên Lambda, giữ nguyên Python 3.12, bộ nhớ 256 MB và thời gian chờ 30 giây. Lúc 23:22:40, em chạy sự kiện đồng bộ `week3-monitoring-test` với đầu vào `{}`.

| Nguồn kiểm tra | Kết quả em ghi nhận |
|---|---|
| Lambda Test · W3-04 | `Succeeded`, thời gian thực thi 4.650,29 ms, thời gian tính phí 4.998 ms, bộ nhớ tối đa 113/256 MB. |
| CloudWatch Logs · W3-05 | Request ID khớp ở START, JSON, END và REPORT. Cả `scan_status` và `export_status` đều là `ok`, danh sách lỗi rỗng. |
| JSON trên S3 · W3-06 | Tên tệp, Request ID, thời điểm quét và số lượng tài nguyên khớp với log. |
| CloudWatch Metrics · W3-07 | Invocations (Sum) bằng 1. Errors (Max) và Throttles (Max) đều bằng 0 trong khung quan sát. |

Em đối chiếu cả ba bước thực thi, ghi log và đọc lại tệp để xác nhận báo cáo đã được lưu thành công. Một lần chạy chưa đủ để đánh giá độ ổn định dài hạn.

Kết quả trong phạm vi hai thẻ gồm 1 EC2 `t3.micro` đang chạy và 2 volume gp3. Volume 8 GiB đang gắn vào máy, volume 1 GiB chưa gắn. Em không ghi nhận Elastic IP hoặc snapshot trong phạm vi quét. Chương trình trả về `insufficient_data` vì chỉ có 4/168 khung giờ có đủ chỉ số, thấp hơn ngưỡng 135 khung giờ của dự án.

[CSV lần chạy](./lambda-monitoring.csv) · [Ảnh Lambda Test](./images/w3-04-lambda.png) · [Ảnh CloudWatch Logs](./images/w3-05-cloudwatch.png)

## Ngày 3 · Kiểm chứng Lifecycle, tự động hóa và đánh giá hiệu năng, chi phí

### Kết quả kiểm tra lại hai mẫu ngày 25/12

Lúc 09:36, em kiểm tra tiền tố cha `demo-expire/` và thấy danh sách trống. Lúc 09:37, em xác nhận mẫu đối chứng vẫn còn 153 B, cùng ETag và thời điểm sửa đổi như ngày 22/12. Em không xóa mẫu thử thủ công. **Thử nghiệm đạt cả hai tiêu chí** vì mẫu thuộc quy tắc đã biến mất và mẫu đối chứng vẫn nguyên vẹn. Mốc 07:00 ngày 24/12 là thời điểm đủ điều kiện hết hạn. Em chưa xác định được giờ S3 thực sự xóa mẫu.

### Đối chiếu lần chạy tự động với lần chạy thủ công

Em cấu hình EventBridge Scheduler gọi cùng hàm Lambda mỗi 5 phút với đầu vào `{}`. Lịch được tạo lúc 09:48:29. Trong thời gian bật lịch, em không nhấn Test thủ công.

| Chỉ số | Thủ công ngày 23/12 | Lần đầu sau khi bật lịch ngày 25/12 |
|---|---:|---:|
| Thời điểm bắt đầu | 23:22:40 | 09:49:11 |
| Thời gian thực thi | 4.650,29 ms | 4.278,47 ms |
| Bộ nhớ tối đa | 113/256 MB | 113/256 MB |
| Quét và ghi S3 | Đều thành công | Đều thành công |
| EC2 / EBS / EBS chưa gắn | 1 / 2 / 1 | 1 / 2 / 1 |

S3 hiển thị hai tệp mới lúc 09:49:16 và 09:53:33. Em đã đối chiếu tên tệp đầu tiên với Request ID trong CloudWatch. Với tệp thứ hai, em mới xác nhận sự hiện diện trên S3. Em tắt lịch và kiểm tra trạng thái `Disabled` lúc 09:55:51.

### Hiệu năng Apache trên EC2

Em dùng máy tính cá nhân để tạo tải HTTP đến Apache trên EC2. Trên máy chủ, em dùng `free -m` và `vmstat` để kiểm tra bộ nhớ và CPU. Em cũng theo dõi CPU, lưu lượng mạng và CPU credit trên CloudWatch trong cùng khoảng thời gian.

| Chỉ số | Khởi động | Đo chính |
|---|---:|---:|
| Thời lượng | 30 giây | Khoảng 10 phút |
| Yêu cầu thành công / tổng số | 30/30 | 2.897/2.897 |
| Thông lượng thực tế (yêu cầu/giây) | 1 | 4,826 |
| Độ trễ trung bình | 481,448 ms | 490,075 ms |
| Độ trễ p95 | 497,542 ms | 551,168 ms |
| Tỷ lệ lỗi | 0% | 0% |

Độ trễ đo từ máy khách bao gồm thời gian truyền qua mạng. Hai lần đo dùng cùng loại máy ở hai mức tải khác nhau. Vì vậy, em dùng kết quả này làm mốc cho lần so sánh cấu hình sau. Các điểm CPU hiển thị trên CloudWatch đều dưới 1%. RAM đã dùng tăng từ 166 MiB trước khi đo lên 175 MiB sau khi đo. Hai lần đọc chưa cho biết mức RAM cao nhất trong lúc thử tải.

[CSV kết quả HTTP](./performance.csv) · [Biểu đồ độ trễ](./images/performance.png)

### Chi phí ghi nhận và cơ hội tiết kiệm

Em đối chiếu hai bản xuất Cost Explorer theo dịch vụ và theo loại sử dụng của EC2-Other. Tổng EC2-Other khớp từng ngày từ 01 đến 25/12. Bản xuất ghi nhận **0,4760894082 USD cho toàn tài khoản**. Dữ liệu những ngày cuối kỳ có thể chưa đầy đủ.

EBS gp3 chiếm 0,3170621664 USD, tương đương 66,60% tổng chi phí tài khoản. Từ 11 đến 23/12, mỗi ngày ghi nhận khoảng 0,023226 USD cho gp3, gần với dự toán 9 GiB của tuần 2. Dữ liệu chưa tách chi phí theo từng volume nên em chưa thể quy toàn bộ số tiền này cho dự án.

Cả hai lần quét đều ghi nhận một volume chưa gắn. Em sẽ kiểm tra dữ liệu và nhu cầu khôi phục trước khi đề xuất xử lý volume 1 GiB. Theo [mô hình chi phí tuần 2](../week-2/cost.csv), nếu có thể bỏ volume này, chi phí lưu trữ ước tính giảm **0,08 USD/tháng**. Em chưa xóa volume hoặc thay đổi cấu hình EC2 nên chưa ghi nhận khoản tiết kiệm thực tế.

[CSV chi phí theo ngày](./cost.csv) · [Biểu đồ chi phí](./images/cost.png)

### Kết thúc thực hành

Em đã kết thúc Lab sau các phiên ngày 22, 23 và 25/12. Hai phiên đầu chưa có ảnh riêng xác nhận trạng thái EC2 sau khi kết thúc. Ngày 25/12, trước khi chọn **End Lab**, em đã tắt lịch, gỡ quy tắc SSH tạm thời và xác nhận EC2 ở trạng thái `Stopped`. Em giữ nguyên hai volume EBS và phạm vi áp dụng của quy tắc Lifecycle.

## Khai báo sử dụng AI

Em sử dụng OpenAI Codex để hỗ trợ lập trình, kiểm thử, đối chiếu minh chứng và soạn báo cáo.

| Hạng mục | Phần em trực tiếp thực hiện | Phần Codex hỗ trợ |
|---|---|---|
| Ngày 1 · S3 Lifecycle | Em kiểm tra quy tắc, tải hai mẫu lên S3 và ghi nhận thuộc tính của từng mẫu. | Chuẩn bị tệp mẫu, hướng dẫn thao tác, đối chiếu ảnh và lập bảng theo dõi. |
| Ngày 2 · Lambda | Em kiểm tra cấu hình, tạo sự kiện, tải gói ZIP, chạy thử trên AWS và đối chiếu kết quả trên CloudWatch và S3. | Sửa bộ lọc và cách ghi log, bổ sung kiểm thử mô phỏng, đóng gói mã nguồn và tổng hợp kết quả. |
| Ngày 3 · Tự động hóa | Em kiểm tra lại hai mẫu S3, cấu hình lịch, kiểm tra báo cáo và tắt lịch. | Soạn [hướng dẫn EventBridge](../../infra/eventbridge/README.md), đối chiếu thời gian và cập nhật kết quả Lifecycle. |
| Ngày 3 · Hiệu năng | Em viết bản sơ bộ bằng Python, kiểm tra Apache, chạy lệnh giám sát trên EC2 và duyệt mức tải. | Hoàn thiện [chương trình đo](../../scripts/performance_test.py), viết [kiểm thử](../../tests/test_performance.py), chạy kiểm thử cục bộ và tạo tải từ máy cá nhân theo phê duyệt của em. |
| Ngày 3 · Chi phí và báo cáo | Em xuất CSV, cung cấp ảnh, xác nhận thời gian làm việc và rà soát nội dung báo cáo. | Đối chiếu hai tệp CSV, tính tỷ trọng chi phí, tạo biểu đồ và hỗ trợ biên soạn báo cáo tuần. |

Sau khi bổ sung 4 ca kiểm thử hiệu năng, bộ kiểm thử cục bộ đạt 17/17 ca. Các số liệu HTTP trong báo cáo lấy từ phép đo đến EC2 thật.

## Nhật ký commit tuần 3

Em duyệt từng bước trước khi Codex thực hiện các thao tác Git trên nhánh [week-3](https://github.com/TaiLaiOp/aws-cost-optimization/tree/week-3). Nhật ký ghi giờ Việt Nam (UTC+7).

### Ngày 1 và 2 · Ba commit đã đẩy lên GitHub

| Ngày giờ commit | Hạng mục | Minh chứng | SHA đầy đủ và liên kết GitHub |
|---|---|---|---|
| 22/12 23:43:59 | Ghi nhận hai mẫu S3 Lifecycle, chờ kiểm chứng hết hạn | W3-01–03 | [40edab782d1255ad8895476ba5125b2ae9fcedd0](https://github.com/TaiLaiOp/aws-cost-optimization/commit/40edab782d1255ad8895476ba5125b2ae9fcedd0) |
| 23/12 23:53:08 | Lọc theo hai thẻ, bổ sung log Lambda và kiểm thử | 13/13 kiểm thử mô phỏng đạt | [8df96166a646afd270f4f117b80a29996bf73989](https://github.com/TaiLaiOp/aws-cost-optimization/commit/8df96166a646afd270f4f117b80a29996bf73989) |
| 23/12 23:53:09 | Đối chiếu Lambda, CloudWatch và JSON trên S3, lưu báo cáo và CSV | W3-04–07, công khai ảnh W3-04 và W3-05 đã che thông tin | [772122448d4c11e7f7151974d3088ca070a09912](https://github.com/TaiLaiOp/aws-cost-optimization/commit/772122448d4c11e7f7151974d3088ca070a09912) |

### Ngày 3 · Các commit ngày 25/12/2026 trước khi chốt báo cáo

| Giờ UTC+7 | Hạng mục | SHA đầy đủ và liên kết GitHub |
|---|---|---|
| 10:55:46 | test(s3): verify lifecycle expiration and retained control | [f72006b5b5778bbc218ccec2557ba1eb0d930d20](https://github.com/TaiLaiOp/aws-cost-optimization/commit/f72006b5b5778bbc218ccec2557ba1eb0d930d20) |
| 10:55:46 | feat(automation): verify scheduled scanner invocation | [8b37cc279f0db1daff74e988c598f3774faa9c61](https://github.com/TaiLaiOp/aws-cost-optimization/commit/8b37cc279f0db1daff74e988c598f3774faa9c61) |
| 10:55:46 | test(performance): record HTTP latency and memory measurements | [8edbe53137165f0222d69bd4ffbacd82cfb45de5](https://github.com/TaiLaiOp/aws-cost-optimization/commit/8edbe53137165f0222d69bd4ffbacd82cfb45de5) |
| 10:55:47 | docs(cost): update measured metrics and rightsizing recommendation | [2a5accef99dad67bb80e68a2b89b6857cdc4a9df](https://github.com/TaiLaiOp/aws-cost-optimization/commit/2a5accef99dad67bb80e68a2b89b6857cdc4a9df) |
| 10:55:47 | docs(report): finish week 3 progress and AI disclosure | [971df2071e082783877d85466d75430bf8c43141](https://github.com/TaiLaiOp/aws-cost-optimization/commit/971df2071e082783877d85466d75430bf8c43141) |

## Kế hoạch tuần 4

Em sẽ kiểm tra lại toàn bộ quy trình từ lúc EventBridge gọi Lambda đến khi báo cáo JSON xuất hiện trên S3. Nếu đủ điều kiện thử cấu hình khác, em sẽ so sánh hai cấu hình ở cùng mức thông lượng, theo dõi RAM, tỷ lệ lỗi và độ trễ p95.

Em sẽ hoàn thiện báo cáo và chuẩn bị phần demo 10 phút, tập trung vào cách lọc tài nguyên, đối chiếu log, tính p95 và phân biệt chi phí ghi nhận với chi phí ước tính.
