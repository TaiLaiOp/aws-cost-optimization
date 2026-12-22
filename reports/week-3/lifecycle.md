# Tuần 3 — Kiểm chứng S3 Lifecycle

**Ngày 22/12/2026 · Trạng thái `Pending`**

AWS Console cho thấy cả hai object đều tồn tại khi kiểm tra. Chỉ mẫu thử có thời điểm hết hạn, lúc **07:00 ngày 24/12/2026 (UTC+7)**. Chưa có quan sát sau mốc này để xác nhận S3 đã tự động xóa mẫu thử.

## Thiết kế thử nghiệm

Mục tiêu là kiểm tra quy tắc hết hạn có xóa đúng mẫu trong phạm vi đã chọn và giữ lại mẫu đối chứng bên ngoài phạm vi đó hay không.

- **W3-01** ghi nhận quy tắc `week-2-demo-only` ở trạng thái `Enabled`, lọc theo tiền tố `demo-expire/week-2/`. Phiên bản hiện hành hết hạn sau 1 ngày.
- **W3-02 và W3-03** ghi nhận hai lần tải cùng một tệp lên hai đường dẫn trong cùng bucket tại `us-east-1`. Bucket Versioning ở trạng thái `Disabled`. Hai object có cùng kích thước 153 byte và cùng ETag.

## Kết quả ban đầu từ AWS Console

| Thuộc tính | Mẫu thử (W3-02) | Mẫu đối chứng (W3-03) |
|---|---|---|
| Object key | `demo-expire/week-2/w3-test-20261222.txt` | `demo-control/w3-test-20261222.txt` |
| Last modified (UTC+7) | 22/12/2026 23:26:28 | 22/12/2026 23:34:17 |
| Last modified (UTC) | 22/12/2026 16:26:28 | 22/12/2026 16:34:17 |
| Expiration rule | `week-2-demo-only` | Không hiển thị (–) |
| Expiration date (UTC+7) | 24/12/2026 07:00:00 | Không hiển thị (–) |
| Expiration date (UTC) | 24/12/2026 00:00:00 | Không hiển thị (–) |

[Dữ liệu quan sát ban đầu (CSV)](./lifecycle.csv) dùng thời gian ISO 8601. Cột Last modified ghi thời điểm sửa đổi cuối do S3 hiển thị khi kiểm tra sau khi tải lên. Các ô hết hạn trống tương ứng với dấu gạch ngang trên Console. Ảnh gốc W3-01 đến W3-03 được dành cho hồ sơ riêng.

## Kiểm chứng ngày 24–25/12/2026

1. Từ 07:00 ngày 24/12 (UTC+7), kiểm tra lại cả hai key trong cùng bucket. Ghi giờ quan sát và lưu ảnh W3-11 cho mẫu thử, W3-12 cho mẫu đối chứng. Không xóa thủ công hoặc tải đè hai mẫu.
2. Chỉ ghi `Verified` khi xác nhận mẫu thử đã biến mất, mẫu đối chứng vẫn tồn tại và không có thao tác xóa thủ công. Ghi thời điểm quan sát riêng với thời điểm đủ điều kiện hết hạn.
3. Nếu mẫu thử vẫn còn, giữ `Pending` và kiểm tra lại ngày 25/12. Nếu thiếu quyền truy cập hoặc mẫu đối chứng cũng biến mất, ghi rõ bất thường và chưa kết luận thử nghiệm thành công.
