# Ngày 2 · Kiểm kê trước khi tối ưu EC2 và EBS

Ngày 31/12/2026 lúc 17:28:21 (UTC+7), em chạy thử Lambda tại `us-east-1`. Em đối chiếu Request ID, thời điểm quét và khóa S3 trên Console với [báo cáo JSON](before-optimization.json). Cả ba đều khớp. Bản chia sẻ dùng bí danh cho mã tài nguyên, Owner, Request ID và phần tương ứng trong khóa S3.

Lambda thực thi trong 4.442,81 ms, tính phí 4.834 ms và dùng tối đa 113/256 MB. Log ghi `scan_status` và `export_status` đều là `ok`. JSON không ghi nhận lỗi.

## So sánh với hai lần quét ngày 30/12

Trong cùng phạm vi thẻ Project và Owner, mã tài nguyên và trạng thái đều khớp với [hai lần quét theo lịch](ngay-1.md).

| Tài nguyên | Ngày 30/12 | Ngày 31/12 |
|---|---|---|
| EC2 t3.micro | Đang chạy khi quét | Đang chạy khi quét |
| EBS gp3 8 GiB | Đang gắn | Đang gắn |
| EBS gp3 1 GiB | Chưa gắn | Chưa gắn |
| Elastic IP và snapshot | 0 và 0 | 0 và 0 |

## Quyết định

**Giữ t3.micro.** Từ 17h ngày 24/12 đến trước 17h ngày 31/12 (UTC+7), chỉ 3/168 khung giờ có đủ chỉ số, dưới ngưỡng 135 giờ của dự án. CPU trung bình 0,4192% và tối đa 1,7140% trong các giờ có dữ liệu. Hai kỳ đo chồng lấn nên em không cộng số giờ.

**Giữ volume 1 GiB để xác minh.** Trạng thái `available` cho biết volume chưa gắn tại thời điểm quét. Em cần kiểm tra nhu cầu lưu dữ liệu và khôi phục trước khi quyết định xóa. Tổng dung lượng gp3 trong phạm vi quét là 9 GiB. Em chưa ghi nhận khoản tiết kiệm thực tế.
