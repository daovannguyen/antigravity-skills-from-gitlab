# Rule 4: Quét Chỉ-Đọc Mục `.gitignore` Trong Repo Git

- **Phạm vi đơn logic:** Chỉ phụ trách phát hiện các kho lưu trữ Git trên ổ đĩa chỉ định và quét ở chế độ chỉ-đọc các tệp/thư mục bị `.gitignore` bỏ qua, khử trùng lặp đường dẫn cha/con, áp bộ lọc chặn cứng tệp nhạy cảm, và phân loại mức an toàn (`GIT_REGENERABLE` → `AUTO_CLEAN` vs `GIT_REVIEW_NEEDED` → `DEFERRED_REVIEW`).
- **Đầu vào:** `Hồ Sơ Ổ Đĩa Mục Tiêu` (từ Rule 1) + bộ lọc vùng cấm & tệp nhạy cảm từ Rule 2 + bảng phân loại mẫu `.gitignore` tại [Danh Mục Rác, Vùng Cấm & Mẫu `.gitignore`](../references/windows-junk-catalog.md).
- **Đầu ra:** `Bảng Kết Quả Quét Mục .gitignore` đã khử trùng lặp theo từng repo Git (kèm ngày hoạt động gần nhất và thống kê tệp nhạy cảm đã tự động bảo vệ) — hoặc thông báo bỏ qua an toàn nếu máy không có `git` / ổ không có repo Git.

## 1. Kiểm Tra Công Cụ `git` & Tìm Kho Git Trên Ổ Đĩa Chỉ Định

1. **Kiểm tra `git` khả dụng:** Chạy `Get-Command git -ErrorAction SilentlyContinue`. Nếu không có `git` trong `PATH`, ghi nhận `Không tìm thấy Git trên máy — bỏ qua bước quét .gitignore` và kết thúc rule an toàn (không làm gián đoạn luồng dọn rác Windows).
2. **Tìm danh sách repo Git bằng duyệt cây tối ưu:**
   - Duyệt theo hàng đợi từ `<DriveLetter>:\` (hoặc thư mục con mục tiêu nếu người dùng thu hẹp ở Rule 1), áp dụng đầy đủ bộ lọc vùng cấm hệ thống và loại trừ `ReparsePoint` của Rule 2.
   - **Tối ưu tốc độ bắt buộc:** Ngay khi gặp thư mục có chứa `.git` (thư mục hoặc tệp `.git` của worktree/submodule), ghi nhận đường dẫn gốc repo đó vào danh sách và **không duyệt sâu vào các thư mục phụ thuộc/build nặng** (`node_modules`, `.git`, `Library`, `Temp`, `obj`, `bin`, `target`, `.venv`, `venv`, `__pycache__`, `.gradle`, `dist`, `build`) để tránh quét hàng trăm nghìn tệp con gây treo.
   - Không duyệt vào các nhánh hệ thống trên ổ OS (`Windows`, `Program Files`, `Program Files (x86)`, `ProgramData`, `AppData`).

## 2. Liệt Kê Đọc-Chỉ & Khử Trùng Lặp Đường Dẫn Cha/Con

Với từng repo Git phát hiện được (tham khảo Mẫu 6 trong [Mẫu Lệnh PowerShell An Toàn](../references/powershell-safe-patterns.md)):
1. **Bắt buộc bật UTF-8 cho PowerShell 5.1:** Đặt `[Console]::OutputEncoding = [System.Text.Encoding]::UTF8` và truyền `-c core.quotepath=false` để đường dẫn tiếng Việt/Unicode không bị lỗi mã hóa.
2. **Chạy lệnh đọc-chỉ chuẩn của Git:**
   `git -C "$repoRoot" -c core.quotepath=false ls-files --others --ignored --exclude-standard --directory`
   - Chỉ trả về các mục **chưa track (`--others`)** đang khớp `.gitignore` / `.git/info/exclude`, tuyệt đối không đụng tệp đã track và không sửa đổi working tree.
   - **Kiểm tra lỗi Git:** Nếu `$LASTEXITCODE -ne 0` (ví dụ lỗi `dubious ownership` hoặc repo hỏng), lập tức bỏ qua repo đó và ghi chú ngắn gọn nguyên nhân, tuyệt đối không diễn giải chuỗi lỗi thành đường dẫn.
3. **Khử trùng lặp đường dẫn cha/con (`Remove-AncestorOverlaps` — Bắt buộc):**
   - Khi `.gitignore` dùng quy tắc phủ định dạng `output/*` kèm `!output/.gitkeep`, lệnh `git ls-files --directory` trả về **đồng thời** cả thư mục cha (`output/`) lẫn các mục con (`output/_work/`, `output/a.srt`).
   - Nếu một đường dẫn tương đối `P` có ít nhất một đường dẫn khác trong danh sách bắt đầu bằng `"$P\"` (không phân biệt hoa thường), bắt buộc **loại bỏ mục cha `P`** và chỉ giữ các mục con cụ thể để: (a) không cộng đúp dung lượng; (b) không xóa nhầm tệp `.gitkeep` hay cấu trúc thư mục cha.
4. **Đo ngày hoạt động gần nhất của repo (`LastActivityDate`):**
   - Lấy ngày commit gần nhất (`git -C "$repoRoot" log -1 --format=%cs`) và ngày sửa gần nhất của `.git\index` / `.git\HEAD`; chọn mốc mới hơn làm `LastActivityDate` để hiển thị minh bạch trong báo cáo.

## 3. Lọc Bảo Vệ Tệp Nhạy Cảm & Phân Loại Hai Tầng Xử Lý

Mọi đường dẫn tương đối sau khi khử trùng lặp được nối với `$repoRoot`, kiểm tra lại phạm vi `<DriveLetter>:\` và `ReparsePoint` (Rule 2), sau đó phân đúng vào 1 trong 3 trạng thái:

1. **Tự động chặn bảo vệ (`HARD_BLOCKED` theo Mục 4 của Rule 2):**
   - Mọi tệp/thư mục khớp mẫu bí mật, khóa, chứng chỉ, CSDL cục bộ hoặc cấu hình IDE (`.env*`, `*.pem`, `*.key`, `*.keystore`, `credentials*`, `secrets*`, `*.sqlite*`, `*.db` ngoài nhánh `Library/` tái tạo của Unity, `.vscode/`, `.idea/`, `*.user`, `*.suo`...).
   - **Loại hoàn toàn khỏi danh sách xóa**, chỉ đếm số lượng/tên mẫu để báo người dùng biết đã được bảo vệ tự động ở Rule 7 (hoặc Rule 5 nếu chạy `--dry-run`).
2. **Nhóm Tái Tạo Được — Mức Xanh (`GIT_REGENERABLE` → `AUTO_CLEAN`):**
   - Khớp danh mục thư mục/tệp build, dependency và cache tái tạo được chuẩn trong Mục 4.1 của [Danh Mục Rác, Vùng Cấm & Mẫu `.gitignore`](../references/windows-junk-catalog.md) (`node_modules/`, `dist/`, `build/`, `out/`, `.next/`, `.nuxt/`, `.turbo/`, `.parcel-cache/`, `coverage/`, `bin/`, `obj/`, `target/`, `Library/`, `Temp/`, `Logs/`, `Build/`, `Builds/`, `.vs/`, `__pycache__/`, `.pytest_cache/`, `.mypy_cache/`, `.venv/`, `venv/`, `.gradle/`, `.cache/`, `*.log`, `*.tmp`...).
   - **Áp dụng cho MỌI repo Git trên ổ không phân biệt số ngày hoạt động** (`LastActivityDate` cũ hay mới đều đưa vào `AUTO_CLEAN`). Với thư mục `Library/` của Unity, ghi nhận để nhắc ngắn ở báo cáo cuối rằng Unity sẽ tự reimport lại khi mở dự án.
3. **Nhóm Mục Ignored Cần Xem Kỹ — Mức Vàng (`GIT_REVIEW_NEEDED` → `DEFERRED_REVIEW`):**
   - Mọi mục bị `.gitignore` bỏ qua khác không thuộc nhóm chặn cứng và không nằm trong danh sách tái tạo được chuẩn (ví dụ `output\_work/`, `input/*.mp4`, `exports/`, `downloads/`, `data/`, `UserSettings/`, `*.csproj`, `*.slnx`...).
   - Nếu là thư mục Mức Vàng, quét nhanh bên trong xem có lẫn tệp nhạy cảm thuộc Mục 4 Rule 2 không; nếu có thì lập tức chuyển sang nhóm `HARD_BLOCKED` để bảo vệ.
   - Tuyệt đối không đưa vào `AUTO_CLEAN`; bàn giao sang tầng chờ báo cáo ở Rule 5 & Rule 7.

## 4. Định Dạng Đầu Ra Bắt Buộc

Bàn giao **Bảng Kết Quả Quét Mục `.gitignore`** (chỉ liệt kê các repo có ít nhất 1 mục hợp lệ `> 0 B`, sắp xếp theo dung lượng giảm dần):
`Mã nhóm` | `Repo Git (đường dẫn)` | `Hoạt động gần nhất` | `Mục tái tạo được — AUTO_CLEAN (dung lượng)` | `Mục cần xem kỹ — DEFERRED_REVIEW (dung lượng)` | `Tệp nhạy cảm đã tự động bảo vệ`
