---
name: windows-disk-cleanup
description: >-
  Audits and safely cleans Windows system junk, GPU shader and driver caches,
  heavy application caches, secondary-drive metadata junk, and .gitignore-matched
  regenerable artifacts in Git repositories on a specified Windows drive (OS drive
  C: or secondary drives D:/E:) using a strict read-only dry-run report, per-group
  and per-repo user approval, protected-zone, NTFS Reparse Point, and .env/secret
  safeguards, default Recycle Bin soft-deletion via PowerShell, native Microsoft
  cleanup tools, and post-cleanup space verification. Use when the user asks to
  "dọn dẹp ổ cứng", "dọn rác ổ đĩa", "xóa file thừa ổ C/D/E", "dọn file gitignore",
  "giải phóng dung lượng ổ cứng", "clean Windows drive", or remove temporary,
  cache, old log, crash-dump, or ignored build files on a Windows volume. Do not
  use for deleting personal documents, deduplicating arbitrary user files,
  formatting partitions, or running on macOS/Linux.
---

# Windows Disk Cleanup — Dọn Rác Hệ Thống, Ứng Dụng & Mục `.gitignore` An Toàn Theo Ổ Đĩa

`windows-disk-cleanup` hướng dẫn agent kiểm tra, quét chỉ-đọc (Dry-run), trình bày báo cáo phân nhóm và dọn dẹp an toàn các tệp rác hệ thống, cache ứng dụng/GPU và thành phần bị `.gitignore` bỏ qua trên **đúng ổ cứng Windows được chỉ định** bằng PowerShell (không kèm script đóng gói; agent tự sinh lệnh chuẩn xác theo ngữ cảnh). Toàn bộ quy trình gồm **7 file rule nguyên tử** trong `./rules/`, thực thi theo thứ tự DAG `01 → 02 → (03 // 04) → 05 → 06 → 07`.

## Rào Chắn Cứng (Hard Guardrails)

1. **Không tự đoán ổ đĩa:** Nếu người dùng chưa nêu rõ ổ cứng cần dọn (`C:`, `D:`, `E:`...), bắt buộc dừng lại hỏi ở Bước 1. Tuyệt đối không mặc định dọn ổ `C:`.
2. **Chỉ tác động trong phạm vi ổ chỉ định:** Mọi đường dẫn quét hoặc xóa đều phải nằm gọn dưới tiền tố `<DriveLetter>:\` của ổ đã chốt; không chạm sang ổ khác kể cả qua biến môi trường hay liên kết NTFS.
3. **Tuyệt đối không xóa trước khi Dry-run & được duyệt:** Mọi đợt dọn đều phải qua bước quét chỉ-đọc (Rule 3 & Rule 4) và nhận xác nhận từng nhóm/repo từ người dùng (Rule 5) trước khi chạy bất kỳ lệnh xóa nào.
4. **Cấm chạm vùng cấm hệ thống, `ReparsePoint` & tệp nhạy cảm trong `.gitignore`:** Không xóa thủ công trong `WinSxS`, `Prefetch`, `System32`, `Windows\Installer`, `ProgramData\Package Cache`, `System Volume Information`, `WindowsApps`, `WpSystem`, `Windows.old`, `desktop.ini`, không đi qua Junction/Symlink, và **chặn cứng** mọi tệp bí mật/cấu hình/CSDL/IDE (`.env*`, `*.pem`, `*.key`, `*.keystore`, `credentials*`, `secrets*`, `*.sqlite*`, `*.db`, `.vscode/`, `.idea/`) kể cả khi khớp `.gitignore`.
5. **Mặc định chuyển vào Thùng rác (Recycle Bin) — cấm `git clean -fdX`:** Không bao giờ chạy `git clean -fdX` (xóa vĩnh viễn không qua Thùng rác). Chỉ xóa vĩnh viễn khi người dùng yêu cầu tường minh, hoặc với các mục bản chất không có Thùng rác (`Clear-RecycleBin`, công cụ chuẩn Microsoft, ổ rời USB/ổ mạng đã cảnh báo rõ).
6. **Không xóa mù theo đuôi tệp toàn ổ:** Không chạy lệnh xóa toàn cục `*.tmp`, `*.log`, `*.bak`, `*.old` trên gốc ổ đĩa; chỉ xử lý nhóm rác định danh an toàn và mục khớp `.gitignore` đã lọc.

---

## Quy Trình Thực Thi (`01 → 07`)

### Bước 1: Xác thực ổ đĩa mục tiêu & môi trường
- Đọc và thực thi đầy đủ [Rule 1: Xác Thực Ổ Đĩa Mục Tiêu](./rules/01-validate-target-drive.md) (tham khảo mẫu lệnh tại [Mẫu Lệnh PowerShell An Toàn](./references/powershell-safe-patterns.md)).
- **Đầu ra bàn giao:** `Hồ Sơ Ổ Đĩa Mục Tiêu` (`DriveLetter`, `DriveRole`, `DriveType`, `RecycleBinSupported`, `FreeSpaceBefore`, `IsAdmin`, biến môi trường trên ổ) hoặc dừng hỏi/báo lỗi nếu ổ không hợp lệ.

### Bước 2: Kích hoạt rào chắn vùng cấm, NTFS & tệp nhạy cảm `.gitignore`
- Đọc và nạp đầy đủ [Rule 2: Bảo Vệ Vùng Cấm, NTFS & Tệp Nhạy Cảm](./rules/02-protect-system-zones.md) (kèm danh mục chi tiết tại [Danh Mục Rác, Vùng Cấm & Mẫu `.gitignore`](./references/windows-junk-catalog.md)).
- **Đầu ra bàn giao:** Bộ tiêu chí loại trừ cứng bắt buộc áp dụng cho Bước 3, Bước 4 và kiểm chứng lại trước Bước 6.

### Bước 3: Quét chỉ-đọc rác hệ thống, GPU & ứng dụng Windows
- Đọc và thực thi đầy đủ [Rule 3: Quét Chỉ-Đọc Rác Hệ Thống & Ứng Dụng Windows](./rules/03-dry-run-scan-windows-junk.md).
- **Đầu ra bàn giao:** `Bảng Kết Quả Quét Rác Windows` phân nhóm theo mức an toàn, số mục và dung lượng ước tính.

### Bước 4: Quét chỉ-đọc mục `.gitignore` trong các repo Git trên ổ *(độc lập với Bước 3)*
- Đọc và thực thi đầy đủ [Rule 4: Quét Chỉ-Đọc Mục `.gitignore` Trong Repo Git](./rules/04-dry-run-scan-git-ignored.md).
- **Đầu ra bàn giao:** `Bảng Kết Quả Quét Mục .gitignore` theo từng kho Git (phân loại Tái tạo được vs Cần xem kỹ, dung lượng, ngày hoạt động gần nhất của repo và danh sách tệp nhạy cảm đã tự động bảo vệ).

### Bước 5: Hợp nhất báo cáo Dry-run & chờ phê duyệt (BẮT BUỘC DỪNG)
- Đọc và thực thi đầy đủ [Rule 5: Báo Cáo Dry-Run & Duyệt Từng Nhóm](./rules/05-review-and-approve.md).
- **Đầu ra bàn giao:** `Danh Sách Nhóm Đã Được Phê Duyệt` kèm chế độ xóa tường minh (`RecycleBin` mặc định hoặc `Permanent`) — hoặc kết thúc sớm nếu ổ đã sạch / người dùng hủy bỏ.

### Bước 6: Thực thi dọn dẹp an toàn theo nhóm & repo đã duyệt
- Đọc và thực thi đầy đủ [Rule 6: Thực Thi Dọn Dẹp An Toàn](./rules/06-safe-cleanup-execution.md) (áp dụng mẫu lệnh đã kiểm chuẩn tại [Mẫu Lệnh PowerShell An Toàn](./references/powershell-safe-patterns.md)).
- **Đầu ra bàn giao:** `Nhật Ký Thực Thi Dọn Dẹp` ghi rõ số mục thành công, bỏ qua do bị khóa (`in use`), bỏ qua do đường dẫn dài (`MAX_PATH`), và lỗi quyền (nếu có).

### Bước 7: Kiểm chứng dung lượng & xuất báo cáo hậu dọn dẹp
- Đọc và thực thi đầy đủ [Rule 7: Kiểm Chứng & Báo Cáo Hậu Dọn Dẹp](./rules/07-post-cleanup-report.md).
- **Đầu ra bàn giao:** `Báo Cáo Hậu Dọn Dẹp` đối chiếu dung lượng trống trước/sau, phân biệt rõ dung lượng đã chuyển vào Thùng rác với dung lượng giải phóng tức thì và hướng dẫn khôi phục/bước tiếp theo.
