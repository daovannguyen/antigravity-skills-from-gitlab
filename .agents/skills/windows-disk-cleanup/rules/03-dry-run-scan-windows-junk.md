# Rule 3: Quét Chỉ-Đọc Rác Hệ Thống & Ứng Dụng Windows

- **Phạm vi đơn logic:** Chỉ phụ trách quét ở chế độ chỉ-đọc các nhóm rác hệ thống, cache GPU/driver, cache ứng dụng và rác đặc trưng ổ phụ Windows trên ổ đĩa chỉ định để phân tầng (`AUTO_CLEAN` vs `DEFERRED_REVIEW`) và đo ước tính dung lượng mà không sửa đổi tệp nào.
- **Đầu vào:** `Hồ Sơ Ổ Đĩa Mục Tiêu` (từ Rule 1) + bộ lọc loại trừ từ Rule 2 + [Danh Mục Rác, Vùng Cấm & Mẫu `.gitignore`](../references/windows-junk-catalog.md).
- **Đầu ra:** `Bảng Kết Quả Quét Rác Windows` phân tầng và phân nhóm đầy đủ (kèm ghi chú các nhóm đã kiểm tra nhưng trống `0 B`).

## 1. Nguyên Tắc Chỉ-Đọc Tuyệt Đối

1. **Không ghi, không xóa, không đổi trạng thái dịch vụ:** Chỉ dùng lệnh đọc (`Get-ChildItem`, `Get-Item`, `Measure-Object`, `Test-Path`, và riêng `Dism.exe /Online /Cleanup-Image /AnalyzeComponentStore` khi `DriveRole = OS_DRIVE` và `IsAdmin = True`).
2. Luôn dùng `-LiteralPath` và `-ErrorAction SilentlyContinue`; áp dụng kiểm tra phạm vi `<DriveLetter>:\`, vùng cấm và loại trừ `ReparsePoint` của Rule 2 ngay tại cấp thư mục cha (tham khảo [Mẫu Lệnh PowerShell An Toàn](../references/powershell-safe-patterns.md)).

## 2. Kịch Bản Quét & Phân Tầng Theo Vai Trò Ổ Đĩa (`DriveRole`)

### Trường hợp A: Ổ Hệ Điều Hành (`DriveRole = OS_DRIVE`, thường là `C:`)
Quét 3 phân tầng dựa theo Mục 1 của [Danh Mục Rác, Vùng Cấm & Mẫu `.gitignore`](../references/windows-junk-catalog.md):

1. **Tầng Xanh — Tự động dọn (`AUTO_CLEAN`), không cần quyền Administrator:**
   - **W1 — User Temp & Windows Internet Cache:** Nội dung bên trong `$env:TEMP`, `$env:TMP` (nếu cùng ổ) và `$env:LOCALAPPDATA\Microsoft\Windows\INetCache`.
   - **W2 — Cache trình duyệt:** Chỉ đúng nhánh con cache (`Cache\Cache_Data`, `Code Cache`, `GPUCache`, `cache2`) của Edge, Chrome, Brave, Firefox.
   - **W3 — Cache đồ họa GPU (Shader Cache):** Tệp bên trong `%LOCALAPPDATA%\D3DSCache`, `%LOCALAPPDATA%\NVIDIA\DXCache` & `GLCache`, `%LOCALAPPDATA%\NVIDIA Corporation\NV_Cache`, `%LOCALAPPDATA%\AMD\DxCache` & `GLCache`, `%LOCALAPPDATA%\Intel\ShaderCache` *(ghi chú giữ nguyên thư mục cha)*.
   - **W4 — Cache ứng dụng nặng & Thumbnail:** Nhánh cache của Adobe Media Cache (`Media Cache Files`, `Media Cache`, `Peak Files`), VS Code, Discord, Microsoft Teams (Classic & New), Slack, Steam (`appcache\httpcache`, `logs`, `dumps`), Epic Games (`Saved\webcache*`, `Logs`, `Crashes`), và `thumbcache_*.db` / `iconcache_*.db`. *(Nếu thấy `Spotify\Storage`, tách riêng sang tầng `DEFERRED_REVIEW` Mức Vàng với ghi chú ưu tiên nút Clear Cache trong Spotify để tránh ảnh hưởng nhạc offline).*
   - **W5 — User CrashDumps:** Các tệp `.dmp` trong `%LOCALAPPDATA%\CrashDumps`.
   - **W6 — Thùng rác của ổ chỉ định:** Đo dung lượng thực tế trong `<Drive>:\$Recycle.Bin` theo đúng ổ đích (kèm đếm mục qua `Shell.Application` NameSpace(10)).
2. **Tầng Xanh-Admin — Chờ duyệt (`DEFERRED_REVIEW`), cần quyền Administrator:**
   - **W7 — Windows System Temp:** Nội dung bên trong `$env:SystemDrive\Windows\Temp`.
   - **W8 — Bộ cài driver GPU đã giải nén xong:** `$env:SystemDrive\NVIDIA`, `$env:SystemDrive\AMD`, `$env:ProgramData\NVIDIA Corporation\Downloader` *(đánh dấu rõ chỉ dọn khi không có trình cài driver đang chạy)*.
   - **W9 — Dump bộ nhớ BSOD, Minidump & WER:** `$env:SystemDrive\Windows\MEMORY.DMP`, `$env:SystemDrive\Windows\Minidump`, `$env:ProgramData\Microsoft\Windows\WER\ReportQueue` & `ReportArchive`.
   - **W10 — Windows CBS Logs xoay vòng:** Các tệp `CbsPersist_*.cab` / `CbsPersist_*.log` cũ trong `$env:SystemDrive\Windows\Logs\CBS` (bỏ qua `CBS.log` đang ghi).
   - *Lưu ý:* Không đưa `W7..W10` vào `AUTO_CLEAN`; chỉ báo cáo ở Rule 7 để người dùng chọn dọn tiếp nếu có quyền Admin.
3. **Tầng Công Cụ Chuẩn Microsoft — Chờ duyệt (`DEFERRED_REVIEW`), không xóa tay:**
   - **W11 — Delivery Optimization Cache:** Đo nhánh cache Delivery Optimization.
   - **W12 — Windows Update Download Cache:** Đo `$env:SystemDrive\Windows\SoftwareDistribution\Download`.
   - **W13 — WinSxS Component Store (chỉ khi `IsAdmin = True`):** Chạy đọc-chỉ `Dism.exe /Online /Cleanup-Image /AnalyzeComponentStore`; chỉ đưa vào danh sách chờ duyệt khi DISM khuyến nghị dọn (`Component Store Cleanup Recommended : Yes`).

### Trường hợp B: Ổ Dữ Liệu Phụ (`DriveRole = DATA_DRIVE`, ví dụ `D:`, `E:`, `F:`)
Tập trung đúng các nhóm rác thực tế trên ổ phụ (không tìm đường dẫn `C:\Windows`):

1. **Nhóm Tự động dọn (`AUTO_CLEAN`):**
   - **W1 — Thùng rác riêng ổ đích:** Đo `<Drive>:\$Recycle.Bin` (kèm đếm mục qua `Shell.Application` NameSpace(10)).
   - **W2 — Biến môi trường chuyển ổ (nếu có):** Nếu ở Rule 1 phát hiện `$env:TEMP`, `$env:TMP`, `$env:LOCALAPPDATA` hoặc `$env:APPDATA` nằm trên ổ đích, quét các nhóm Tầng Xanh tương ứng trên ổ đích.
   - **W3 — Rác metadata Windows & macOS rải rác:** Dùng duyệt cây an toàn (bỏ qua vùng cấm, `ReparsePoint` và thư mục `.git`/`node_modules` nặng) để tìm `Thumbs.db`, `ehthumbs.db`, `.DS_Store`, tệp `._*`, và thư mục `__MACOSX`.
   - **W4 — Cache ứng dụng/game cài trên ổ phụ:** Kiểm tra các nhánh cache định danh trên ổ phụ nếu tồn tại (`Steam\appcache\httpcache`/`logs`/`dumps`, `Adobe\Common\Media Cache*`, `EpicGamesLauncher\Saved\webcache*`/`Logs`/`Crashes`).
2. **Nhóm Chờ duyệt (`DEFERRED_REVIEW` — Mức Vàng):**
   - **W5 — Tệp tải dở & nhánh Temp/Cache/Logs cục bộ:**
     - Tệp tải dở bỏ quên (`*.crdownload`, `*.part`, `*.download`) có `LastWriteTime` cũ hơn **7 ngày**.
     - Các thư mục tên rõ ràng (`Temp`, `Tmp`, `Cache`, `Logs`, `CrashDumps`) ở cấp nông (`Depth <= 2`), không nằm trong repo Git (đã do Rule 4 phụ trách), chỉ lọc tệp `.tmp`, `.dmp`, `.log` cũ hơn **7 ngày**.

## 3. Quy Tắc Tổng Hợp & Giới Hạn Hiển Thị

1. **Ẩn nhóm rỗng:** Nhóm không tồn tại hoặc tổng dung lượng `= 0 B` không đưa vào bảng lựa chọn; chỉ gom vào 1 dòng ghi chú ngắn.
2. **Trích mẫu tiêu biểu:** Giữ tối đa `5–10` đường dẫn mẫu lớn nhất/đại diện cho mỗi nhóm và quy đổi dung lượng chuẩn (`KB`, `MB`, `GB`, làm tròn 2 chữ số thập phân).

## 4. Định Dạng Đầu Ra Bắt Buộc

Bàn giao **Bảng Kết Quả Quét Rác Windows** gồm các cột:
`Mã nhóm` | `Tên nhóm` | `Tầng xử lý (AUTO_CLEAN / DEFERRED_REVIEW)` | `Đường dẫn chính / mẫu tiêu biểu` | `Số mục` | `Dung lượng ước tính` | `Mức an toàn` | `Phương thức dọn đề xuất` | `Yêu cầu quyền / Ghi chú`
