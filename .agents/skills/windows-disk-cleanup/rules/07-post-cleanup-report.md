# Rule 7: Kiểm Chứng & Báo Cáo Hậu Dọn Dẹp

- **Phạm vi đơn logic:** Chỉ phụ trách đo kiểm chứng lại dung lượng trống của ổ đĩa mục tiêu sau khi dọn, quét nhanh phân bổ Top thư mục lớn còn lại trên ổ, xuất báo cáo tổng kết kết quả kèm danh sách mục chờ duyệt còn lại (`DeferredReviewList`), và gợi ý dọn tiếp 1 bước nếu cần.
- **Đầu vào:** `Hồ Sơ Ổ Đĩa Mục Tiêu` (`DriveLetter`, `TotalSizeBytes`, `FreeSpaceBeforeBytes`, `RecycleBinSupported`, `IsAdmin`, `DeleteMode`) + `Nhật Ký Thực Thi Dọn Dẹp` (từ Rule 6, nếu có chạy) + `DeferredReviewList` & `ProtectedSummary` (từ Rule 5).
- **Đầu ra:** `Báo Cáo Hậu Dọn Dẹp` hoàn chỉnh bằng tiếng Việt gửi người dùng, kèm tương tác chọn dọn tiếp (nếu đạt ngưỡng ở Mục 4).

## 1. Đo Kiểm Chứng Dung Lượng & Quét Phân Bổ Thư Mục Còn Lại

1. **Đo lại dung lượng trống:** Truy vấn lại `FreeSpace` của đúng ổ `<DriveLetter>:` bằng `Get-CimInstance -ClassName Win32_LogicalDisk -Filter "DeviceID='${DriveLetter}:'"` để lấy `FreeSpaceAfterBytes` và tỉ lệ trống `FreePctAfter`.
2. **Tính dung lượng giải phóng tức thì:** `ImmediateFreedBytes = FreeSpaceAfterBytes - FreeSpaceBeforeBytes` (nếu âm nhẹ do tiến trình nền vừa ghi dữ liệu, ghi nhận `~0 MB` kèm chú thích ngắn).
3. **Quét nhanh phân bổ Top thư mục lớn còn lại trên ổ (`Get-TopLevelDiskUsageSafe`):**
   - Thực hiện quét chỉ-đọc cấp 1 trên `<DriveLetter>:\` (bỏ qua `ReparsePoint`, `System Volume Information`, `$Recycle.Bin`, tham khảo Mẫu 7 trong [Mẫu Lệnh PowerShell An Toàn](../references/powershell-safe-patterns.md)) để lấy Top 5–10 thư mục chiếm dung lượng lớn nhất còn lại kèm nhãn `Repo Git` / `Ngoài Git`.
   - Bước này giúp người dùng thấy ngay **toàn cảnh 100% dung lượng còn lại trên ổ** trong cùng một báo cáo mà không cần hỏi thêm *"còn xóa được gì nữa không"*.

## 2. Phân Biệt Rõ Hai Chỉ Số Dung Lượng (Bắt Buộc)

1. **Đã giải phóng tức thì trên ổ đĩa:** `ImmediateFreedBytes` (đến từ chế độ `Permanent` mặc định, xả Thùng rác `ClearRecycleBin`, hoặc công cụ chuẩn Microsoft `NativeTool`).
2. **Đã chuyển vào Thùng rác (khôi phục được):** Tổng `RecycledBytes` (chỉ xuất hiện khi người dùng yêu cầu `--recycle-bin`; nêu rõ dung lượng này chỉ tăng trống thực sự sau khi xả Thùng rác ổ `<DriveLetter>:`).

## 3. Cấu Trúc Báo Cáo Hậu Dọn Dẹp (5 Phần Bắt Buộc)

Trình bày báo cáo tiếng Việt ngắn gọn, rõ ràng gồm 5 phần:

1. **Tóm tắt ổ đĩa `<DriveLetter>:`:**
   - Dung lượng trống trước dọn (`FreeSpaceBefore`) → Dung lượng trống sau dọn (`FreeSpaceAfter` kèm `%` trống trên tổng ổ).
   - Dung lượng **đã giải phóng tức thì** vs **đã chuyển vào Thùng rác** (nếu có).
   - Tóm tắt ngắn các vùng cấm & tệp nhạy cảm đã tự động bảo vệ (`ProtectedSummary`, ví dụ `.env`, `.idea/`, `System Volume Information`...).
2. **Bảng kết quả thực thi tự động (theo từng nhóm rác Windows & từng repo Git đã dọn):**
   `Mã nhóm / Repo` | `Phương thức` | `Thành công` | `Bỏ qua (khóa tệp)` | `MAX_PATH / Reparse` | `Lỗi` | `Dung lượng xử lý`
   *(Nếu lượt chạy không có mục `AUTO_CLEAN` nào `> 0 B`, ghi rõ 1 dòng "Phần rác Windows Tầng Xanh & `.gitignore` tái tạo được trên ổ `<DriveLetter>:` đã sạch `0 B`").*
3. **Mục bỏ qua / lỗi & ghi chú tái tạo (nếu có):**
   - Nêu ngắn gọn nguyên nhân mục bị bỏ qua (trình duyệt/IDE đang khóa tệp, lỗi quyền) và nhắc ngắn nếu có dự án Unity vừa xóa `Library/` (Unity sẽ tự reimport lại khi mở dự án), hoặc nếu xóa GPU Shader Cache (game có thể khựng nhẹ ở lần mở đầu tiên).
   - Nếu chạy `--recycle-bin`: nhắc cách khôi phục qua Recycle Bin hoặc xả bằng `Clear-RecycleBin -DriveLetter <DriveLetter>`.
4. **Còn Gì Có Thể Dọn Tiếp Trên Ổ `<DriveLetter>:`? (Bắt buộc):**
   - **4a. Các nhóm chưa tự động xóa (`DeferredReviewList`):** Liệt kê gọn theo bảng kèm đường dẫn mẫu cụ thể và dung lượng (mục `.gitignore` Mức Vàng như `output\_work/`, `input\*.mp4`, `UserSettings/`; `W5` trên ổ phụ; `Spotify\Storage`; nhóm cần Admin `W7..W10` & Công cụ chuẩn Microsoft `W11..W13` trên ổ OS).
   - **4b. Top thư mục lớn còn lại trên ổ:** Hiển thị bảng Top 5–10 thư mục chiếm dung lượng nhiều nhất còn lại trên `<DriveLetter>:\` (từ `Get-TopLevelDiskUsageSafe`), phân biệt rõ thư mục dữ liệu gốc / ngoài Git không thuộc rác tự động.
5. **Bước tiếp theo tương tác (Conditional Follow-up):**
   - **Khi `DeferredReviewList` có ít nhất 1 mục đáng kể (`>= 50 MB`) HOẶC `FreePctAfter < 20%`:**
     - Gọi `ask_question` 1 bước ngay cuối báo cáo để người dùng có thể chọn ngay:
       - Dọn tiếp từng nhóm cụ thể trong `DeferredReviewList` (chuyển lại Nhánh C của Rule 5 → Rule 6 → Rule 7), HOẶC
       - Chuyển sang quét ổ đĩa khác (`C:`, `D:`, `E:`...), HOẶC
       - Kết thúc (*"Xong rồi — Giữ nguyên"*).
   - **Khi ổ đã thoáng (`FreePctAfter >= 20%`) VÀ không còn mục chờ duyệt nào `>= 50 MB`:**
     - Kết thúc sạch với 1 dòng gợi ý ngắn (ví dụ Storage Sense / `cleanmgr.exe` nếu là ổ OS, hoặc cách gọi `/windows-disk-cleanup <Ổ khác>`), **không gọi `ask_question` thừa**.
