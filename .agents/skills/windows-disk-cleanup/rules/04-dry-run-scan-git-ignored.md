# Rule 4: Quét Chỉ-Đọc Mục `.gitignore` Trong Repo Git

- **Phạm vi đơn logic:** Chỉ phụ trách phát hiện các kho lưu trữ Git trên ổ đĩa chỉ định và quét ở chế độ chỉ-đọc các tệp/thư mục bị `.gitignore` bỏ qua, áp bộ lọc chặn cứng tệp nhạy cảm, phân loại mức an toàn (Tái tạo được vs Cần xem kỹ) và gắn ngày hoạt động gần nhất của từng repo.
- **Đầu vào:** `Hồ Sơ Ổ Đĩa Mục Tiêu` (từ Rule 1) + bộ lọc vùng cấm & tệp nhạy cảm từ Rule 2 + bảng phân loại mẫu `.gitignore` tại [Danh Mục Rác, Vùng Cấm & Mẫu `.gitignore`](../references/windows-junk-catalog.md).
- **Đầu ra:** `Bảng Kết Quả Quét Mục .gitignore` phân theo từng repo Git (kèm ngày hoạt động gần nhất và thống kê tệp nhạy cảm đã tự động bảo vệ) — hoặc thông báo bỏ qua an toàn nếu máy không có `git` / ổ không có repo Git.

## 1. Kiểm Tra Công Cụ `git` & Tìm Kho Git Trên Ổ Đĩa Chỉ Định

1. **Kiểm tra `git` khả dụng:** Chạy `Get-Command git -ErrorAction SilentlyContinue`. Nếu không có `git` trong `PATH`, ghi nhận `Không tìm thấy Git trên máy — bỏ qua bước quét .gitignore` và kết thúc rule an toàn (không làm gián đoạn luồng dọn rác Windows).
2. **Tìm danh sách repo Git bằng duyệt cây tối ưu:**
   - Duyệt theo hàng đợi từ `<DriveLetter>:\` (hoặc thư mục con mục tiêu nếu người dùng thu hẹp ở Rule 1), áp dụng đầy đủ bộ lọc vùng cấm hệ thống và loại trừ `ReparsePoint` của Rule 2.
   - **Tối ưu tốc độ bắt buộc:** Ngay khi gặp thư mục có chứa `.git` (thư mục hoặc tệp `.git` của worktree/submodule), ghi nhận đường dẫn gốc repo đó vào danh sách và **không duyệt sâu vào các thư mục phụ thuộc/build nặng** (`node_modules`, `.git`, `Library`, `Temp`, `obj`, `bin`, `target`, `.venv`, `venv`, `__pycache__`, `.gradle`, `dist`, `build`) để tránh quét hàng trăm nghìn tệp con gây treo.
   - Không duyệt vào các nhánh hệ thống trên ổ OS (`Windows`, `Program Files`, `Program Files (x86)`, `ProgramData`, `AppData`).

## 2. Liệt Kê Đọc-Chỉ Mục Bị `.gitignore` Bỏ Qua

Với từng repo Git phát hiện được (tham khảo Mẫu 6 trong [Mẫu Lệnh PowerShell An Toàn](../references/powershell-safe-patterns.md)):
1. **Bắt buộc bật UTF-8 cho PowerShell 5.1:** Đặt `[Console]::OutputEncoding = [System.Text.Encoding]::UTF8` và truyền `-c core.quotepath=false` để đường dẫn tiếng Việt/Unicode không bị lỗi mã hóa.
2. **Chạy lệnh đọc-chỉ chuẩn của Git:**
   `git -C "$repoRoot" -c core.quotepath=false ls-files --others --ignored --exclude-standard --directory`
   - Chỉ trả về các mục **chưa track (`--others`)** đang khớp `.gitignore` / `.git/info/exclude`, gộp gọn thư mục ignored ở cấp ngoài cùng (ví dụ `node_modules/`, `Library/`, `dist/`), tuyệt đối không đụng tệp đã track và không sửa đổi working tree.
   - **Kiểm tra lỗi Git:** Nếu `$LASTEXITCODE -ne 0` (ví dụ lỗi `dubious ownership` hoặc repo hỏng), lập tức bỏ qua repo đó và ghi chú ngắn gọn nguyên nhân, tuyệt đối không diễn giải chuỗi lỗi thành đường dẫn.
3. **Đo ngày hoạt động gần nhất của repo (`LastActivityDate`):**
   - Lấy ngày commit gần nhất (`git -C "$repoRoot" log -1 --format=%cs`) và ngày sửa gần nhất của `.git\index` / `.git\HEAD`; chọn mốc mới hơn làm `LastActivityDate` (ví dụ `2026-12-28 — 2 ngày trước` hoặc `2025-08-10 — 16 tháng trước`) để người dùng nhận biết ngay repo đang code vs repo bỏ cũ.

## 3. Lọc Bảo Vệ Tệp Nhạy Cảm & Phân Loại Hai Mức An Toàn

Mọi đường dẫn tương đối do Git trả về được nối với `$repoRoot`, kiểm tra lại phạm vi `<DriveLetter>:\` và `ReparsePoint` (Rule 2), sau đó phân đúng vào 1 trong 3 trạng thái:

1. **Tự động chặn bảo vệ (Chặn cứng theo Mục 4 của Rule 2):**
   - Mọi tệp/thư mục khớp mẫu bí mật, khóa, chứng chỉ, CSDL cục bộ hoặc cấu hình IDE (`.env*`, `*.pem`, `*.key`, `*.keystore`, `credentials*`, `secrets*`, `*.sqlite*`, `*.db`, `.vscode/`, `.idea/`, `*.user`, `*.suo`...).
   - **Loại hoàn toàn khỏi danh sách xóa**, chỉ đếm số lượng/tên mẫu để báo người dùng biết đã được bảo vệ tự động ở Rule 5.
2. **Nhóm Tái Tạo Được — Mức Xanh (`GIT_REGENERABLE`):**
   - Khớp danh mục thư mục/tệp build, dependency và cache tái tạo được chuẩn trong Mục 4.1 của [Danh Mục Rác, Vùng Cấm & Mẫu `.gitignore`](../references/windows-junk-catalog.md) (ví dụ: `node_modules/`, `dist/`, `build/`, `out/`, `.next/`, `.nuxt/`, `.turbo/`, `.parcel-cache/`, `coverage/`, `bin/`, `obj/`, `target/`, `Library/`, `Temp/`, `Logs/`, `__pycache__/`, `.pytest_cache/`, `.mypy_cache/`, `.venv/`, `venv/`, `.gradle/`, `.cache/`, `*.log`, `*.tmp`).
   - Ghi chú rõ nếu là `Library/` (Unity) hoặc `node_modules`/`.venv` của repo mới hoạt động `< 14 ngày` (vì xóa sẽ cần tải lại gói hoặc Unity reimport lại khi mở dự án).
3. **Nhóm Mục Ignored Cần Xem Kỹ — Mức Vàng (`GIT_REVIEW_NEEDED`):**
   - Mọi mục bị `.gitignore` bỏ qua khác không thuộc nhóm chặn cứng và không nằm trong danh sách tái tạo được chuẩn (ví dụ thư mục `exports/`, `downloads/`, `data/`, tệp nén lớn hoặc tài nguyên cục bộ).
   - Nếu là thư mục Mức Vàng, quét nhanh cấp nông xem bên trong có lẫn tệp nhạy cảm thuộc Mục 4 Rule 2 không; nếu có thì lập tức chuyển phần nhạy cảm sang nhóm Chặn cứng.

## 4. Định Dạng Đầu Ra Bắt Buộc

Bàn giao **Bảng Kết Quả Quét Mục `.gitignore`** (chỉ liệt kê các repo có ít nhất 1 mục hợp lệ `> 0 B`, sắp xếp theo dung lượng giảm dần):
`Mã nhóm` | `Repo Git (đường dẫn)` | `Hoạt động gần nhất` | `Mục tái tạo được — Mức Xanh (dung lượng)` | `Mục cần xem kỹ — Mức Vàng (dung lượng)` | `Tệp nhạy cảm đã tự động bảo vệ`
