# Chi phí và lựa chọn cấu hình EC2 · 25/12/2026

**Giữ t3.micro. Ưu tiên xác minh nhu cầu giữ volume gp3 1 GiB đang rời.** Chưa thay đổi kích cỡ máy hay xóa volume. Chưa ghi nhận khoản tiết kiệm thực tế.

## Chi phí toàn tài khoản từ Cost Explorer

Hai bản xuất ngày 25/12 theo dịch vụ và theo loại sử dụng của EC2-Other khớp từng ngày từ 01 đến 25/12. Tổng 17 dịch vụ là **0,4760894082 USD**, tương ứng 0,48 USD trên Console. Dữ liệu cuối kỳ có thể chưa đầy đủ. Dòng 25/12 bằng 0 trong bản xuất chưa chứng minh phiên thử miễn phí.

| Thành phần | USD | Cách xác định |
|---|---:|---|
| EBS gp3 | 0,3170621664 | EBS:VolumeUsage.gp3 |
| Truyền dữ liệu trong EC2-Other | 0,0000012367 | Phần còn lại của EC2-Other |
| EC2-Instances | 0,1156653368 | Theo dịch vụ |
| VPC | 0,0308055600 | Theo dịch vụ |
| Các dịch vụ khác | 0,0125551083 | Tổng các cột còn lại |

![Chi phí theo ngày và thành phần](./images/cost.png)

[Bảng ngày theo USD](./cost.csv) tách EC2-Other thành hai cột đầu sau ngày để tránh cộng trùng. Ô trống theo dịch vụ được tính bằng 0 khi cộng và đối chiếu với tổng ngày. Ngày 10/12 cao nhất với 0,1226949439 USD. Riêng 22–25/12, bản xuất ghi 0,0720157004 USD.

Gp3 chiếm **66,60%** tổng tài khoản và **99,9996%** của 0,3170634031 USD EC2-Other. Từ 11 đến 23/12, gp3 ghi nhận 0,0232257984 USD mỗi ngày, gần mức 9 × 0,08 / 31 ≈ 0,023225806 USD theo giả định tuần 2. CSV không tách từng volume hay lọc theo hai thẻ dự án nên chưa thể quy toàn bộ chi phí cho dự án.

## Kịch bản tháng theo giả định tuần 2

[Mô hình gốc](../week-2/cost.csv) dùng 730 giờ Linux On-Demand và gp3 cả tháng. Tổng bằng giờ × đơn giá máy + GiB × 0,08 USD. Chỉ tính máy và lưu trữ, chưa gồm mạng, IPv4 và các dịch vụ khác. Các đơn giá được giữ để so sánh với tuần 2.

| Cấu hình | USD/giờ | gp3 | USD/tháng | Giảm so với cơ sở |
|---|---:|---:|---:|---:|
| t3.micro hiện tại | 0,0104 | 9 GiB | 8,312 | — |
| t3.micro nếu bỏ volume rời | 0,0104 | 8 GiB | 8,232 | 0,080 |
| t3.nano nếu đạt kiểm thử và bỏ volume rời | 0,0052 | 8 GiB | 4,436 | 3,876 |

Mức giảm 3,876 USD đã gồm 0,080 USD lưu trữ. Cần kiểm tra chủ sở hữu, dữ liệu và nhu cầu khôi phục trước khi đề xuất xử lý volume. Không so trực tiếp kịch bản 730 giờ với tài khoản lab hoạt động gián đoạn.

## Điều kiện thử máy nhỏ hơn

Tuần 2 và lần quét 23/12 chỉ có 4/168 khung giờ chung mỗi lần. [Phép đo ngắn ngày 25/12](./performance.md) bổ sung RAM và độ trễ nhưng chưa đủ để đổi quyết định `insufficient_data`. Chỉ cân nhắc thử khi có ít nhất 135/168 khung giờ chung, CPU trung bình dưới 5%, cực đại dưới 40% và credit tối thiểu dương. Không duy trì máy chạy riêng để lấp dữ liệu.

Nếu được duyệt thử, đo lại cả hai cấu hình ở cùng thông lượng, cùng đường truyền và nội dung. Theo dõi RAM đỉnh, tỷ lệ lỗi và yêu cầu p95 tăng tối đa 10% so với mốc cơ sở tương ứng.
