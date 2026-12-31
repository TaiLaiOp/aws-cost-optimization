# AWS Pricing Calculator · So sánh trước và sau khi dọn EBS

Ngày 31/12/2026, em đối chiếu hai bản xuất AWS Pricing Calculator với [mô hình Python tuần 2](../week-2/cost.csv). Cả hai kịch bản đều khớp đến ba chữ số thập phân. Khi giảm 1 GB gp3, chi phí dự kiến giảm **0,08 USD/tháng**, tương đương **0,96 USD trong 12 tháng** nếu duy trì cấu hình.

![So sánh chi phí gp3 và tổng EC2 cùng gp3](pricing-comparison.png)

## Phạm vi và giả định

Em giữ một máy t3.micro Linux, Shared Instances, On-Demand tại US East (N. Virginia), sử dụng 100% trong tháng giả định 730 giờ. Phí trả trước bằng 0. Trong [kiểm kê thực tế](sau-toi-uu.md), hai volume có dung lượng 8 GiB và 1 GiB. Để so sánh phí lưu trữ, em gộp thành 9 GB theo đơn vị hiển thị của Calculator rồi đổi thành 8 GB. Máy EC2 giữ nguyên cấu hình.

| Khoản mục | Trước (USD/tháng) | Sau (USD/tháng) |
|---|---:|---:|
| EC2 theo mô hình, 730 × 0,0104 USD | 7,592 | 7,592 |
| gp3 theo mô hình, 0,08 USD/GB-tháng | 0,720 | 0,640 |
| Tổng theo Python | 8,312 | 8,232 |
| Tổng theo Calculator, mục Detailed Estimate | 8,312 | 8,232 |

Chi phí lưu trữ giảm 0,08 / 0,72 ≈ **11,11%**. Khi tính cả EC2, cùng khoản tiết kiệm đó chiếm 0,08 / 8,312 ≈ **0,96%**. Phạm vi này chưa gồm IPv4 công cộng, truyền dữ liệu, snapshot, S3, Lambda, CloudWatch, thuế hay tín dụng Lab.

## Đối chiếu với màn hình My Estimate

| Mục trong hai bản xuất | Trước | Sau |
|---|---:|---:|
| Estimate summary, USD/tháng | 8,31 | 8,23 |
| Estimate summary, USD/12 tháng | 99,72 | 98,76 |
| Detailed Estimate, USD/12 tháng | 99,74 | 98,78 |

Ví dụ, 8,23 × 12 = 98,76 USD, còn 8,232 × 12 = 98,784 USD, làm tròn thành 98,78 USD. Cả hai cách đều cho chênh lệch 0,96 USD/năm. [CSV đối chiếu](pricing-comparison.csv) giữ riêng hai cách hiển thị.

Đây là ước tính cho hai cấu hình chạy đủ tháng. [Cost Explorer ngày 31/12](cost-explorer.md) chưa có đủ dữ liệu để xác nhận mức tiết kiệm trên hóa đơn.
