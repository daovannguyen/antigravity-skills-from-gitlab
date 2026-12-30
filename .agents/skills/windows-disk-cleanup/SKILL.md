---
name: windows-disk-cleanup
description: >-
  Audits and automatically cleans Windows Green-tier system/GPU/app caches,
  per-drive Recycle Bin, and all .gitignore-matched regenerable build/dependency
  artifacts (including Unity Library, Builds, node_modules, dist, bin, obj,
  target, .venv) on a specified Windows drive (OS drive C: or secondary drives
  D:/E:/F:) in a single pass with Permanent deletion by default for immediate
  free-space recovery, while hard-blocking OS protected zones, NTFS Reparse
  Points, and sensitive/IDE/database files, then presenting a post-cleanup
  verification report with remaining Yellow-tier items and top-level disk usage
  for optional follow-up cleanup. Supports --dry-run and --recycle-bin overrides.
  Use when the user asks to "dọn dẹp ổ cứng", "dọn rác ổ đĩa", "xóa file thừa
  ổ C/D/E/F", "dọn file gitignore", "giải phóng dung lượng ổ cứng", "clean
  Windows drive", or remove temporary, cache, old log, crash-dump, or ignored
  build files on a Windows volume. Do not use for deleting personal documents,
  deduplicating arbitrary user files, formatting partitions, or running on
  macOS/Linux.
---

# Windows Disk Cleanup — Tự Động Dọn Rác Hệ Thống, Ứng Dụng & Mục `.gitignore` An Toàn Theo Ổ Đĩa

`windows-disk-cleanup` hướng dẫn agent kiểm tra, quét chỉ-đọc, **tự động dọn dẹp 1 lượt** toàn bộ rác Windows Tầng Xanh, Thùng rác riêng ổ đĩa và các thành phần `.gitignore` tái tạo được trên **đúng ổ cứng Windows được chỉ định** bằng PowerShell 5.1+ (không kèm script đóng gói; agent tự sinh lệnh chuẩn xác theo ngữ cảnh), sau đó xuất báo cáo hậu dọn dẹp kèm bảng dung lượng còn lại và danh sách mục Mức Vàng / Admin để người dùng chọn dọn tiếp nếu muốn. Toàn bộ quy trình gồm **7 file rule nguyên tử** trong `./rules/`, thực thi theo thứ tự DAG `01 → 02 → (03 // 04) → 05 → 06 → 07`.

## Rào Chắn Cứng (Hard Guardrails)

1. **Không tự đoán ổ đĩa:** Nếu người dùng chưa nêu rõ ổ cứng cần dọn (`C:`, `D:`, `E:`, `F:`...), bắt buộc liệt kê nhanh dung lượng trống tất cả ổ cục bộ và dừng lại hỏi ở Bước 1. Tuyệt đối không mặc định dọn ổ `C:`.
2. **Chỉ tác động trong phạm vi ổ chỉ định:** Mọi đường dẫn quét hoặc xóa đều phải nằm gọn dưới tiền tố `<DriveLetter>:\` của ổ đã chốt; không chạm sang ổ khác kể cả qua biến môi trường hay liên kết NTFS.
3. **Phân tầng rõ Tự động dọn (`AUTO_CLEAN`) vs Chờ duyệt (`DEFERRED_REVIEW`):**
   - Trong chế độ mặc định (`AUTO_CLEAN`), chỉ tự động xóa **Tầng Xanh Windows + Thùng rác ổ đích** và **toàn bộ mục `.gitignore` Mức Xanh tái tạo được (`GIT_REGENERABLE`, không phân biệt số ngày hoạt động)** sau khi đã lọc qua Rule 2.
   - Tuyệt đối **không tự động xóa** các mục Mức Vàng (`GIT_REVIEW_NEEDED`, `W5`, `Spotify\Storage`), nhóm cần quyền Admin (`W7..W10`), công cụ chuẩn Microsoft (`W11..W13`) hay dữ liệu ngoài Git — các mục này chỉ được báo cáo ở Bước 7 để người dùng chọn dọn tiếp tường minh.
   - Nếu người dùng truyền cờ `--dry-run` (*"chỉ quét thử"*, *"xem trước chưa xóa"*), bắt buộc dừng lại ở Bước 5 chờ phê duyệt trước khi xóa bất kỳ tệp nào.
4. **Cấm chạm vùng cấm hệ thống, `ReparsePoint` & tệp nhạy cảm trong `.gitignore`:** Không xóa thủ công trong `WinSxS`, `Prefetch`, `System32`, `Windows\Installer`, `ProgramData\Package Cache`, `System Volume Information`, `WindowsApps`, `WpSystem`, `Windows.old`, `desktop.ini`, không đi qua Junction/Symlink, và **chặn cứng** mọi tệp bí mật/cấu hình/CSDL/IDE (`.env*`, `*.pem`, `*.key`, `*.keystore`, `credentials*`, `secrets*`, `*.sqlite*`, `*.db` ngoài nhánh cache `Library/` tái tạo của Unity, `.vscode/`, `.idea/`) kể cả khi khớp `.gitignore`.
5. **Mặc định Xóa vĩnh viễn an toàn (`Permanent`) — cấm `git clean -fdX`:** Mặc định xóa vĩnh viễn bằng cơ chế kiểm tra `ReparsePoint` 2 pha để giải phóng dung lượng trống tức thì trên ổ đĩa (vẫn hỗ trợ tùy chọn `--recycle-bin` / *"chuyển vào thùng rác"* khi người dùng muốn xóa mềm trên ổ `Fixed`). Không bao giờ chạy `git clean -fdX`.
6. **Không xóa mù theo đuôi tệp toàn ổ:** Không chạy lệnh xóa toàn cục `*.tmp`, `*.log`, `*.bak`, `*.old` trên gốc ổ đĩa; chỉ xử lý nhóm rác định danh an toàn và mục khớp `.gitignore` đã lọc.

---

## Quy Trình Thực Thi (`01 → 07`)

### Bước 1: Xác thực ổ đĩa mục tiêu, chế độ chạy & môi trường
- Đọc và thực thi đầy đủ [Rule 1: Xác Thực Ổ Đĩa Mục Tiêu](./rules/01-validate-target-drive.md) (tham khảo mẫu lệnh tại [Mẫu Lệnh PowerShell An Toàn](./references/powershell-safe-patterns.md)).
- **Đầu ra bàn giao:** `Hồ Sơ Ổ Đĩa Mục Tiêu` (`DriveLetter`, `DriveRole`, `DriveType`, `RecycleBinSupported`, `FreeSpaceBefore`, `IsAdmin`, `ExecutionMode = AUTO_CLEAN | DRY_RUN_ONLY`, `DeleteMode = Permanent | RecycleBin`, biến môi trường trên ổ) hoặc dừng hỏi/báo lỗi nếu thiếu/sai ổ đĩa.

### Bước 2: Kích hoạt rào chắn vùng cấm, NTFS & tệp nhạy cảm `.gitignore`
- Đọc và nạp đầy đủ [Rule 2: Bảo Vệ Vùng Cấm, NTFS & Tệp Nhạy Cảm](./rules/02-protect-system-zones.md) (kèm danh mục chi tiết tại [Danh Mục Rác, Vùng Cấm & Mẫu `.gitignore`](./references/windows-junk-catalog.md)).
- **Đầu ra bàn giao:** Bộ tiêu chí loại trừ cứng bắt buộc áp dụng cho Bước 3, Bước 4 và kiểm chứng lại trước Bước 6.

### Bước 3: Quét chỉ-đọc rác hệ thống, GPU & ứng dụng Windows
- Đọc và thực thi đầy đủ [Rule 3: Quét Chỉ-Đọc Rác Hệ Thống & Ứng Dụng Windows](./rules/03-dry-run-scan-windows-junk.md).
- **Đầu ra bàn giao:** `Bảng Kết Quả Quét Rác Windows` phân tầng rõ `AUTO_CLEAN` vs `DEFERRED_REVIEW`, kèm số mục và dung lượng ước tính.

### Bước 4: Quét chỉ-đọc mục `.gitignore` trong các repo Git trên ổ *(độc lập với Bước 3)*
- Đọc và thực thi đầy đủ [Rule 4: Quét Chỉ-Đọc Mục `.gitignore` Trong Repo Git](./rules/04-dry-run-scan-git-ignored.md).
- **Đầu ra bàn giao:** `Bảng Kết Quả Quét Mục .gitignore` đã khử trùng lặp đường dẫn cha/con theo từng kho Git (phân loại `GIT_REGENERABLE` thuộc `AUTO_CLEAN` không phân biệt ngày hoạt động vs `GIT_REVIEW_NEEDED` thuộc `DEFERRED_REVIEW`, kèm ngày hoạt động gần nhất và danh sách tệp nhạy cảm đã tự động bảo vệ).

### Bước 5: Phân luồng tự động dọn hoặc dừng duyệt theo chế độ
- Đọc và thực thi đầy đủ [Rule 5: Phân Luồng Tự Động Dọn & Duyệt Nhóm Chờ Xem](./rules/05-review-and-approve.md).
- **Đầu ra bàn giao:**
  - Ở chế độ mặc định `AUTO_CLEAN`: `Danh Sách Thực Thi Ngay` (`AutoCleanQueue`) chuyển thẳng sang Bước 6 + `Danh Sách Giữ Lại Để Báo Cáo` (`DeferredReviewList`) chuyển sang Bước 7.
  - Ở chế độ `--dry-run` (`DRY_RUN_ONLY`): dừng lại hiển thị báo cáo Dry-run hợp nhất và chờ người dùng phê duyệt từng nhóm.

### Bước 6: Thực thi dọn dẹp an toàn 2 pha theo danh sách đã phân luồng/duyệt
- Đọc và thực thi đầy đủ [Rule 6: Thực Thi Dọn Dẹp An Toàn](./rules/06-safe-cleanup-execution.md) (áp dụng mẫu lệnh PowerShell 5.1 đã kiểm chuẩn tại [Mẫu Lệnh PowerShell An Toàn](./references/powershell-safe-patterns.md)).
- **Đầu ra bàn giao:** `Nhật Ký Thực Thi Dọn Dẹp` ghi rõ số mục thành công, dung lượng giải phóng tức thì / chuyển Thùng rác, mục bỏ qua do khóa tệp (`in use`), `MAX_PATH` đã xử lý/bỏ qua và lỗi quyền (nếu có).

### Bước 7: Kiểm chứng dung lượng, báo cáo phần còn lại & gợi ý dọn tiếp
- Đọc và thực thi đầy đủ [Rule 7: Kiểm Chứng & Báo Cáo Hậu Dọn Dẹp](./rules/07-post-cleanup-report.md).
- **Đầu ra bàn giao:** `Báo Cáo Hậu Dọn Dẹp` đối chiếu dung lượng trống trước/sau, kèm **bảng các mục Mức Vàng / Admin chưa xóa** và **phân bổ Top thư mục lớn còn lại trên ổ**, cùng câu hỏi chọn dọn tiếp 1 bước (nếu vẫn còn mục chờ duyệt đáng kể hoặc ổ còn ít dung lượng trống).
