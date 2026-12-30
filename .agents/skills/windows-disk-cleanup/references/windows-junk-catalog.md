# Danh Mục Rác Windows, Vùng Cấm & Phân Loại Mẫu `.gitignore`

Tài liệu tra cứu chuẩn cho Rule 2, Rule 3 và Rule 4, tổng hợp từ Microsoft Learn, `Winapp2`, `BleachBit` và thực hành an toàn Git trên Windows. Mọi đường dẫn quét bắt buộc **nằm đúng trên ổ `<DriveLetter>:\` được chỉ định**.

---

## 1. Nhóm Rác Trên Ổ Hệ Điều Hành (`OS_DRIVE`, thường là `C:`)

### 1.1. Tầng Xanh — Không cần quyền Administrator (An toàn cao)

| Nhóm | Đường dẫn mục tiêu *(chỉ dọn nội dung bên trong trừ khi ghi chú riêng)* | Lưu ý kỹ thuật |
| :--- | :--- | :--- |
| **User Temp & INetCache** | `$env:TEMP`, `$env:TMP`, `$env:LOCALAPPDATA\Microsoft\Windows\INetCache` | Tệp đang bị tiến trình giữ khóa sẽ tự bỏ qua an toàn. |
| **Trình duyệt (Edge/Chrome/Brave)** | `$env:LOCALAPPDATA\Microsoft\Edge\User Data\*\Cache\Cache_Data` (và `Code Cache`, `GPUCache`); tương tự với `Google\Chrome` và `BraveSoftware\Brave-Browser` | **Không** xóa thư mục gốc `User Data\Default` (chứa Bookmarks, Cookies, mật khẩu). |
| **Firefox Cache** | `$env:LOCALAPPDATA\Mozilla\Firefox\Profiles\*\cache2` | Chỉ xóa `cache2` trong `Local`; **không** chạm `$env:APPDATA\Mozilla\Firefox`. |
| **GPU Shader Cache** | `$env:LOCALAPPDATA\D3DSCache`, `$env:LOCALAPPDATA\NVIDIA\DXCache`, `...\GLCache`, `$env:LOCALAPPDATA\NVIDIA Corporation\NV_Cache`, `$env:LOCALAPPDATA\AMD\DxCache`, `...\GLCache`, `$env:LOCALAPPDATA\Intel\ShaderCache` | **Giữ nguyên thư mục cha**, chỉ xóa tệp bên trong; game có thể khựng nhẹ ở lần mở đầu tiên khi tạo lại shader. |
| **Adobe Media Cache** | `$env:APPDATA\Adobe\Common\Media Cache Files`, `...\Media Cache`, `...\Peak Files` | Thường phình 10–50 GB ở Premiere/After Effects; Adobe tự tái tạo khi mở dự án. |
| **VS Code / Discord / Teams / Slack** | `$env:APPDATA\Code\Cache`, `CachedData`, `GPUCache`, `logs`; `$env:APPDATA\discord\Cache\Cache_Data`, `Code Cache`, `GPUCache`; `$env:APPDATA\Microsoft\Teams\Cache`, `Code Cache`, `GPUCache`; `$env:LOCALAPPDATA\Packages\MSTeams_8wekyb3d8bbwe\LocalCache\Microsoft\MSTeams\EBWebView\Default\Cache`; `$env:APPDATA\Slack\Cache`, `Code Cache`, `GPUCache` | Giữ nguyên cấu hình, phiên đăng nhập và `User\settings.json`. |
| **Steam & Epic Games** | `Steam\appcache\httpcache`, `Steam\logs`, `Steam\dumps`; `$env:LOCALAPPDATA\EpicGamesLauncher\Saved\webcache*`, `...\Logs`, `...\Crashes` | Đóng Steam/Epic trước khi dọn để giảm khóa tệp. *(Nếu thấy `Spotify\Storage`, xếp Mức Vàng và khuyến nghị dùng nút Clear Cache trong Spotify để tránh mất nhạc offline).* |
| **Explorer Thumbnails** | `$env:LOCALAPPDATA\Microsoft\Windows\Explorer\thumbcache_*.db`, `iconcache_*.db` | Tệp đang bị `explorer.exe` giữ sẽ tự bỏ qua. |
| **User CrashDumps** | `$env:LOCALAPPDATA\CrashDumps\*.dmp` | Nhắc giữ lại nếu đang điều tra crash ứng dụng. |
| **Thùng rác ổ đích** | `<Drive>:\$Recycle.Bin` | Chỉ đo ở Dry-run; dọn bằng `Clear-RecycleBin -DriveLetter <Drive> -Force`. |

### 1.2. Tầng Xanh-Admin — Cần quyền Administrator

| Nhóm | Đường dẫn mục tiêu | Lưu ý kỹ thuật |
| :--- | :--- | :--- |
| **Windows System Temp** | `$env:SystemDrive\Windows\Temp` | Chỉ xóa nội dung bên trong; bỏ qua tệp đang khóa. |
| **Driver GPU giải nén xong** | `$env:SystemDrive\NVIDIA`, `$env:SystemDrive\AMD`, `$env:ProgramData\NVIDIA Corporation\Downloader` | Bộ cài cũ giải nén (1–5 GB); đảm bảo không có trình cài driver đang chạy. |
| **BSOD Memory Dump & Minidump** | `$env:SystemDrive\Windows\MEMORY.DMP`, `$env:SystemDrive\Windows\Minidump\*.dmp` | `MEMORY.DMP` có thể nặng 16–32 GB; nhắc giữ nếu vừa bị BSOD cần phân tích. |
| **Windows Error Reporting** | `$env:ProgramData\Microsoft\Windows\WER\ReportQueue`, `...\ReportArchive`, `$env:LOCALAPPDATA\Microsoft\Windows\WER\ReportQueue`, `...\ReportArchive` | Báo cáo lỗi cũ gửi Microsoft; an toàn để dọn. |
| **CBS Logs xoay vòng** | `$env:SystemDrive\Windows\Logs\CBS\CbsPersist_*.cab`, `...\CbsPersist_*.log` | **Không** xóa `CBS.log` đang ghi hoạt động. |

### 1.3. Tầng Công Cụ Chuẩn Microsoft (Không xóa tay tệp bên trong)

| Nhóm | Đường dẫn đo ước tính (Dry-run) | Công cụ dọn chuẩn Microsoft |
| :--- | :--- | :--- |
| **Delivery Optimization** | `$env:SystemDrive\Windows\ServiceProfiles\NetworkService\AppData\Local\Microsoft\Windows\DeliveryOptimization\Cache` và `...\SoftwareDistribution\DeliveryOptimization` | `Delete-DeliveryOptimizationCache -Force` |
| **Windows Update Download** | `$env:SystemDrive\Windows\SoftwareDistribution\Download` | Admin + `try/finally`: dừng `wuauserv` → dọn nội dung bên trong → luôn khởi động lại `wuauserv`. |
| **WinSxS Component Store** | `Dism.exe /Online /Cleanup-Image /AnalyzeComponentStore` | Admin: `Dism.exe /Online /Cleanup-Image /StartComponentCleanup` *(cấm tự thêm `/ResetBase`)*. |
| **Microsoft Store Cache** | Tệp tạm gói `.appx` phình to | Gợi ý/chạy `wsreset.exe`. |

---

## 2. Nhóm Rác Trên Ổ Dữ Liệu Phụ (`DATA_DRIVE`, ví dụ `D:`, `E:`)

1. **Thùng rác riêng ổ phụ:** `<Drive>:\$Recycle.Bin` (xả bằng `Clear-RecycleBin -DriveLetter <Drive> -Force`).
2. **Biến môi trường chuyển ổ:** Nếu `$env:TEMP`, `$env:TMP`, `$env:LOCALAPPDATA` hoặc `$env:APPDATA` nằm trên ổ đích, áp dụng đúng nhóm Tầng Xanh tương ứng ở Mục 1.1.
3. **Rác metadata Windows & macOS (Mức Xanh):** `Thumbs.db`, `ehthumbs.db`, `.DS_Store`, tệp `._*`, thư mục `__MACOSX`.
4. **Cache ứng dụng/game đặt trên ổ phụ (Mức Xanh):** `Steam\appcache\httpcache`/`logs`/`dumps`, `Adobe\Common\Media Cache*` nếu người dùng cài trên ổ phụ.
5. **Tệp tải dở & nhánh Temp/Cache/Logs cục bộ (Mức Vàng — cần duyệt mẫu):** `*.crdownload`, `*.part`, `*.download` cũ `> 7 ngày`; thư mục tên `Temp`/`Tmp`/`Cache`/`Logs`/`CrashDumps` cấp nông (`Depth <= 2`, ngoài repo Git), chỉ lọc tệp `.tmp`/`.dmp`/`.log` cũ `> 7 ngày`.

---

## 3. Danh Mục Vùng Cấm Tuyệt Đối (Không Xóa Thủ Công)

| Đường dẫn / Tệp | Lý do cấm xóa thủ công |
| :--- | :--- |
| `Windows\WinSxS` | Kho thành phần lõi Windows; xóa tay làm hỏng hệ điều hành (chỉ dùng DISM). |
| `Windows\Prefetch` | Windows tự quản lý để tăng tốc mở ứng dụng; xóa định kỳ làm giảm hiệu năng khởi chạy. |
| `Windows\Installer`, `ProgramData\Package Cache` | Lưu gói gốc `.msi`/`.msp`/WiX; xóa làm hỏng khả năng sửa, cập nhật và gỡ bỏ Visual C++, .NET và phần mềm. |
| `Windows\System32`, `SysWOW64`, `Boot`, `Fonts`, `INF`, `servicing` | Tệp thực thi, driver và cấu hình khởi động cốt lõi của Windows. |
| `System Volume Information`, `Recovery` | Shadow Copy, điểm khôi phục hệ thống (System Restore) và phân vùng khôi phục. |
| `WindowsApps`, `WpSystem` | Kho lưu ứng dụng Microsoft Store / Xbox cài đặt trên ổ OS hoặc ổ phụ. |
| `Windows.old`, `$WINDOWS.~BT`, `$WINDOWS.~WS` | Quyền sở hữu TrustedInstaller phức tạp; chỉ nên dọn bằng Storage Sense hoặc `cleanmgr.exe`. |
| `pagefile.sys`, `hiberfil.sys`, `swapfile.sys`, `bootmgr`, `BOOTNXT` | Tệp bộ nhớ ảo, ngủ đông và khởi động hệ thống. |
| `desktop.ini` | Lưu cấu hình hiển thị/biểu tượng thư mục của Windows Explorer; không phải tệp rác. |
| Mọi NTFS `ReparsePoint` (Junction / Symlink) | Duyệt hoặc xóa đệ quy qua liên kết có thể xóa nhầm dữ liệu ở thư mục đích hoặc ổ đĩa khác. |

---

## 4. Phân Loại Mẫu `.gitignore` Trong Kho Git (Cho Rule 2 & Rule 4)

### 4.1. Nhóm Tái Tạo Được — Mức Xanh (`GIT_REGENERABLE`)
- **JavaScript / TypeScript / Web:** `node_modules/`, `dist/`, `build/`, `out/`, `.next/`, `.nuxt/`, `.svelte-kit/`, `.astro/`, `.turbo/`, `.parcel-cache/`, `.vite/`, `.webpack/`, `.cache/`, `coverage/`, `.nyc_output/`, `*.tsbuildinfo`.
- **.NET / C# / Unity / Unreal / C++:** `bin/`, `obj/`, `Library/`, `Temp/`, `Logs/`, `Build/`, `Builds/`, `Intermediate/`, `Saved/Logs/`, `Saved/Crashes/`, `DerivedDataCache/`, `cmake-build-*/`, `Debug/`, `Release/`, `x64/`, `.vs/`.
- **Python / Rust / Java / Go / Mobile:** `__pycache__/`, `.pytest_cache/`, `.mypy_cache/`, `.ruff_cache/`, `.tox/`, `.venv/`, `venv/`, `target/`, `.gradle/`, `.dart_tool/`, `Pods/`, `*.pyc`, `*.pyo`.
- **Tệp tạm & log phát sinh:** `*.log`, `*.tmp`, `*.temp`, `npm-debug.log*`, `yarn-error.log*`, `pnpm-debug.log*`.

### 4.2. Nhóm Nhạy Cảm / Không Tái Tạo Được — Chặn Cứng (Cấm Đưa Vào Danh Sách Xóa)
- **Bí mật & cấu hình cục bộ:** `.env`, `.env.*`, `*.env`, `*secret*`, `*secrets*`, `*credential*`, `credentials*.json`, `service-account*.json`, `google-services.json`, `GoogleService-Info.plist`, `appsettings.Development.json`, `appsettings.Local.json`, `local.settings.json`, `local.properties`.
- **Khóa & chứng chỉ:** `*.pem`, `*.key`, `*.p12`, `*.pfx`, `*.jks`, `*.keystore`, `*.crt`, `*.cer`, `id_rsa*`, `id_ed25519*`.
- **Cơ sở dữ liệu & dữ liệu cục bộ:** `*.sqlite`, `*.sqlite3`, `*.db`, `*.mdb`, `*.accdb`, `*.mdf`, `*.ldf`, `*.bak`.
- **Cấu hình IDE cá nhân & giấy phép:** `.vscode/`, `.idea/`, `*.suo`, `*.user`, `*.lic`, `*.license`.
