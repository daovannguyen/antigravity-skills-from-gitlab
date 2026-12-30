# Rule 6: Đồng Bộ & Dọn Tệp `.gitkeep`

- **Phạm vi đơn logic:** Chỉ quản lý tệp `.gitkeep` trong phạm vi cây thư mục mục tiêu để Git theo dõi được các thư mục lá rỗng và dọn sạch `.gitkeep` thừa ở các thư mục đã có nội dung, đồng thời tuân thủ tuyệt đối ngoại lệ tệp ẩn của Unity.
- **Đầu vào:** `ValidatedTargetTree` (từ Rule 3), `OperationLog` (từ Rule 5) và các ngoại lệ trong [Danh Mục Unity Special Folders](../references/unity-special-folders.md).
- **Đầu ra:** `GitkeepLog` gồm danh sách tệp `.gitkeep` đã tạo mới, đã giữ nguyên, đã dọn bỏ và các thư mục bị loại trừ do ngoại lệ Unity.

## 1. Phạm Vi & Ngoại Lệ Bắt Buộc Của Unity

1. **Lý do dùng `.gitkeep` an toàn trong Unity:**
   - Git không lưu thư mục rỗng; tệp `.gitkeep` giúp giữ nguyên kiến trúc thư mục khi đồng bộ qua Git.
   - Unity tự động bỏ qua mọi tệp bắt đầu bằng dấu `.` bên trong `Assets/`, nên `.gitkeep` không bị import và không sinh tệp `.gitkeep.meta`.
2. **Ngoại lệ CỨNG — Tuyệt đối loại trừ `Assets/StreamingAssets/`:**
   - Theo tài liệu Unity Manual, quy tắc bỏ qua tệp bắt đầu bằng `.` **không áp dụng** bên trong `Assets/StreamingAssets/` — mọi tệp ở đó đều được sao chép nguyên vẹn vào bản build.
   - **Quy định:** Tuyệt đối **không tạo** `.gitkeep` bên trong `Assets/StreamingAssets/` hoặc bất kỳ thư mục con nào của nó; ghi nhận vào `skippedExceptions` nếu gặp.
3. **Không động chạm ngoài phạm vi:**
   - Chỉ thao tác `.gitkeep` trên các thư mục thuộc `ValidatedTargetTree` (trong phạm vi `Assets/_Project/`, bao gồm `Assets/_Project/ThirdPartyPackages/` nếu mới tạo và còn trống); không tự ý chèn hoặc xóa `.gitkeep` bên trong thư mục gói bên thứ ba đã chứa tài sản sẵn có.

## 2. Quy Tắc Thêm `.gitkeep` Chỉ Ở Thư Mục Lá Rỗng

Xác định tập thư mục cần kiểm tra trong `ValidatedTargetTree` (trừ danh sách ngoại lệ ở Mục 1):
1. **Định nghĩa "Thư mục lá rỗng" (Empty Leaf Directory):**
   - Không chứa bất kỳ thư mục con nào bên trong.
   - Không chứa bất kỳ tệp nào khác (ngoài chính `.gitkeep` nếu đã có).
2. **Quy tắc đặt tệp:**
   - Nếu là **thư mục lá rỗng** và chưa có `.gitkeep`: tạo tệp rỗng `0 byte` tên chính xác là `.gitkeep` (UTF-8 không BOM, không nội dung) rồi ghi vào `addedGitkeeps`.
   - Nếu là **thư mục lá rỗng** và đã có `.gitkeep`: giữ nguyên và ghi vào `keptGitkeeps`.
   - Nếu thư mục **có thư mục con** (thư mục cha): **không đặt `.gitkeep`** vì Git đã tự động theo dõi thư mục cha thông qua tệp hoặc `.gitkeep` ở các thư mục con bên dưới.

## 3. Quy Tắc Dọn `.gitkeep` Thừa & Kiểm Tra `.gitkeep.meta`

1. **Dọn `.gitkeep` thừa ở thư mục đã có nội dung:**
   - Với mọi thư mục trong phạm vi kiểm tra đang có tệp `.gitkeep`: nếu thư mục đó đã chứa **ít nhất 1 tệp tài sản thật hoặc 1 thư mục con**, xóa tệp `.gitkeep` thừa (dùng `git rm` nếu đang được Git theo dõi, ngược lại xóa tệp thông thường) và ghi vào `removedRedundantGitkeeps`.
2. **Phát hiện `.gitkeep.meta` bất thường:**
   - Nếu phát hiện tệp `.gitkeep.meta` (có thể do thao tác thủ công trước đó tạo nhầm): không âm thầm bỏ qua; ghi cảnh báo vào `warnings` (chỉ xóa nếu đi kèm `.gitkeep` vừa bị dọn hoặc sau khi báo rõ cho người dùng).

## 4. Định Dạng Đầu Ra Bắt Buộc

Bàn giao `GitkeepLog` gồm:
- `addedGitkeeps`: danh sách đường dẫn `.gitkeep` vừa tạo mới.
- `keptGitkeeps`: danh sách `.gitkeep` đã có sẵn và giữ nguyên.
- `removedRedundantGitkeeps`: danh sách `.gitkeep` thừa đã dọn sạch.
- `skippedExceptions`: danh sách thư mục không đặt `.gitkeep` do ngoại lệ Unity (ví dụ `Assets/StreamingAssets`).
- `warnings`: cảnh báo về `.gitkeep.meta` bất thường (nếu có).
