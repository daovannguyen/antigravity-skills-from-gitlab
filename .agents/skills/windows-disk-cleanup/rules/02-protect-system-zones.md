# Rule 2: Bảo Vệ Vùng Cấm, NTFS & Tệp Nhạy Cảm

- **Phạm vi đơn logic:** Chỉ phụ trách định nghĩa và áp dụng bộ lọc loại trừ tuyệt đối mọi đường dẫn cấm xóa (vùng hệ thống Windows, `Package Cache`, đường dẫn lệch ổ, liên kết NTFS `ReparsePoint` và tệp bí mật/cấu hình/CSDL/IDE trong `.gitignore`) trước mọi thao tác quét hoặc xóa.
- **Đầu vào:** `Hồ Sơ Ổ Đĩa Mục Tiêu` (từ Rule 1) + tập đường dẫn dự kiến quét hoặc danh sách ứng viên dự kiến dọn.
- **Đầu ra:** Tập đường dẫn/ứng viên hợp lệ đã loại sạch vùng cấm, `ReparsePoint` và tệp nhạy cảm, kèm danh sách mục đã được tự động chặn/bảo vệ (nếu có).

## 1. Khóa Cứng Phạm Vi Đúng Ổ Đĩa Chỉ Định

1. Chuẩn hóa mọi đường dẫn bằng `[System.IO.Path]::GetFullPath($path)`.
2. Bắt buộc kiểm tra tiền tố đường dẫn khớp chính xác `"${DriveLetter}:\"` (không phân biệt hoa thường).
3. Loại bỏ ngay mọi đường dẫn lệch sang ổ khác, kể cả khi đến từ biến môi trường (`$env:TEMP`, `$env:LOCALAPPDATA`) hay liên kết hệ thống.

## 2. Vùng Cấm Tuyệt Đối Của Hệ Điều Hành Windows

Áp dụng loại trừ cứng toàn bộ vùng cấm trong [Danh Mục Rác, Vùng Cấm & Mẫu `.gitignore`](../references/windows-junk-catalog.md):

1. **Lõi hệ điều hành & gói cài đặt hệ thống:**
   - `$env:SystemDrive\Windows\WinSxS` *(chỉ xử lý bằng `Dism.exe` ở Rule 6 khi được duyệt riêng)*
   - `$env:SystemDrive\Windows\Prefetch` *(Windows tự quản lý; xóa định kỳ làm chậm mở ứng dụng)*
   - `$env:SystemDrive\Windows\Installer` và `$env:ProgramData\Package Cache` *(lưu gói gốc MSI/WiX để sửa/gỡ Visual C++, .NET và phần mềm; xóa làm hỏng khả năng gỡ/cập nhật)*
   - `$env:SystemDrive\Windows\System32`, `SysWOW64`, `Boot`, `Fonts`, `INF`, `servicing`, `SystemApps`
2. **Thư mục hệ thống ổ đĩa & nâng cấp Windows:**
   - `Program Files`, `Program Files (x86)`, `ProgramData` ở cấp gốc *(chỉ được vào nhánh con rác định danh rõ như `WER\ReportQueue`, `NVIDIA Corporation\Downloader`)*
   - `<Drive>:\System Volume Information`, `<Drive>:\WindowsApps`, `<Drive>:\WpSystem`, `<Drive>:\Recovery`, `<Drive>:\PerfLogs`
   - `<Drive>:\Windows.old`, `<Drive>:\$WINDOWS.~BT`, `<Drive>:\$WINDOWS.~WS` *(không xóa tay; chỉ gợi ý Storage Sense hoặc `cleanmgr.exe`)*
3. **Tệp hệ thống & cấu hình ứng dụng thiết yếu:**
   - `pagefile.sys`, `hiberfil.sys`, `swapfile.sys`, `bootmgr`, `BOOTNXT`, `desktop.ini`, `NTUSER.DAT*`, `UsrClass.dat*`
   - Hồ sơ trình duyệt/ứng dụng gốc (chứa `Bookmarks`, `Cookies`, `Login Data`, `Local Storage`, `IndexedDB`, `Extensions`, `tdata` gốc) — chỉ nhắm nhánh cache con.

## 3. Rào Chắn NTFS `ReparsePoint`, Junction & Symlink

1. Bắt buộc kiểm tra `($item.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -eq 0` trước khi đi sâu vào thư mục hoặc đưa vào danh sách xóa.
2. Tuyệt đối không duyệt xuyên và không xóa đệ quy qua Junction/Symlink (`All Users`, `Documents and Settings`, `Application Data`, hoặc symlink tùy biến).

## 4. Chặn Cứng Tệp Bí Mật, Cấu Hình, CSDL & IDE Trong `.gitignore`

Kể cả khi một tệp/thư mục khớp `.gitignore`, **bắt buộc loại trừ vĩnh viễn khỏi mọi đề xuất xóa** nếu khớp bất kỳ mẫu nào sau đây (chi tiết đầy đủ tại [Danh Mục Rác, Vùng Cấm & Mẫu `.gitignore`](../references/windows-junk-catalog.md)):

1. **Biến môi trường & bí mật:** `.env`, `.env.*`, `*.env`, `*secret*`, `*secrets*`, `*credential*`, `credentials*.json`, `service-account*.json`, `google-services.json`, `GoogleService-Info.plist`, `appsettings.Development.json`, `appsettings.Local.json`, `local.settings.json`, `local.properties`.
2. **Khóa mã hóa & chứng chỉ:** `*.pem`, `*.key`, `*.p12`, `*.pfx`, `*.jks`, `*.keystore`, `*.crt`, `*.cer`, `id_rsa*`, `id_ed25519*`.
3. **Cơ sở dữ liệu cục bộ & dữ liệu người dùng:** `*.sqlite`, `*.sqlite3`, `*.db`, `*.mdb`, `*.accdb`, `*.mdf`, `*.ldf`, `*.bak`.
   - *Ngoại lệ định danh rõ:* (a) `Thumbs.db`, `ehthumbs.db`, `thumbcache_*.db`, `iconcache_*.db` ở đúng vùng rác/cache Windows; (b) các tệp `.db` cache nội bộ do Unity tự sinh bên trong chính thư mục tái tạo `Library/` (như `Library\ShaderCache.db`, `Library\Search\propertyDatabase.db`) khi đang xử lý mục `Library/` thuộc `GIT_REGENERABLE`. Mọi tệp `.db`/`.sqlite*` nằm ngoài nhánh `Library/` hoặc nằm trong thư mục dự án con Mức Vàng chưa xác định vẫn bị **chặn cứng**.
4. **Cấu hình IDE cá nhân & giấy phép:** `.vscode/`, `.idea/`, `*.suo`, `*.user`, `*.lic`, `*.license`.
5. **Kiểm tra lồng sâu với thư mục ignored Mức Vàng:** Nếu một thư mục ignored không nằm trong danh sách thư mục tái tạo được chuẩn (ví dụ thư mục `local/`, `config/`, `data/`, hoặc thư mục dự án con không có `.git` riêng), kiểm tra nhanh bên trong xem có chứa tệp nhạy cảm thuộc 4 nhóm trên không; nếu có → **chặn cả thư mục hoặc loại riêng các tệp nhạy cảm đó**.

## 5. Cấm Quét Xóa Mù Theo Đuôi Tệp Toàn Ổ

Không bao giờ chạy lệnh xóa toàn cục `*.tmp`, `*.log`, `*.bak`, `*.old` trên gốc ổ đĩa; chỉ xử lý rác theo đường dẫn định danh (Rule 3) hoặc kết quả đã lọc từ Git (Rule 4).

## 6. Định Dạng Đầu Ra Bắt Buộc

Bàn giao cho Rule 3, Rule 4 hoặc Rule 6:
- **Tập đường dẫn/ứng viên hợp lệ:** Đúng ổ `<DriveLetter>:\`, sạch vùng cấm, sạch `ReparsePoint`, sạch tệp nhạy cảm.
- **Danh sách mục đã tự động chặn/bảo vệ:** Đường dẫn + lý do chặn (`Vùng cấm hệ thống`, `ReparsePoint`, `Lệch ổ đĩa`, hoặc `Tệp nhạy cảm trong .gitignore`).
