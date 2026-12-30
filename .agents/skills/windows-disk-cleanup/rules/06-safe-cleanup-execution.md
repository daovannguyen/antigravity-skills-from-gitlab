# Rule 6: Thực Thi Dọn Dẹp An Toàn

- **Phạm vi đơn logic:** Chỉ phụ trách thực thi dọn dẹp an toàn đúng các nhóm và mục `.gitignore` đã được người dùng phê duyệt trên ổ đĩa chỉ định theo đúng chế độ xóa và phương thức chuẩn Windows tương ứng, đồng thời ghi nhật ký chi tiết từng mục.
- **Đầu vào:** `Danh Sách Nhóm Đã Được Phê Duyệt` (từ Rule 5) + `Hồ Sơ Ổ Đĩa Mục Tiêu` (từ Rule 1) + bộ lọc bảo vệ của Rule 2 + [Mẫu Lệnh PowerShell An Toàn](../references/powershell-safe-patterns.md).
- **Đầu ra:** `Nhật Ký Thực Thi Dọn Dẹp` ghi đầy đủ thống kê theo từng nhóm/repo (số mục & dung lượng đã chuyển Thùng rác, đã xóa tức thì, số mục bỏ qua do khóa tệp/`MAX_PATH`, lỗi quyền).

## 1. Kiểm Tra An Toàn Lần Cuối Trước Khi Tác Động

Trước khi tác động lên từng tệp/thư mục trong mỗi nhóm đã duyệt, bắt buộc kiểm tra lại:
1. Đường dẫn chuẩn hóa nằm đúng dưới `"${DriveLetter}:\"`, không thuộc vùng cấm hệ thống và không khớp danh sách chặn cứng tệp nhạy cảm `.gitignore` của Rule 2.
2. Thuộc tính không phải `ReparsePoint` (`($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -eq 0`).
3. **Giữ nguyên thư mục cha chuẩn:** Khi dọn thư mục cache/temp hệ thống và GPU (`$env:TEMP`, `Windows\Temp`, `D3DSCache`, `NVIDIA\DXCache`, `AMD\DxCache`, `Cache\Cache_Data`, `WER\ReportQueue`, `CrashDumps`, `Adobe\Common\Media Cache*`...), **chỉ xóa tệp và thư mục con bên trong**, không xóa bản thân thư mục cha để tránh ứng dụng/driver lỗi đường dẫn. Riêng các thư mục độc lập như `C:\NVIDIA`, `C:\AMD`, `__MACOSX`, hoặc thư mục tái tạo được của repo Git (`node_modules`, `dist`, `bin`, `obj`, `Library`, `target`...) có thể chuyển cả thư mục vào Thùng rác.
4. **Cấm tuyệt đối dùng `git clean -fdX`:** Không bao giờ dùng `git clean` để xóa (vì `git clean` luôn xóa vĩnh viễn bỏ qua Thùng rác và dễ xóa nhầm `.env`). Mọi mục `.gitignore` đã duyệt đều phải xóa theo danh sách đường dẫn tường minh bằng cơ chế an toàn ở Mục 2 hoặc Mục 5 bên dưới.

## 2. Chế Độ Mặc Định: Chuyển Vào Thùng Rác (`RecycleBin` trên ổ `Fixed`)

Áp dụng cho mọi nhóm rác tệp/thư mục và mọi mục `.gitignore` đã duyệt khi `RecycleBinSupported = True` và người dùng giữ chế độ mặc định:
1. Nạp thư viện .NET: `Add-Type -AssemblyName Microsoft.VisualBasic -ErrorAction Stop`.
2. Dùng chính xác hai hằng enum đã kiểm chứng:
   - `[Microsoft.VisualBasic.FileIO.UIOption]::OnlyErrorDialogs` *(tuyệt đối không dùng `AllDialogs` gây treo hộp thoại và không dùng tên sai `NoUI`)*
   - `[Microsoft.VisualBasic.FileIO.RecycleOption]::SendToRecycleBin`
3. Kiểm tra bằng `Test-Path -LiteralPath $p -PathType Container`:
   - Thư mục (đã xác nhận sạch `ReparsePoint` & sạch tệp nhạy cảm): gọi `[Microsoft.VisualBasic.FileIO.FileSystem]::DeleteDirectory($p, 'OnlyErrorDialogs', 'SendToRecycleBin')`.
   - Tệp: gọi `[Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile($p, 'OnlyErrorDialogs', 'SendToRecycleBin')`.
4. **Rào chắn đường dẫn dài (`MAX_PATH >= 260`):** `FileSystem` dùng Win32 `SHFileOperation` nên dễ lỗi khi đường dẫn `>= 260` ký tự (hoặc thư mục `node_modules` lồng quá sâu). Không tự ý chuyển sang xóa vĩnh viễn; ghi nhận mục đó là `Bỏ qua (đường dẫn dài >= 260 ký tự)` để báo người dùng ở Rule 7.
5. **Bọc `try / catch` từng mục:** Khi gặp tệp đang mở (`IOException`) hoặc thiếu quyền (`UnauthorizedAccessException`), không dừng cả đợt dọn — ghi nhận `Bỏ qua (đang bị sử dụng / thiếu quyền)` và tiếp tục mục kế tiếp.

## 3. Dọn Thùng Rác Đúng Ổ Đĩa Chỉ Định (`ClearRecycleBin`)

Chỉ chạy khi người dùng phê duyệt riêng nhóm Thùng rác của ổ `<DriveLetter>:`:
- Bắt buộc truyền rõ `-DriveLetter`:
  `Clear-RecycleBin -DriveLetter <DriveLetter> -Force -ErrorAction Stop`
- **Cấm tuyệt đối** chạy `Clear-RecycleBin -Force` thiếu `-DriveLetter`.

## 4. Nhóm Công Cụ Chuẩn Microsoft (`NativeTool`, chỉ `OS_DRIVE`)

Chỉ chạy khi người dùng đã phê duyệt nhóm tương ứng và đủ quyền:
1. **Delivery Optimization Cache:** `Delete-DeliveryOptimizationCache -Force` (khuyến nghị Admin).
2. **Windows Update Download Cache (`$env:SystemDrive\Windows\SoftwareDistribution\Download`):**
   - Bắt buộc `IsAdmin = True`. Bọc trong `try / finally`: dừng dịch vụ `wuauserv` → dọn nội dung bên trong `Download` → **luôn khởi động lại `wuauserv` trong `finally`** dù thành công hay lỗi.
3. **WinSxS Component Store:**
   - Bắt buộc `IsAdmin = True`. Chạy `Dism.exe /Online /Cleanup-Image /StartComponentCleanup`.
   - **Cấm tự ý thêm `/ResetBase`** trừ khi người dùng chủ động yêu cầu tường minh.
4. **Microsoft Store Cache:** Chỉ chạy `wsreset.exe` khi người dùng yêu cầu riêng.

## 5. Chế Độ Xóa Vĩnh Viễn (`Permanent`)

Chỉ kích hoạt khi người dùng **yêu cầu xóa vĩnh viễn tường minh** ở Rule 5 hoặc đã xác nhận cảnh báo trên ổ `Removable` / `Network`:
1. Dùng `Remove-Item -LiteralPath $target -Force -ErrorAction Stop` bọc `try / catch` từng mục.
2. Khi đường dẫn dài `>= 260` ký tự trên ổ cục bộ (đặc biệt `node_modules` lồng sâu), thêm tiền tố `\\?\` (`"\\?\$fullPath"`) cho `-LiteralPath`.
3. Với thư mục con, duyệt xóa từ cấp lá lên gốc sau khi đã lọc bỏ mọi `ReparsePoint` — không truyền mù thư mục chưa kiểm tra vào `Remove-Item -Recurse -Force`.

## 6. Định Dạng Đầu Ra Bắt Buộc

Bàn giao **Nhật Ký Thực Thi Dọn Dẹp** gồm thống kê chi tiết theo từng nhóm/repo:
- `Mã nhóm / Repo`, `Chế độ thực thi` (`RecycleBin` / `ClearRecycleBin` / `NativeTool` / `Permanent`)
- `RecycledBytes` & `DeletedImmediatelyBytes`
- `SucceededCount`, `SkippedLockedCount`, `SkippedLongPathCount`, `ErrorCount`
- Tối đa `5–10` dòng lý do tiêu biểu cho các mục bị bỏ qua hoặc lỗi (nếu có).
