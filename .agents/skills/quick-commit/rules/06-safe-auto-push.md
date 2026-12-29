# Rule 6: Tự Động Push An Toàn & Bảo Vệ Nhánh Chính

- **Phạm vi đơn logic:** Chỉ phụ trách kiểm tra rào chắn bảo vệ nhánh chính và đẩy toàn bộ commit mới vừa tạo lên remote một cách an toàn trong 1 lần push mà không bao giờ ghi đè lịch sử.
- **Đầu vào:** Tên nhánh hiện tại, trạng thái detached HEAD (nếu có), danh sách kết quả commit đã hoàn tất thành công (`1..N` kèm `short SHA`) và cờ bỏ qua push nếu người dùng yêu cầu chỉ commit ở local.
- **Đầu ra:** Một trong bốn trạng thái `BỎ_QUA_THEO_YÊU_CẦU`, `CHẶN_NHÁNH_CHÍNH`, `ĐÃ_PUSH` (kèm remote/nhánh, trạng thái thiết lập upstream mới và URL tạo PR/MR nếu remote trả về), hoặc `LỖI_PUSH` kèm nguyên nhân và hướng dẫn khắc phục an toàn.

## 1. Điều Kiện Tiên Quyết & Cờ Bỏ Qua Push

1. Chỉ thực thi push khi toàn bộ chuỗi commit (`1..N`) từ Rule 5 đều đạt `THÀNH_CÔNG`.
2. Nếu người dùng đã nêu rõ chỉ muốn commit ở local (ví dụ: *"chỉ commit"*, *"đừng push"*, *"no push"*): không chạy bất kỳ lệnh mạng nào và trả về ngay `BỎ_QUA_THEO_YÊU_CẦU`.

## 2. Rào Chắn Cứng Bảo Vệ `main` / `master` & Detached HEAD

Xác minh lại tên nhánh trực tiếp trước khi push bằng `git branch --show-current`:

1. **Chặn tuyệt đối** và trả về `CHẶN_NHÁNH_CHÍNH` nếu:
   - Tên nhánh là `main` hoặc `master` (so sánh không phân biệt hoa/thường để phòng trường hợp trên Windows).
   - Tên nhánh trả về rỗng (đang ở trạng thái `DETACHED HEAD`).
2. **Thông điệp khi bị chặn:**
   - Khẳng định toàn bộ `N` commit (`short SHA`) đã được lưu an toàn ở local.
   - Nêu rõ đã chặn `git push` theo quy tắc bảo vệ nhánh chính (`main`/`master`).
   - Gợi ý bước tiếp theo an toàn: tạo nhánh mới từ trạng thái hiện tại (`git checkout -b <ten-nhanh-moi>`) rồi đẩy nhánh mới lên remote, hoặc mời người dùng xác nhận tường minh nếu thật sự muốn tự push.

## 3. Kiểm Tra Remote & Thiết Lập Upstream Tự Động

1. Kiểm tra danh sách remote bằng `git remote`:
   - Nếu kết quả rỗng (chưa cấu hình remote): dừng và trả về `LỖI_PUSH` với thông báo *"Chưa có remote được cấu hình; các commit đã lưu an toàn ở local"*.
2. Kiểm tra nhánh hiện tại đã gắn upstream chưa bằng `git rev-parse --abbrev-ref --symbolic-full-name '@{u}'`:
   - **Đã có upstream:** chạy `git push` (đẩy trọn vẹn toàn bộ `N` commit vừa tạo trong 1 lượt).
   - **Chưa có upstream:** chọn `origin` (hoặc remote duy nhất nếu repo chỉ có 1 remote không tên `origin`) và chạy `git push -u <remote> <branch>`.

## 4. Xử Lý Lỗi Đẩy Mã An Toàn (Cấm Force Push)

1. **Cấm tuyệt đối force push:** Không bao giờ chạy `git push --force`, `git push -f`, hay `git push --force-with-lease`.
2. **Khi gặp lỗi `non-fast-forward` / `rejected (fetch first)`:**
   - Dừng ngay và trả về `LỖI_PUSH`.
   - Giải thích rõ nhánh `<branch>` trên remote đang có commit mới hơn local.
   - Đề xuất lệnh đồng bộ an toàn `git pull --rebase` (hoặc `git pull`), xử lý xung đột nếu có rồi push lại.
3. **Khi gặp lỗi xác thực, lỗi mạng hoặc server chặn push:**
   - Không lặp lại tự động; trả về `LỖI_PUSH` kèm thông báo lỗi cốt lõi để người dùng xử lý quyền truy cập hoặc kết nối.
