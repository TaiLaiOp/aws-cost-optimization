# Ngày 2 · Xác minh kết quả dọn EBS

Ngày 31/12/2026, em xóa volume gp3 1 GiB được tạo để thử nghiệm. Console xác nhận đã xóa đúng ID. Khi quét lại, em kiểm tra ID của cả hai volume trong JSON gốc. **Ổ thử nghiệm không còn trong kết quả và ổ gốc 8 GiB vẫn giữ nguyên ID, ở trạng thái `in-use`.**

![Dung lượng gp3 giảm từ 9 xuống 8 GiB, ổ gốc giữ nguyên](ebs-comparison.png)

## Đối chiếu hai lần quét

Em dùng cùng hàm Lambda tại `us-east-1` và cùng bộ lọc Project, Owner. Cả hai lần đều ghi nhận một EC2 t3.micro đang chạy, không có Elastic IP hoặc snapshot trong phạm vi quét. Request ID và khóa S3 trên Lambda khớp với từng tệp tải về. Các tệp chia sẻ dùng bí danh thay cho ID, Owner và phần tương ứng trong khóa S3.

| Chỉ tiêu | [Trước khi xóa](before-optimization.json) | [Sau khi xóa](after-optimization.json) |
|---|---:|---:|
| Giờ quét (UTC+7) | 17:28:21 | 19:00:13 |
| Số volume gp3 | 2 | 1 |
| Số volume chưa gắn | 1 | 0 |
| Tổng dung lượng | 9 GiB | 8 GiB |
| Quét và xuất báo cáo | Thành công | Thành công |
| Thời gian thực thi Lambda | 4.442,81 ms | 3.801,93 ms |
| Chi phí lưu trữ gp3 ước tính mỗi tháng | 0,72 USD | 0,64 USD |

## Chi phí và quyết định giữ EC2

Dung lượng gp3 giảm **11,11%** so với 9 GiB ban đầu. Theo [mô hình tuần 2](../week-2/cost.csv), nếu duy trì hai cấu hình trong cùng một tháng trọn vẹn, chênh lệch chi phí lưu trữ là 0,72 − 0,64 = **0,08 USD/tháng**. Đây là mức dự báo riêng cho gp3. Em chưa xác minh khoản giảm trên hóa đơn.

Kỳ đo mới có 5/168 giờ đủ chỉ số, dưới ngưỡng 135 giờ. Em tiếp tục giữ t3.micro. Hai kỳ đo chồng lấn nên em không cộng số giờ. Hai lần chạy Lambda cũng chưa đủ để kết luận việc xóa volume làm giảm thời gian thực thi.

[Bảng số liệu CSV](ebs-comparison.csv) · [Đánh giá trước tối ưu](truoc-toi-uu.md)
