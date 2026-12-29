# Rule 1: Khảo Sát Trạng Thái Git

- **Phạm vi đơn logic:** Chỉ phụ trách thu thập trạng thái Git hiện tại bằng lệnh chỉ đọc, kiểm tra tính hợp lệ của repository và xác định tập tệp ứng viên ban đầu cần xử lý.
- **Đầu vào:** Thư mục làm việc hiện tại của repository Git và chỉ dẫn phạm vi từ người dùng (nếu có, ví dụ: chỉ commit tệp đã stage hoặc một thư mục cụ thể).
- **Đầu ra:** Bản tóm tắt ngữ cảnh Git (nhánh hiện tại, trạng thái HEAD/merge/rebase, danh sách tệp ứng viên phân loại theo staged/unstaged/untracked/deleted, nội dung diff, 5 commit gần nhất) kèm trạng thái `HỢP_LỆ`, `DỪNG_LỖI`, hoặc `DỪNG_HỎI`.

## 1. Thu Thập Ngữ Cảnh Git (Chỉ Đọc)

Chạy các lệnh chỉ đọc để nắm đầy đủ trạng thái hiện tại mà không làm biến đổi cây thư mục hay staging index:

1. Kiểm tra tính hợp lệ của repo và nhánh hiện tại:
   - `git rev-parse --is-inside-work-tree`
   - `git branch --show-current` (nếu rỗng nghĩa là đang ở trạng thái `DETACHED HEAD`)
   - `git rev-parse --verify HEAD` (để biết repo đã có commit đầu tiên hay đang là repo mới chưa có `HEAD`)
2. Kiểm tra trạng thái hoạt động dở dang trong `.git/` (`MERGE_HEAD`, `REBASE_HEAD`, `CHERRY_PICK_HEAD`, `REVERT_HEAD`) và danh sách thay đổi đầy đủ:
   - `git status --porcelain=v1 -uall` (chú ý cờ xung đột như `UU`, `AA`, `DD`)
3. Đọc tóm tắt diff, nội dung diff chi tiết và phong cách commit gần đây của repo:
   - `git diff --cached --stat` và `git diff --stat`
   - `git diff --cached` và `git diff`
   - `git log -n 5 --oneline` (bỏ qua nếu repo chưa có commit đầu tiên)

## 2. Kiểm Tra Điều Kiện Dừng Sớm (`DỪNG_LỖI`)

Trả về ngay `DỪNG_LỖI` và dừng quy trình khi gặp một trong các tình huống sau:

1. Thư mục hiện tại không phải là repository Git.
2. Không có bất kỳ thay đổi nào cần commit (`working tree clean` và index rỗng).
3. Repository đang có xung đột merge hoặc đang dở dang `merge` / `rebase` / `cherry-pick` / `revert`.

## 3. Xác Định Tập Tệp Ứng Viên Ban Đầu

1. **Người dùng chỉ định rõ phạm vi** (danh sách tệp, thư mục, hoặc nói rõ *"chỉ commit phần đã stage"*): lấy đúng các tệp thuộc phạm vi đó.
2. **Gọi commit nhanh mặc định (không chỉ định phạm vi):**
   - **Chưa có tệp nào staged:** Lấy toàn bộ tệp modified, deleted và untracked (không bị `.gitignore` bỏ qua) làm tập ứng viên.
   - **Đã có tệp staged và không còn tệp unstaged/untracked:** Lấy đúng tập tệp đã staged.
   - **Vừa có tệp staged vừa còn tệp unstaged/untracked khác:**
     - Nếu người dùng có dấu hiệu chủ động stage chọn lọc bằng tay (ví dụ: đã stage một phần tệp và để lại các tệp khác ở unstaged): đặt trạng thái `DỪNG_HỎI` để hỏi ngắn gọn xem chỉ xử lý phần đã staged hay gom toàn bộ thay đổi.
     - Nếu không có dấu hiệu tách chọn lọc (ví dụ: chỉ mới `git add` một tệp mới tạo cùng nhóm sửa đổi hiện tại): gom toàn bộ làm tập ứng viên và trả về `HỢP_LỆ`.

## 4. Định Dạng Đầu Ra Bắt Buộc

Bàn giao cho Rule 2 và các bước sau:
- `Trạng thái`: `HỢP_LỆ`, `DỪNG_LỖI`, hoặc `DỪNG_HỎI` (kèm lý do nếu dừng).
- `Nhánh hiện tại`, cờ `DETACHED HEAD` (có/không), cờ `repo chưa có HEAD` (có/không).
- `Danh sách tệp ứng viên` (ghi rõ từng tệp đang ở trạng thái staged, unstaged, untracked hay deleted).
- `Nội dung diff` liên quan và `5 commit gần nhất`.
