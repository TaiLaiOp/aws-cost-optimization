# Hiệu năng Apache trên t3.micro · 25/12/2026

**Lần đo chính đạt 4,826 yêu cầu/giây, p95 551,168 ms và 0 lỗi trên 2.897 yêu cầu.** Đây là mốc tham chiếu cho lần thử tiếp theo trên cùng đường truyền.

## Hai lần đo từ máy khách

[Chương trình đo](../../scripts/performance_test.py) · [Kiểm thử](../../tests/test_performance.py) · [CSV tổng hợp, thời gian UTC](./performance.csv)

Minh kiểm tra trang Apache trên EC2 tại us-east-1. Chương trình mở kết nối riêng cho mỗi GET, kiểm tra HTTP 200 và nội dung trang, không thử lại. Mỗi yêu cầu có timeout 5 giây. Độ trễ bao gồm đường truyền từ máy khách. P95 là giá trị thứ ⌈0,95 × N⌉ trong N thời gian thành công xếp tăng dần.

| Chỉ số | Khởi động | Đo chính |
|---|---:|---:|
| Giờ Việt Nam | 10:14:03–10:14:33 | 10:15:35–10:25:36 |
| Thời lượng thực (giây) | 30,001 | 600,314 |
| RPS mục tiêu / thực tế | 1 / 1 | 5 / 4,826 |
| Số yêu cầu đồng thời cao nhất | 1 | 5 |
| Thành công / tổng | 30/30 | 2.897/2.897 |
| Tỷ lệ lỗi | 0% | 0% |
| Trung bình (ms) | 481,448 | 490,075 |
| P95 (ms) | 497,542 | 551,168 |
| Cao nhất (ms) | 504,754 | 1.392,315 |

![So sánh độ trễ hai mức tải trên cùng EC2](./images/performance.png)

RPS thực tế bằng số yêu cầu chia thời lượng thực. Lần đo chính đạt 96,52% mục tiêu. P95 tăng khoảng 10,78% giữa hai mức tải khác nhau trên cùng máy. Chênh lệch này chưa cho phép đánh giá tác động của việc đổi loại máy. CSV lưu thống kê tổng hợp nên chưa thể tính lại phân vị từ từng yêu cầu.

## RAM và CloudWatch

| free -m (UTC+7) | Tổng MiB | Đã dùng | Trống | Bộ đệm/cache | Khả dụng | Swap |
|---|---:|---:|---:|---:|---:|---:|
| 10:09:37 | 913 | 166 | 447 | 298 | 614 | 0 |
| 10:26:03 | 913 | 175 | 438 | 299 | 605 | 0 |

RAM đã dùng tăng 9 MiB giữa hai lần đọc. Hai mốc này chưa cho biết mức dùng cao nhất trong lúc thử. Các mẫu vmstat sau dòng đầu cho thấy CPU chủ yếu nhàn rỗi, không thấy hoạt động swap.

CloudWatch từ 03:00 đến 03:33:24 UTC bao phủ cả hai lần đo. Các điểm CPU hiển thị dưới 1%, lưu lượng ra và số gói tăng trong giai đoạn đo chính rồi giảm. CPUCreditBalance vẫn dương. Nhận xét dựa trên ảnh W3-15, chưa có chuỗi số liệu gốc để tính cực trị.

[Quyết định về cấu hình EC2](./cost-rightsizing.md)
