# Chi phí AWS tháng 12/2026 · Cập nhật ngày 01/01/2027

Tổng chi phí tháng 12 trong bản xuất gồm 16 dịch vụ là **0,6654718757 USD**. Dung lượng EBS gp3 chiếm **0,4767395304 USD (71,64%)**. Số này gộp các volume gp3 trong phạm vi báo cáo.

![Phân bổ chi phí theo dữ liệu Cost Explorer](cost-breakdown.png)

## Đối chiếu hai báo cáo

Em dùng hai tệp tải về ngày 01/01 lúc 11:49 và 11:51 (UTC+7), lần lượt nhóm theo Service và Usage type. Em ghép theo ngày và chỉ lấy 01–31/12/2026. Tệp Usage type có thêm dòng 01/01/2027 bằng 0 USD, nằm ngoài kỳ báo cáo. Hai CSV không lưu đầy đủ cấu hình bộ lọc trên Console.

Em đối chiếu từng ngày trong [bảng tổng hợp CSV](cost-daily.csv). Tổng của 8 loại sử dụng bằng cột EC2-Other ở cả 31 ngày. Trong bảng, ô chi phí trống được tính bằng 0 khi cộng. Bản xuất chưa phân bổ chi phí theo thẻ dự án.

| Thành phần | USD |
|---|---:|
| EBS:VolumeUsage.gp3 | 0,4767395304 |
| Truyền dữ liệu thuộc EC2-Other | 0,0000017726 |
| **Tổng EC2-Other** | **0,4767413030** |

Để tránh cộng trùng, biểu đồ tách gp3 khỏi EC2-Other và gộp phí truyền dữ liệu vào các khoản khác. Cả gp3 và EC2-Other đều chiếm 71,64% khi làm tròn đến hai chữ số thập phân.

## So sánh với tuần 3

| Kỳ dữ liệu | [Bản xuất tuần 3](../week-3/cost.csv) (USD) | Bản xuất 01/01 (USD) |
|---|---:|---:|
| 01–25/12 | 0,4760894082 | 0,5350920062 |
| 26–31/12 | Chưa có | 0,1303798695 |

Trong kỳ trùng nhau, các ngày 10, 24 và 25/12 chênh tổng cộng 0,0590025980 USD. Em chưa xác định nguyên nhân nên dùng riêng số liệu 26–31/12 khi so sánh phần phát sinh sau ngày 25.

## Giới hạn khi đánh giá tiết kiệm

So với bản xuất 31/12, tổng tháng tăng từ 0,6525055652 lên 0,6654718757 USD. Chỉ hai ngày thay đổi. Ngày 30/12 tăng thêm 0,0048387080 USD, còn ngày 31/12 từ 0 lên 0,0081276025 USD.

Riêng gp3 ngày 31/12 ghi nhận 0,0048387080 USD. Dữ liệu gộp theo ngày chưa tách chi phí trước và sau lúc xóa hoặc theo từng ổ. [Hai lần quét](sau-toi-uu.md) xác nhận dung lượng giảm từ 9 xuống 8 GiB. Mức giảm [0,08 USD/tháng](pricing-calculator.md) vẫn là ước tính cho một tháng trọn vẹn.
