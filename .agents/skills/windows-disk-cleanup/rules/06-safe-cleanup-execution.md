# Rule 6: Thực Thi Dọn Dẹp An Toàn

- **Phạm vi đơn logic:** Chỉ phụ trách thực thi dọn dẹp an toàn đúng các nhóm và mục `.gitignore` trong `ExecutionQueue` trên ổ đĩa chỉ định theo đúng phương thức (`Permanent` 2 pha mặc định, `ClearRecycleBin`, `NativeTool`, hoặc `RecycleBin` khi có `--recycle-bin`), đồng thời ghi nhật ký chi tiết từng mục.
- **Đầu vào:** `ExecutionQueue` (từ Rule 5) + `Hồ Sơ Ổ Đĩa Mục Tiêu` (từ Rule 1) + bộ lọc bảo vệ của Rule 2 + [Mẫu Lệnh PowerShell An Toàn](../references/powershell-safe-patterns.md).
- **Đầu ra:** `Nhật Ký Thực Thi Dọn Dẹp` ghi đầy đủ thống kê theo từng nhóm/repo (số mục & dung lượng đã giải phóng tức thì, đã chuyển Thùng rác, số mục bỏ qua do khóa tệp/`MAX_PATH`/`ReparsePoint`, và lỗi quyền nếu có).

## 1. Kiểm Tra An Toàn Lần Cuối & Ràng Buộc Kỹ Thuật PowerShell 5.1

Trước khi tác động lên từng tệp/thư mục trong `ExecutionQueue`, bắt buộc đảm bảo:
1. **Khóa phạm vi & vùng cấm:** Đường dẫn chuẩn hóa nằm đúng dưới `"${DriveLetter}:\"`, không thuộc vùng cấm hệ thống và không khớp danh sách chặn cứng tệp nhạy cảm `.gitignore` của Rule 2.
2. **Giữ nguyên thư mục cha chuẩn với vùng cache hệ thống/GPU:** Khi dọn `$env:TEMP`, `Windows\Temp`, `D3DSCache`, `NVIDIA\DXCache`, `AMD\DxCache`, `Cache\Cache_Data`, `WER\ReportQueue`, `CrashDumps`, `Adobe\Common\Media Cache*`..., **chỉ xóa tệp và thư mục con bên trong** (`-KeepRootDir`), không xóa bản thân thư mục cha. Riêng thư mục độc lập như `C:\NVIDIA`, `C:\AMD`, `__MACOSX`, hoặc thư mục tái tạo được của repo Git (`Library`, `Builds`, `Temp`, `Logs`, `.vs`, `node_modules`, `dist`, `build`, `bin`, `obj`, `target`, `.venv`...) được xóa cả thư mục gốc.
3. **Cấm tuyệt đối `git clean -fdX`:** Mọi mục `.gitignore` đều phải xóa theo danh sách đường dẫn tường minh đã qua bộ lọc Rule 2.
4. **Ràng buộc chống lỗi & chống treo trên Windows PowerShell 5.1:**
   - Luôn đặt `$ConfirmPreference = 'None'`, truyền `-Confirm:$false` cho mọi lệnh `Remove-Item`, và truyền `-NonInteractive` khi gọi `powershell.exe -File`.
   - Tuyệt đối không viết biểu thức `(if (...) {...} else {...})` bên trong đối số phương thức .NET hoặc giá trị hashtable (luôn gán ra biến trước).
   - Không bao giờ gọi `Remove-Item` thiếu `-Recurse` lên thư mục còn tệp con (sẽ treo chờ xác nhận tương tác).
   - Nếu sinh script tạm trong thư mục scratch, **phải ghi xong file trước rồi mới chạy lệnh ở lượt gọi kế tiếp** (không chạy song song `write_file` và `run_command` trên cùng một tệp script).

## 2. Chế Độ Mặc Định: Xóa Vĩnh Viễn An Toàn 2 Pha (`Permanent`)

Áp dụng cho mọi nhóm tệp/thư mục rác và mục `.gitignore` trong `ExecutionQueue` khi `DeleteMode = Permanent` (mặc định mới, xem Mẫu 4 trong [Mẫu Lệnh PowerShell An Toàn](../references/powershell-safe-patterns.md)):

1. **Pha 1 — Pre-Verify toàn cây (`ReparsePoint` & `MAX_PATH`):**
   - Kiểm tra gốc mục tiêu không phải `ReparsePoint`. Nếu là thư mục, duyệt hàng đợi `[IO.Directory]::EnumerateDirectories` và `EnumerateFiles` (dùng tiền tố `\\?\` khi `Length >= 248`) để đếm chính xác `ReparsePoint` trên toàn bộ cây con trước khi xóa bất kỳ tệp nào.
2. **Pha 2A — Nhánh sạch (`ReparsePoint == 0`, tối ưu tốc độ cho thư mục hàng chục nghìn tệp):**
   - Duyệt từng mục con cấp 1 bên trong thư mục mục tiêu, bọc `try / catch` và gọi `Remove-Item -LiteralPath $child.FullName -Recurse -Force -Confirm:$false -ErrorAction Stop`.
   - Nếu gặp lỗi đường dẫn dài (`MAX_PATH >= 260`), tự động fallback sang `Remove-Item -LiteralPath ("Microsoft.PowerShell.Core\FileSystem::\\?\" + $child.FullName) -Recurse -Force -Confirm:$false -ErrorAction Stop`, và nếu FileSystem provider của PowerShell 5.1 vẫn từ chối, dùng `cmd.exe /c "rd /s /q \"\\?\$($child.FullName)\""` *(chỉ được phép dùng khi Pha 1 đã chứng minh chắc chắn `0 ReparsePoint`)*.
   - Cuối cùng xóa thư mục gốc rỗng (trừ khi bật `-KeepRootDir`).
3. **Pha 2B — Nhánh có chứa `ReparsePoint > 0`:**
   - Tuyệt đối không dùng `-Recurse`. Tự động chuyển sang duyệt xóa từng tệp lẻ không phải `ReparsePoint` bằng `[IO.File]::Delete($ioPath)` (gỡ thuộc tính `ReadOnly` nếu cần, thêm `\\?\` khi `Length >= 248`), sau đó xóa từng thư mục rỗng từ cấp lá lên gốc bằng `[IO.Directory]::Delete($ioDir, $false)`, bỏ qua mọi `ReparsePoint`.
4. **Bọc `try / catch` từng mục/nhánh:** Tệp đang bị khóa (`in use`) hoặc thiếu quyền chỉ được ghi nhận vào `SkippedLockedCount` / `ErrorCount` và tiếp tục xử lý các mục kế tiếp, không dừng ngang cả đợt dọn.

## 3. Dọn Thùng Rác Đúng Ổ Đĩa Chỉ Định (`ClearRecycleBin`)

Áp dụng cho nhóm Thùng rác của ổ `<DriveLetter>:` trong `ExecutionQueue`:
1. Bắt buộc truyền rõ `-DriveLetter`:
   `Clear-RecycleBin -DriveLetter <DriveLetter> -Force -ErrorAction Stop`
   (**Cấm tuyệt đối** chạy `Clear-RecycleBin -Force` thiếu `-DriveLetter`).
2. **Bọc `try / catch` & đối chiếu `Shell.Application` NameSpace(10):** Trên Windows PowerShell 5.1, `Clear-RecycleBin` đôi khi ném cảnh báo `The system cannot find the path specified` sau khi đã xóa sạch toàn bộ tệp dữ liệu `$R*` (do sót tệp metadata `$I*` mồ côi). Luôn kiểm tra lại số mục hiển thị trên `<DriveLetter>:` qua `Shell.Application` NameSpace(10) để ghi nhận chính xác kết quả thực tế thay vì báo lỗi sai.

## 4. Nhóm Công Cụ Chuẩn Microsoft (`NativeTool`, chỉ `OS_DRIVE` khi được duyệt ở Nhánh B/C)

Chỉ chạy khi người dùng đã phê duyệt nhóm tương ứng và đủ quyền:
1. **Delivery Optimization Cache:** `Delete-DeliveryOptimizationCache -Force` (khuyến nghị Admin).
2. **Windows Update Download Cache (`$env:SystemDrive\Windows\SoftwareDistribution\Download`):**
   - Bắt buộc `IsAdmin = True`. Bọc trong `try / finally`: dừng dịch vụ `wuauserv` → dọn nội dung bên trong `Download` (bỏ qua `ReparsePoint`) → **luôn khởi động lại `wuauserv` trong `finally`** dù thành công hay lỗi.
3. **WinSxS Component Store:**
   - Bắt buộc `IsAdmin = True`. Chạy `Dism.exe /Online /Cleanup-Image /StartComponentCleanup`.
   - **Cấm tự ý thêm `/ResetBase`** trừ khi người dùng chủ động yêu cầu tường minh.
4. **Microsoft Store Cache:** Chỉ chạy `wsreset.exe` khi người dùng yêu cầu riêng.

## 5. Chế Độ Tùy Chọn: Chuyển Vào Thùng Rác (`RecycleBin` khi có `--recycle-bin` trên ổ `Fixed`)

Chỉ kích hoạt khi người dùng chỉ định rõ `--recycle-bin` (*"chuyển vào thùng rác"*) và `RecycleBinSupported = True` (xem Mẫu 4b trong [Mẫu Lệnh PowerShell An Toàn](../references/powershell-safe-patterns.md)):
1. Nạp `Microsoft.VisualBasic`, dùng chính xác `[Microsoft.VisualBasic.FileIO.UIOption]::OnlyErrorDialogs` và `[Microsoft.VisualBasic.FileIO.RecycleOption]::SendToRecycleBin`.
2. Gọi `DeleteDirectory` cho thư mục và `DeleteFile` cho tệp sau khi kiểm tra không phải `ReparsePoint`.
3. Mục có đường dẫn `>= 260` ký tự (`MAX_PATH`) không tự ý chuyển sang xóa vĩnh viễn; ghi nhận `Bỏ qua (MAX_PATH >= 260)` để báo người dùng ở Rule 7.

## 6. Định Dạng Đầu Ra Bắt Buộc

Bàn giao **Nhật Ký Thực Thi Dọn Dẹp** gồm thống kê chi tiết theo từng nhóm/repo:
- `Mã nhóm / Repo`, `Phương thức thực thi` (`Permanent` / `ClearRecycleBin` / `NativeTool` / `RecycleBin`)
- `DeletedImmediatelyBytes` & `RecycledBytes`
- `SucceededCount`, `LongPathHandledCount`, `SkippedLockedCount`, `SkippedReparseCount`, `ErrorCount`
- Tối đa `5–10` dòng lý do tiêu biểu cho các mục bị bỏ qua hoặc lỗi (nếu có).
