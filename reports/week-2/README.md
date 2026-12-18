# Báo cáo tiến độ đồ án tuần 2

**Trường Đại học Công nghệ Kỹ thuật Thành phố Hồ Chí Minh · Khoa Công nghệ Thông tin**  
Học phần Điện toán đám mây · CLCO332779  
Đề tài *Cost Optimization with Cost Explorer, Trusted Advisor, and Rightsizing*  
GVHD TS. Huỳnh Xuân Phụng · Sinh viên Phạm Hồng Tiến Minh · MSSV 25110271  
Ngày chốt số liệu 18/12/2026 · AWS Academy Learner Lab · us-east-1

## Kết quả chính

Tuần 1, hàm thử nghiệm chỉ liệt kê EC2. Tuần 2, em triển khai Resource Scanner để kiểm kê tài nguyên, đọc CloudWatch và lưu kết quả lên S3. Lần chạy thực tế tìm thấy **một volume gp3 1 GiB chưa gắn**. Em đề xuất kiểm tra dữ liệu trên volume và giữ nguyên loại máy EC2 cho đến khi có mẫu tải đại diện.

## Tiến độ và liên kết commit

| Hạng mục | Kết quả | Commit |
|---|---|---|
| Kiểm kê EC2, EBS, EIP và snapshot | Lọc Project và Owner, kiểm tra liên kết, nguồn và AMI | [072964e](https://github.com/TaiLaiOp/aws-cost-optimization/commit/072964eb125e8b75a08b3b36d33b8f887771b797) |
| EC2 Rightsizing | Tổng hợp bốn chỉ số CloudWatch và kiểm tra độ phủ | [92932e1](https://github.com/TaiLaiOp/aws-cost-optimization/commit/92932e1b814d873021941306015fc7ae32b8be58) |
| Xuất JSON | Ghi báo cáo SSE-S3, phân biệt kết quả thiếu quyền | [815df8e](https://github.com/TaiLaiOp/aws-cost-optimization/commit/815df8e11d55aa80647ce67870d5a37fb94c70af) |
| Đóng gói và S3 Lifecycle | Công cụ triển khai và [quy tắc mẫu](../../infra/s3/demo.json) | [24bd972](https://github.com/TaiLaiOp/aws-cost-optimization/commit/24bd972fd3351d13bc8fef0290821d7fadcfee53) |
| Mô hình chi phí và thử nghiệm | [CSV](cost.csv) và [kịch bản giả lập](rightsizing.json) | [572b623](https://github.com/TaiLaiOp/aws-cost-optimization/commit/572b623f01fb6c5a81d55ac02ac2d580b69dfbb0) |
| Minh chứng kiểm thử | [Nhật ký](tests.txt), ảnh kiểm thử và biểu đồ | [03b4c93](https://github.com/TaiLaiOp/aws-cost-optimization/commit/03b4c9391807118babff485bb4f2888bb1852e51) |
| Triển khai Lambda qua Console | Mã của gói ZIP đã chạy trên Lab | [27778f1](https://github.com/TaiLaiOp/aws-cost-optimization/commit/27778f1982447281eb6b15611d71bc23238eba12) |
| **Phân tích chi phí và khuyến nghị thực tế** | [Báo cáo phân tích](analysis.md) và [JSON từ S3](aws-scan.json) | [d485620](https://github.com/TaiLaiOp/aws-cost-optimization/commit/d485620e30dd5aa5d19c5c5325edb65a869c07ec) |

Các commit trên nhánh `week-2` được thực hiện ngày 18/12/2026. Việc tách commit theo chức năng giúp truy vết từng phần. Lịch sử hiện tại chưa đáp ứng yêu cầu phân bổ commit đều trong tuần.

## Kiểm thử trên AWS

Lambda `cost-opt-resource-scanner` chạy Python 3.12 với 256 MB bộ nhớ. Lúc 12 giờ 09 giờ Việt Nam, hàm trả về `ok` với danh sách lỗi rỗng. Thời gian thực thi 4.224,86 ms, thời gian tính phí 4.548 ms và bộ nhớ tối đa 113 MB. Phạm vi gồm tài nguyên có cả `Project=CostOptimization` và `Owner=25110271`.

| Đối tượng | Quan sát trên Lab | Diễn giải và kiểm thử đối chứng |
|---|---|---|
| EC2 | 1 t3.micro đang chạy | Console hiển thị 3/3 kiểm tra đạt. Chưa đủ mẫu để giảm kích cỡ. |
| EBS | 2 gp3, tổng 9 GiB | Ổ 8 GiB đang dùng. Ổ 1 GiB ở trạng thái available và không có attachment. Chưa xác định thời gian bỏ trống. |
| Elastic IP | 0 trong phạm vi | Ca giả lập phân biệt địa chỉ trống với địa chỉ đã gắn ENI hoặc có AssociationId. |
| Snapshot | 0 trong phạm vi | Ca giả lập kiểm tra nguồn còn, nguồn mất, AMI phụ thuộc và thiếu quyền. Cần kiểm tra AWS Backup, quyền chia sẻ, thời hạn giữ và nhu cầu phục hồi trước khi dọn. |

Không tạo EIP hoặc snapshot tính phí để thử nhánh phát hiện. Chưa có ca dương tính thực tế cho hai loại này. Scanner không tự xóa hoặc đổi kích cỡ tài nguyên.

### S3 và Lifecycle

Đã mở lại đối tượng JSON khoảng 1,6 KB trong `resource-inventory/2026/12/18/` trên bucket `cost-opt-report-25110271`, xác nhận SSE-S3 và đối chiếu số lượng với phản hồi Lambda. Tệp trong repo thay ID tài nguyên bằng bí danh và ẩn tên đối tượng.

Trước khi cấu hình, bucket chưa có rule. S3 xác nhận `week-2-demo-only` ở trạng thái **Enabled**, chỉ cho phiên bản hiện hành dưới `demo-expire/week-2/` hết hạn sau một ngày. Quy tắc này giới hạn thời gian giữ mẫu thử và không tác động đến báo cáo. Chưa đặt đối tượng mẫu trên Lab hoặc quan sát việc hết hạn thực tế. Chưa ghi nhận mức tiết kiệm S3.

### Chi phí và quyết định

Bốn trong 168 khung giờ có đủ dữ liệu. CPU trung bình 0,365% và đỉnh 0,643% trong mẫu. **Giữ t3.micro** vì chưa đo RAM và chưa biết mức tải cao điểm. Chi phí EC2 và gp3 ước tính 8,312 USD cho tháng chuẩn 730 giờ. Nếu chỉ bỏ ổ 1 GiB sau xác minh, tổng còn 8,232 USD. Đây là ước tính theo cấu hình, chưa có khoản tiết kiệm thực nhận. [Chi tiết cách tính và tiêu chí thử t3.nano](analysis.md).

## Minh chứng kiểm thử cục bộ

![Mười kiểm thử đạt với AWS API mô phỏng](tests.png)

Bộ kiểm thử gồm cả phân trang, lỗi quyền đọc volume, lỗi ghi S3, dữ liệu thưa, tải đột biến, hết CPU credit, cấu trúc ZIP và bảo toàn Lifecycle hiện có. Hai ảnh Console gốc được lưu riêng vì hiển thị thông tin tài khoản Lab.

## Việc tiếp theo

- Đưa mẫu vào prefix thử và mẫu đối chứng ra ngoài prefix, lưu thời điểm tạo và kiểm tra lại sau hạn.
- Đo tải HTTP, RAM, tỷ lệ lỗi và p95 trước khi thử kích cỡ nhỏ hơn. Rà soát phụ thuộc của ổ thử với người quản lý dữ liệu.
- Lên lịch quét theo kế hoạch tuần 3 và đối chiếu Cost Explorer nếu Lab cho phép.

Codex hỗ trợ viết mã, chạy kiểm thử, thao tác Console, tổng hợp dữ liệu và soạn báo cáo. Các ngưỡng đánh giá là giả định của đồ án.
