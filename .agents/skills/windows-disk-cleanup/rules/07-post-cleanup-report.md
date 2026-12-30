# Rule 7: Kiểm Chứng & Báo Cáo Hậu Dọn Dẹp

- **Phạm vi đơn logic:** Chỉ phụ trách đo kiểm chứng lại dung lượng trống của ổ đĩa mục tiêu sau khi dọn và xuất báo cáo tổng kết kết quả kèm hướng dẫn khôi phục hoặc bước tiếp theo.
- **Đầu vào:** `Hồ Sơ Ổ Đĩa Mục Tiêu` (`DriveLetter`, `FreeSpaceBeforeBytes`, `RecycleBinSupported`, `IsAdmin`) + `Nhật Ký Thực Thi Dọn Dẹp` (từ Rule 6).
- **Đầu ra:** `Báo Cáo Hậu Dọn Dẹp` hoàn chỉnh bằng tiếng Việt gửi người dùng.

## 1. Đo Kiểm Chứng Dung Lượng Sau Dọn

1. Truy vấn lại `FreeSpace` của đúng ổ `<DriveLetter>:` bằng `Get-CimInstance -ClassName Win32_LogicalDisk -Filter "DeviceID='${DriveLetter}:'"` để lấy `FreeSpaceAfterBytes`.
2. Tính độ chênh lệch dung lượng trống tức thì trên ổ đĩa:
   `ImmediateFreedBytes = FreeSpaceAfterBytes - FreeSpaceBeforeBytes` (nếu âm do hệ điều hành vừa ghi tạm dữ liệu nền trong lúc chạy, ghi nhận `~0 MB` kèm chú thích ngắn).

## 2. Phân Biệt Rõ Hai Chỉ Số Dung Lượng (Bắt Buộc)

Khi dọn ở chế độ mặc định **chuyển vào Thùng rác (`RecycleBin`) trên cùng ổ `<DriveLetter>:`**, tệp/thư mục chỉ được chuyển vào `<DriveLetter>:\$Recycle.Bin` nên **dung lượng trống hiển thị của ổ chưa tăng ngay**. Báo cáo bắt buộc tách minh bạch hai chỉ số:

1. **Đã chuyển vào Thùng rác (an toàn, khôi phục được):** Tổng `RecycledBytes` — nêu rõ dung lượng này sẽ giải phóng hoàn toàn trên ổ `<DriveLetter>:` sau khi người dùng kiểm tra máy/dự án ổn định và xả Thùng rác của ổ đó.
2. **Đã giải phóng tức thì trên ổ đĩa:** `ImmediateFreedBytes` (đến từ việc xả Thùng rác ổ chỉ định, công cụ chuẩn Microsoft, hoặc chế độ xóa vĩnh viễn).

## 3. Cấu Trúc Báo Cáo Hậu Dọn Dẹp

Trình bày báo cáo tiếng Việt ngắn gọn, rõ ràng gồm 4 phần:

1. **Tóm tắt ổ đĩa `<DriveLetter>:`:**
   - Dung lượng trống trước dọn (`FreeSpaceBefore`) → Dung lượng trống sau dọn (`FreeSpaceAfter`).
   - Tổng dung lượng **đã chuyển vào Thùng rác** vs **đã giải phóng tức thì**.
2. **Bảng kết quả theo từng nhóm rác Windows & từng repo Git đã duyệt:**
   `Mã nhóm / Repo` | `Phương thức` | `Thành công` | `Bỏ qua (khóa tệp)` | `Bỏ qua (MAX_PATH)` | `Lỗi quyền` | `Dung lượng xử lý`
3. **Tóm tắt các mục bị bỏ qua / lỗi (nếu có):**
   - Nêu ngắn gọn nguyên nhân phổ biến (trình duyệt/IDE đang mở khóa tệp, đường dẫn lồng sâu `>= 260` ký tự trong `node_modules`, hoặc nhóm cần quyền Administrator).
4. **Hướng dẫn khôi phục & bước tiếp theo:**
   - Nếu có mục chuyển vào Thùng rác: hướng dẫn mở **Recycle Bin** chọn **Restore** để khôi phục ngay, hoặc chạy `Clear-RecycleBin -DriveLetter <DriveLetter>` sau khi kiểm tra ổn định để giải phóng dung lượng thực sự.
   - Nếu có mục bỏ qua do `MAX_PATH >= 260` (ví dụ `node_modules` lồng quá sâu): gợi ý người dùng có thể yêu cầu xóa vĩnh viễn riêng các thư mục đó bằng tiền tố `\\?\` nếu muốn.
   - Nếu còn vùng hệ thống ngoài phạm vi PowerShell thủ công (như `Windows.old` hoặc cần dọn tự động định kỳ): gợi ý **Settings → System → Storage → Storage Sense** hoặc **Disk Cleanup (`cleanmgr.exe`)**.
