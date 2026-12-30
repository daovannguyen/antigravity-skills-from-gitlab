# Danh Mục Rác Windows, Vùng Cấm & Phân Loại Mẫu `.gitignore`

Tài liệu tra cứu chuẩn cho Rule 2, Rule 3, Rule 4 và Rule 5, tổng hợp từ Microsoft Learn, `Winapp2`, `BleachBit` và thực hành an toàn Git trên Windows. Mọi đường dẫn quét bắt buộc **nằm đúng trên ổ `<DriveLetter>:\` được chỉ định**.

> **Quy ước tầng xử lý mặc định (`AUTO_CLEAN`):**
> - **`AUTO_CLEAN`:** Được tự động dọn ngay trong lượt chạy mặc định (chế độ `Permanent`, không cần dừng hỏi duyệt trước).
> - **`DEFERRED_REVIEW`:** Không xóa tự động; luôn giữ lại và báo cáo cuối lượt ở Rule 7 để người dùng tự chọn xóa tiếp nếu cần.
> - **`HARD_BLOCKED`:** Vùng cấm tuyệt đối / tệp nhạy cảm — không bao giờ đề xuất hay đưa vào danh sách xóa.

---

## 1. Nhóm Rác Trên Ổ Hệ Điều Hành (`OS_DRIVE`, thường là `C:`)

### 1.1. Tầng Xanh — Không cần quyền Administrator (`AUTO_CLEAN`, trừ ghi chú riêng)

| Nhóm | Tầng mặc định | Đường dẫn mục tiêu *(chỉ dọn nội dung bên trong trừ khi ghi chú riêng)* | Lưu ý kỹ thuật |
| :--- | :---: | :--- | :--- |
| **User Temp & INetCache** | `AUTO_CLEAN` | `$env:TEMP`, `$env:TMP`, `$env:LOCALAPPDATA\Microsoft\Windows\INetCache` | Tệp đang bị tiến trình giữ khóa sẽ tự bỏ qua an toàn. |
| **Trình duyệt (Edge/Chrome/Brave)** | `AUTO_CLEAN` | `$env:LOCALAPPDATA\Microsoft\Edge\User Data\*\Cache\Cache_Data` (và `Code Cache`, `GPUCache`); tương tự với `Google\Chrome` và `BraveSoftware\Brave-Browser` | **Không** xóa thư mục gốc `User Data\Default` (chứa Bookmarks, Cookies, mật khẩu). |
| **Firefox Cache** | `AUTO_CLEAN` | `$env:LOCALAPPDATA\Mozilla\Firefox\Profiles\*\cache2` | Chỉ xóa `cache2` trong `Local`; **không** chạm `$env:APPDATA\Mozilla\Firefox`. |
| **GPU Shader Cache** | `AUTO_CLEAN` | `$env:LOCALAPPDATA\D3DSCache`, `$env:LOCALAPPDATA\NVIDIA\DXCache`, `...\GLCache`, `$env:LOCALAPPDATA\NVIDIA Corporation\NV_Cache`, `$env:LOCALAPPDATA\AMD\DxCache`, `...\GLCache`, `$env:LOCALAPPDATA\Intel\ShaderCache` | **Giữ nguyên thư mục cha**, chỉ xóa tệp bên trong; game có thể khựng nhẹ ở lần mở đầu tiên khi tạo lại shader. |
| **Adobe Media Cache** | `AUTO_CLEAN` | `$env:APPDATA\Adobe\Common\Media Cache Files`, `...\Media Cache`, `...\Peak Files` | Thường phình 10–50 GB ở Premiere/After Effects; Adobe tự tái tạo khi mở dự án. |
| **VS Code / Discord / Teams / Slack** | `AUTO_CLEAN` | `$env:APPDATA\Code\Cache`, `CachedData`, `GPUCache`, `logs`; `$env:APPDATA\discord\Cache\Cache_Data`, `Code Cache`, `GPUCache`; `$env:APPDATA\Microsoft\Teams\Cache`, `Code Cache`, `GPUCache`; `$env:LOCALAPPDATA\Packages\MSTeams_8wekyb3d8bbwe\LocalCache\Microsoft\MSTeams\EBWebView\Default\Cache`; `$env:APPDATA\Slack\Cache`, `Code Cache`, `GPUCache` | Giữ nguyên cấu hình, phiên đăng nhập và `User\settings.json`. |
| **Steam & Epic Games** | `AUTO_CLEAN` | `Steam\appcache\httpcache`, `Steam\logs`, `Steam\dumps`; `$env:LOCALAPPDATA\EpicGamesLauncher\Saved\webcache*`, `...\Logs`, `...\Crashes` | Đóng Steam/Epic trước khi dọn để giảm khóa tệp. |
| **Spotify Storage** | `DEFERRED_REVIEW` | `$env:LOCALAPPDATA\Spotify\Storage` | Xếp Mức Vàng và khuyến nghị dùng nút Clear Cache trong Spotify để tránh ảnh hưởng nhạc offline. |
| **Explorer Thumbnails** | `AUTO_CLEAN` | `$env:LOCALAPPDATA\Microsoft\Windows\Explorer\thumbcache_*.db`, `iconcache_*.db` | Tệp đang bị `explorer.exe` giữ sẽ tự bỏ qua. |
| **User CrashDumps** | `AUTO_CLEAN` | `$env:LOCALAPPDATA\CrashDumps\*.dmp` | Ghi chú trong báo cáo cuối nếu có tệp `.dmp` vừa được dọn. |
| **Thùng rác ổ đích** | `AUTO_CLEAN` | `<Drive>:\$Recycle.Bin` | Dọn bằng `Clear-RecycleBin -DriveLetter <Drive> -Force` kèm đối chiếu `Shell.Application` NameSpace(10). |

### 1.2. Tầng Xanh-Admin — Cần quyền Administrator (`DEFERRED_REVIEW`)

| Nhóm | Tầng mặc định | Đường dẫn mục tiêu | Lưu ý kỹ thuật |
| :--- | :---: | :--- | :--- |
| **Windows System Temp** | `DEFERRED_REVIEW` | `$env:SystemDrive\Windows\Temp` | Chỉ xóa nội dung bên trong; bỏ qua tệp đang khóa. |
| **Driver GPU giải nén xong** | `DEFERRED_REVIEW` | `$env:SystemDrive\NVIDIA`, `$env:SystemDrive\AMD`, `$env:ProgramData\NVIDIA Corporation\Downloader` | Bộ cài cũ giải nén (1–5 GB); đảm bảo không có trình cài driver đang chạy. |
| **BSOD Memory Dump & Minidump** | `DEFERRED_REVIEW` | `$env:SystemDrive\Windows\MEMORY.DMP`, `$env:SystemDrive\Windows\Minidump\*.dmp` | `MEMORY.DMP` có thể nặng 16–32 GB; nhắc giữ nếu vừa bị BSOD cần phân tích. |
| **Windows Error Reporting** | `DEFERRED_REVIEW` | `$env:ProgramData\Microsoft\Windows\WER\ReportQueue`, `...\ReportArchive`, `$env:LOCALAPPDATA\Microsoft\Windows\WER\ReportQueue`, `...\ReportArchive` | Báo cáo lỗi cũ gửi Microsoft; an toàn để dọn khi được duyệt. |
| **CBS Logs xoay vòng** | `DEFERRED_REVIEW` | `$env:SystemDrive\Windows\Logs\CBS\CbsPersist_*.cab`, `...\CbsPersist_*.log` | **Không** xóa `CBS.log` đang ghi hoạt động. |

### 1.3. Tầng Công Cụ Chuẩn Microsoft (`DEFERRED_REVIEW` — Không xóa tay tệp bên trong)

| Nhóm | Tầng mặc định | Đường dẫn đo ước tính (Dry-run) | Công cụ dọn chuẩn Microsoft |
| :--- | :---: | :--- | :--- |
| **Delivery Optimization** | `DEFERRED_REVIEW` | `$env:SystemDrive\Windows\ServiceProfiles\NetworkService\AppData\Local\Microsoft\Windows\DeliveryOptimization\Cache` và `...\SoftwareDistribution\DeliveryOptimization` | `Delete-DeliveryOptimizationCache -Force` |
| **Windows Update Download** | `DEFERRED_REVIEW` | `$env:SystemDrive\Windows\SoftwareDistribution\Download` | Admin + `try/finally`: dừng `wuauserv` → dọn nội dung bên trong → luôn khởi động lại `wuauserv`. |
| **WinSxS Component Store** | `DEFERRED_REVIEW` | `Dism.exe /Online /Cleanup-Image /AnalyzeComponentStore` | Admin: `Dism.exe /Online /Cleanup-Image /StartComponentCleanup` *(cấm tự thêm `/ResetBase`)*. |
| **Microsoft Store Cache** | `DEFERRED_REVIEW` | Tệp tạm gói `.appx` phình to | Gợi ý/chạy `wsreset.exe`. |

---

## 2. Nhóm Rác Trên Ổ Dữ Liệu Phụ (`DATA_DRIVE`, ví dụ `D:`, `E:`, `F:`)

| Nhóm | Tầng mặc định | Mô tả & đường dẫn |
| :--- | :---: | :--- |
| **W1 — Thùng rác riêng ổ phụ** | `AUTO_CLEAN` | `<Drive>:\$Recycle.Bin` (xả bằng `Clear-RecycleBin -DriveLetter <Drive> -Force`). |
| **W2 — Biến môi trường chuyển ổ** | `AUTO_CLEAN` | Nếu `$env:TEMP`, `$env:TMP`, `$env:LOCALAPPDATA` hoặc `$env:APPDATA` nằm trên ổ đích, áp dụng đúng nhóm Tầng Xanh tương ứng ở Mục 1.1. |
| **W3 — Rác metadata Windows & macOS** | `AUTO_CLEAN` | `Thumbs.db`, `ehthumbs.db`, `.DS_Store`, tệp `._*`, thư mục `__MACOSX`. |
| **W4 — Cache ứng dụng/game đặt trên ổ phụ** | `AUTO_CLEAN` | `Steam\appcache\httpcache`/`logs`/`dumps`, `Adobe\Common\Media Cache*`, `EpicGamesLauncher\Saved\webcache*`/`Logs`/`Crashes` nếu cài trên ổ phụ. |
| **W5 — Tệp tải dở & nhánh Temp/Cache/Logs cục bộ** | `DEFERRED_REVIEW` | `*.crdownload`, `*.part`, `*.download` cũ `> 7 ngày`; thư mục tên `Temp`/`Tmp`/`Cache`/`Logs`/`CrashDumps` cấp nông (`Depth <= 2`, ngoài repo Git), chỉ lọc tệp `.tmp`/`.dmp`/`.log` cũ `> 7 ngày`. |

---

## 3. Danh Mục Vùng Cấm Tuyệt Đối (`HARD_BLOCKED` — Không Xóa Thủ Công)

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

## 4. Phân Loại Mẫu `.gitignore` Trong Kho Git (Cho Rule 2, Rule 4 & Rule 5)

### 4.1. Nhóm Tái Tạo Được — Mức Xanh (`GIT_REGENERABLE` → `AUTO_CLEAN`, không phân biệt ngày hoạt động)
- **JavaScript / TypeScript / Web:** `node_modules/`, `dist/`, `build/`, `out/`, `.next/`, `.nuxt/`, `.svelte-kit/`, `.astro/`, `.turbo/`, `.parcel-cache/`, `.vite/`, `.webpack/`, `.cache/`, `coverage/`, `.nyc_output/`, `*.tsbuildinfo`.
- **.NET / C# / Unity / Unreal / C++:** `bin/`, `obj/`, `Library/`, `Temp/`, `Logs/`, `Build/`, `Builds/`, `Intermediate/`, `Saved/Logs/`, `Saved/Crashes/`, `DerivedDataCache/`, `cmake-build-*/`, `Debug/`, `Release/`, `x64/`, `.vs/`.
- **Python / Rust / Java / Go / Mobile:** `__pycache__/`, `.pytest_cache/`, `.mypy_cache/`, `.ruff_cache/`, `.tox/`, `.venv/`, `venv/`, `target/`, `.gradle/`, `.dart_tool/`, `Pods/`, `*.pyc`, `*.pyo`.
- **Tệp tạm & log phát sinh:** `*.log`, `*.tmp`, `*.temp`, `npm-debug.log*`, `yarn-error.log*`, `pnpm-debug.log*`.
- **Lưu ý ngoại lệ kỹ thuật cho `Library/` của Unity:** Khi dọn chính thư mục `Library/` thuộc `GIT_REGENERABLE`, các tệp `.db` cache nội bộ do Unity tự sinh bên trong `Library/` (như `Library\ShaderCache.db`, `Library\Search\propertyDatabase.db`) được xem là thành phần cache tái tạo bình thường cùng thư mục `Library/`.

### 4.2. Nhóm Nhạy Cảm / Không Tái Tạo Được — Chặn Cứng (`HARD_BLOCKED` — Cấm Đưa Vào Danh Sách Xóa)
- **Bí mật & cấu hình cục bộ:** `.env`, `.env.*`, `*.env`, `*secret*`, `*secrets*`, `*credential*`, `credentials*.json`, `service-account*.json`, `google-services.json`, `GoogleService-Info.plist`, `appsettings.Development.json`, `appsettings.Local.json`, `local.settings.json`, `local.properties`.
- **Khóa & chứng chỉ:** `*.pem`, `*.key`, `*.p12`, `*.pfx`, `*.jks`, `*.keystore`, `*.crt`, `*.cer`, `id_rsa*`, `id_ed25519*`.
- **Cơ sở dữ liệu & dữ liệu cục bộ:** `*.sqlite`, `*.sqlite3`, `*.db` *(trừ `Thumbs.db`/`ehthumbs.db`/`thumbcache_*.db`/`iconcache_*.db` ở đúng vùng rác Windows và các tệp `.db` cache nằm trực tiếp bên trong thư mục `Library/` của Unity ở Mục 4.1)*, `*.mdb`, `*.accdb`, `*.mdf`, `*.ldf`, `*.bak`.
- **Cấu hình IDE cá nhân & giấy phép:** `.vscode/`, `.idea/`, `*.suo`, `*.user`, `*.lic`, `*.license`.

### 4.3. Nhóm Mục Ignored Cần Xem Kỹ — Mức Vàng (`GIT_REVIEW_NEEDED` → `DEFERRED_REVIEW`)
- Mọi mục bị `.gitignore` bỏ qua khác không thuộc 4.1 và không bị chặn cứng ở 4.2 (ví dụ `output\_work/`, `input/*.mp4`, `exports/`, `UserSettings/`, `*.csproj`, `*.slnx`, tệp media/dữ liệu cục bộ). Không xóa tự động; luôn liệt kê mẫu cụ thể trong báo cáo cuối của Rule 7.
