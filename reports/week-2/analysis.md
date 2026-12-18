# Phân tích chi phí và khuyến nghị EC2

**Giữ t3.micro và kiểm tra volume gp3 1 GiB trước khi dọn.** Tại thời điểm quét, chưa có bằng chứng đủ để đổi loại máy. Nếu xác nhận volume thử nghiệm không còn dữ liệu cần giữ, việc loại bỏ volume có thể giảm 0,08 USD cho mỗi tháng lưu đủ kỳ theo đơn giá giả định.

## Dữ liệu từ Learner Lab

[Bản JSON từ S3 đã thay ID tài nguyên và ẩn tên tệp](aws-scan.json) được thu lúc 12 giờ 09 ngày 18/12/2026 giờ Việt Nam. Lambda truy vấn CloudWatch từ 05 giờ UTC ngày 11/12 đến trước 05 giờ UTC ngày 18/12, chia thành 168 khung một giờ. Chỉ 4 khung có đủ cả bốn chỉ số, tương ứng 2,38%. Số khung có dữ liệu không cho biết chính xác số giờ tính phí.

| Chỉ số | Kết quả | Cách đọc |
|---|---:|---|
| CPUUtilization | 0,365% | Trung bình các giá trị trung bình theo giờ có dữ liệu |
| CPUUtilization tối đa | 0,643% | Đỉnh trong mẫu đã đo |
| NetworkIn | 245.390 byte | Tổng lưu lượng vào trong mẫu |
| NetworkOut | 207.770 byte | Tổng lưu lượng ra trong mẫu |
| CPUCreditBalance | 36,84 credit | Giá trị thấp nhất quan sát được |

Quy tắc thử nghiệm của đồ án yêu cầu ít nhất 135/168 khung chung. Với t3.micro, CPU trung bình dưới 5%, đỉnh dưới 40% và credit tối thiểu lớn hơn 0 mới đưa máy vào danh sách xem xét. Kết quả lần này là **insufficient_data**. Không quy giờ thiếu dữ liệu thành CPU bằng 0. Cần thu thập tải đại diện trong các phiên Lab, tránh chạy máy chỉ để lấp đủ số giờ.

Khi đủ dữ liệu, cần đo RAM vì t3.nano chỉ có 0,5 GiB so với 1 GiB của t3.micro. So sánh cùng số yêu cầu HTTP và thông lượng, kiểm tra mạng, lỗi và độ trễ p95. Chỉ cân nhắc đổi nếu không phát sinh lỗi, không thiếu bộ nhớ và p95 tăng tối đa 10%. [Ba bộ dữ liệu mô phỏng](rightsizing.json) kiểm tra tải ngắn, tải thấp kéo dài và tải có đỉnh cao.

## Ước tính chuẩn hóa cho một tháng

Giả định Linux On-Demand tại us-east-1, 730 giờ cho mỗi cấu hình và gp3 giữ trọn tháng với hiệu năng cơ bản. Tham khảo [giá EC2 T3](https://aws.amazon.com/ec2/instance-types/t3/) và [ví dụ định giá gp3](https://aws.amazon.com/ebs/pricing/). Dùng 0,0104 USD/giờ cho micro, 0,0052 cho nano và giả định 0,08 USD/GB-tháng cho gp3.

| Kịch bản | EC2 (USD) | gp3 (USD) | Tổng (USD) | Giảm so với ban đầu (USD) |
|---|---:|---:|---:|---:|
| t3.micro và 9 GiB | 7,592 | 0,720 | 8,312 | 0 |
| Giữ micro và còn 8 GiB | 7,592 | 0,640 | 8,232 | 0,080 |
| Thử nano và còn 8 GiB | 3,796 | 0,640 | 4,436 | 3,876 |

![Chi phí theo kịch bản](cost.png)

Với H giờ chạy, riêng mức chênh lệch compute là H × 0,0052 USD. Mức giảm 3,876 USD gồm cả dọn ổ và đổi máy, chỉ khả thi nếu vượt qua kiểm thử. Chưa thực hiện hai thay đổi này. [Bảng CSV](cost.csv) chỉ tính EC2 và gp3, chưa gồm IPv4 công cộng, lưu lượng, S3, Lambda, CloudWatch, phụ phí credit CPU, thuế hay tín dụng Lab. Chưa đối soát hóa đơn Cost Explorer.
