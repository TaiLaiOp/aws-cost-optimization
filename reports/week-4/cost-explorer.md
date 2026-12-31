# Chi phí AWS tháng 12 · Bản xuất ngày 31/12/2026

Trong 16 dịch vụ được liệt kê, tổng chi phí là **0,6525055652 USD**. Riêng dung lượng EBS gp3 chiếm **0,4670621144 USD (71,58%)**. Đây là chi phí của các volume gp3 trong phạm vi báo cáo. Dữ liệu chưa tách theo từng volume.

![Phân bổ chi phí theo dữ liệu Cost Explorer](cost-breakdown.png)

## Đối chiếu hai báo cáo

Em chọn kỳ 01–31/12/2026, độ phân giải Daily và Unblended costs. Hai tệp tải về lúc 19:11 và 19:14 (UTC+7) lần lượt nhóm theo Service và Usage type. Ở bản thứ hai, em lọc EC2 - Other và loại trừ Credit. Ảnh tổng quan bản thứ nhất không hiển thị bộ lọc cuối cùng.

Em đối chiếu từng ngày trong [bảng tổng hợp CSV](cost-daily.csv). Tổng của 8 loại sử dụng bằng cột EC2-Other ở cả 31 ngày. Trong bảng, ô chi phí trống được tính bằng 0 khi cộng. Bản xuất chưa phân bổ chi phí theo thẻ dự án.

| Thành phần | USD |
|---|---:|
| EBS:VolumeUsage.gp3 | 0,4670621144 |
| Truyền dữ liệu thuộc EC2-Other | 0,0000015963 |
| **Tổng EC2-Other** | **0,4670637107** |

Để tránh cộng trùng, biểu đồ tách gp3 khỏi EC2-Other và gộp phí truyền dữ liệu vào các khoản khác. Console làm tròn tổng EC2-Other thành 0,47 USD và tổng 16 dịch vụ thành 0,65 USD.

## So sánh với tuần 3

| Kỳ dữ liệu | [Bản xuất tuần 3](../week-3/cost.csv) (USD) | Bản xuất 31/12 (USD) |
|---|---:|---:|
| 01–25/12 | 0,4760894082 | 0,5350920062 |
| 26–31/12 | Chưa có | 0,1174135590 |

Trong kỳ trùng nhau, các ngày 10, 24 và 25/12 chênh tổng cộng 0,0590025980 USD. Em chưa xác định nguyên nhân nên dùng riêng số liệu 26–31/12 khi so sánh phần phát sinh sau ngày 25.

## Giới hạn khi đánh giá tiết kiệm

Ngày 31/12 hiển thị 0 USD trong cả hai tệp. Dữ liệu cuối kỳ có thể chưa đầy đủ. [Hai lần quét trước và sau khi xóa](sau-toi-uu.md) xác nhận dung lượng giảm từ 9 xuống 8 GiB. Mức giảm 0,08 USD cho một tháng trọn vẹn vẫn là ước tính. Để kiểm chứng trên hóa đơn, em cần dữ liệu sau khi xóa và phải tính đến thời gian lưu trữ của các volume khác.
