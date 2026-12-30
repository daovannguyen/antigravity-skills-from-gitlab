# Rule 1: Xác Thực Ổ Đĩa Mục Tiêu

- **Phạm vi đơn logic:** Chỉ phụ trách xác định, chuẩn hóa ổ đĩa Windows mục tiêu, nhận diện cờ chế độ thực thi/chế độ xóa và kiểm tra thông số kỹ thuật cùng quyền hệ thống của ổ đĩa đó.
- **Đầu vào:** Yêu cầu dọn dẹp của người dùng (có hoặc chưa có ký tự ổ đĩa/đường dẫn mục tiêu và các cờ tùy chọn như `--dry-run`, `--recycle-bin`).
- **Đầu ra:** `Hồ Sơ Ổ Đĩa Mục Tiêu` đầy đủ (`DriveLetter`, `DriveRole`, `DriveType`, `RecycleBinSupported`, `FreeSpaceBefore`, `IsAdmin`, `ExecutionMode`, `DeleteMode`, danh sách biến môi trường nằm trên ổ đích) hoặc trạng thái dừng khi thiếu/sai ổ đĩa.

## 1. Tiếp Nhận, Chuẩn Hóa Ổ Đĩa & Cờ Chế Độ

1. **Bắt buộc có ổ đĩa tường minh:** Nếu người dùng chỉ gọi trần `/windows-disk-cleanup` hoặc nói chung chung (ví dụ *"dọn rác ổ cứng giúp tôi"*) mà chưa nêu ổ nào, liệt kê nhanh dung lượng trống tất cả các ổ đĩa cục bộ hiện có trên máy (`DeviceID`, `VolumeName`, `FreeGB`, `SizeGB`, `FreePct` — chỉ đọc, xem Mẫu 1 trong [Mẫu Lệnh PowerShell An Toàn](../references/powershell-safe-patterns.md)) rồi **dừng lại hỏi người dùng chọn chính xác ổ đĩa** (`C:`, `D:`, `E:`, `F:`...). Tuyệt đối không tự mặc định chọn `C:`.
2. **Chuẩn hóa ký tự ổ đĩa:** Chuyển mọi dạng nhập (`"f"`, `"F:"`, `"f:\"`) về dạng ký tự in hoa duy nhất `<DriveLetter>` (ví dụ `F`) và gốc ổ `<DriveLetter>:\`.
3. **Nếu người dùng chỉ định thư mục con bên trong ổ (ví dụ `F:\Projects`):** Xác nhận phạm vi thu hẹp trong thư mục đó thay vì quét toàn ổ, nhưng vẫn khóa ký tự ổ `<DriveLetter>` để áp dụng đúng kiểm tra loại ổ và phạm vi an toàn.
4. **Nhận diện chế độ thực thi (`ExecutionMode`) & chế độ xóa (`DeleteMode`):**
   - `ExecutionMode`:
     - Mặc định: `AUTO_CLEAN` *(tự động quét và dọn ngay Tầng Tự Động Dọn không dừng hỏi duyệt trước, sau đó báo cáo kèm phần còn lại ở Rule 7)*.
     - Chuyển sang `DRY_RUN_ONLY` nếu người dùng nêu rõ cờ `--dry-run` hoặc cụm từ tương đương (*"chỉ quét thử"*, *"xem trước chưa xóa"*, *"dry run"*).
   - `DeleteMode`:
     - Mặc định: `Permanent` *(xóa vĩnh viễn an toàn 2 pha để giải phóng dung lượng trống tức thì trên ổ đĩa)*.
     - Chuyển sang `RecycleBin` nếu người dùng nêu rõ cờ `--recycle-bin` hoặc cụm từ tương đương (*"chuyển vào thùng rác"*, *"xóa mềm"*) và ổ hỗ trợ Thùng rác (`RecycleBinSupported = True`).

## 2. Kiểm Tra Tồn Tại & Phân Loại Ổ Đĩa (`Win32_LogicalDisk`)

Truy vấn đọc-chỉ thông số ổ đĩa bằng PowerShell (`Get-CimInstance -ClassName Win32_LogicalDisk`, tham khảo [Mẫu Lệnh PowerShell An Toàn](../references/powershell-safe-patterns.md)):

| Giá trị `DriveType` | Loại ổ đĩa | Hỗ trợ Thùng rác (`RecycleBinSupported`) | Hành động bắt buộc |
| :---: | :--- | :---: | :--- |
| `3` | Ổ cứng cục bộ cố định (`Fixed`) | `True` *(trên NTFS/ReFS/FAT cục bộ)* | Cho phép tiếp tục quy trình chuẩn. |
| `2` | Ổ rời USB / thẻ nhớ (`Removable`) | `False` | Cho phép tiếp tục; ép `DeleteMode = Permanent` và **đánh dấu ghi chú rõ không có Thùng rác** ở báo cáo. |
| `4` | Ổ mạng (`Network` / đường dẫn UNC) | `False` | Cho phép tiếp tục; ép `DeleteMode = Permanent` và **đánh dấu ghi chú rõ không có Thùng rác** ở báo cáo. |
| `5` hoặc không tồn tại | Ổ đĩa quang (`CD-ROM`) / ổ không tồn tại | `False` | **Dừng ngay** và báo rõ nguyên nhân cho người dùng. |

## 3. Xác Định Vai Trò Ổ Đĩa & Biến Môi Trường Liên Quan

1. **Phân loại `DriveRole`:**
   - Nếu `"${DriveLetter}:"` trùng `$env:SystemDrive` (không phân biệt hoa thường) → `DriveRole = OS_DRIVE`.
   - Ngược lại → `DriveRole = DATA_DRIVE`.
2. **Kiểm tra vị trí biến môi trường Windows:** Kiểm tra gốc ổ (`[System.IO.Path]::GetPathRoot(...)`) của `$env:TEMP`, `$env:TMP`, `$env:LOCALAPPDATA`, `$env:APPDATA`, `$env:USERPROFILE`. Chỉ ghi nhận những biến môi trường **thực sự nằm trên `<DriveLetter>:\`** để tránh quét/xóa lệch sang ổ khác khi người dùng dọn ổ phụ (hoặc khi người dùng đã chuyển `TEMP` sang ổ `D:`/`E:`/`F:`).

## 4. Đo Dung Lượng Ban Đầu & Kiểm Tra Quyền Administrator

1. Ghi nhận chính xác `Size` (tổng dung lượng) và `FreeSpaceBefore` (dung lượng trống hiện tại tính theo byte và GB/MB) của ổ đĩa chỉ định.
2. Kiểm tra phiên PowerShell hiện tại có quyền Administrator hay không (`IsAdmin = True / False`) bằng `[Security.Principal.WindowsPrincipal]`. Không tự ý nâng quyền UAC ngầm; chỉ ghi nhận để đánh dấu các nhóm hệ thống cần quyền Admin ở bước quét và báo cáo.

## 5. Định Dạng Đầu Ra Bắt Buộc

Bàn giao đối tượng **Hồ Sơ Ổ Đĩa Mục Tiêu** gồm đủ các trường:
- `DriveLetter` (ví dụ: `F`) và `RootPath` (ví dụ: `F:\`)
- `VolumeName`, `FileSystem` (NTFS/exFAT/FAT32)
- `DriveType` (`Fixed` / `Removable` / `Network`) và `RecycleBinSupported` (`True` / `False`)
- `DriveRole` (`OS_DRIVE` / `DATA_DRIVE`)
- `ExecutionMode` (`AUTO_CLEAN` / `DRY_RUN_ONLY`) và `DeleteMode` (`Permanent` / `RecycleBin`)
- `TotalSizeBytes` và `FreeSpaceBeforeBytes`
- `IsAdmin` (`True` / `False`)
- `EnvPathsOnTargetDrive` (danh sách đường dẫn biến môi trường nằm đúng trên ổ đích)
