# Tuần 3 — Kiểm chứng S3 Lifecycle

**Ngày 25/12/2026 · Trạng thái `Verified` theo tiêu chí thử nghiệm**

Ngày 22/12, cả hai object đều tồn tại. Chỉ mẫu thử đủ điều kiện hết hạn lúc **07:00 ngày 24/12/2026 (UTC+7)**. Ngày 25/12, mẫu thử không còn trong danh sách S3 và mẫu đối chứng vẫn giữ nguyên thuộc tính. Người thực hiện xác nhận không xóa mẫu thử thủ công.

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

[Dữ liệu trước và sau hạn (CSV)](./lifecycle.csv) dùng thời gian ISO 8601. Last modified do S3 hiển thị. Ô hết hạn trống tương ứng với dấu gạch ngang trên Console. Ảnh gốc lưu trong hồ sơ riêng.

## Quan sát sau hạn ngày 25/12/2026

| Ảnh | Giờ chụp (UTC+7) | Kết quả trên Console |
|---|---|---|
| W3-11 | 09:36:34 | Tiền tố cha `demo-expire/` hiển thị 0 object, không còn thấy `week-2/` hoặc mẫu thử. |
| W3-12 | 09:37:26 | Mẫu đối chứng còn 153 B, Last modified và ETag khớp W3-03. Không hiển thị quy tắc hoặc ngày hết hạn. |

Giờ quan sát lấy từ tên ảnh chụp trên máy. Kết quả phù hợp với quy tắc đã cấu hình. Không có nhật ký sự kiện xóa để xác định chính xác thời điểm S3 xử lý. Không quy đổi kết quả này thành tiết kiệm trên hóa đơn.

Cùng ngày, [thử nghiệm EventBridge](./eventbridge.md) ghi nhận hai JSON mới trong `resource-inventory/`, ngoài tiền tố hết hạn. Chưa kiểm tra lại từng báo cáo cũ.
