# Rule 5: Stage Tường Minh & Thực Thi Git Commit

- **Phạm vi đơn logic:** Chỉ phụ trách cô lập đúng danh sách tệp của từng nhóm trong kế hoạch vào staging index và thực thi tuần tự các lệnh `git commit` an toàn trên đa hệ điều hành đồng thời tôn trọng git hook của repository.
- **Đầu vào:** Kế hoạch commit có thứ tự `[Nhóm 1 .. Nhóm N]` kèm danh sách đường dẫn tệp an toàn của từng nhóm, thông tin trạng thái staged ban đầu, cờ `repo chưa có HEAD` (có/không) và danh sách `[Message 1 .. Message N]`.
- **Đầu ra:** Danh sách kết quả các commit đã tạo (`short SHA`, nhánh, commit message đầy đủ, danh sách tệp kèm trạng thái, thống kê `+thêm/-xóa` dòng), trạng thái Git hook (`Vượt qua` / `Không có hook` / `Lỗi hook`) và trạng thái tổng `THÀNH_CÔNG` hoặc `LỖI_HOOK` / `LỖI_COMMIT` kèm vị trí nhóm bị lỗi và nguyên nhân gốc.

## 1. Cô Lập & Stage Tường Minh Theo Từng Nhóm (`1..N`)

Thực hiện tuần tự từ `Nhóm 1` đến `Nhóm N`:

1. **Làm sạch index an toàn khi tách nhiều commit (`N ≥ 2`):**
   - Nếu trước đó đã có tệp nằm sẵn trong staging index không thuộc `Nhóm k`, bỏ stage các tệp ngoài nhóm đó (chỉ tác động lên index, **tuyệt đối không chạm working tree**):
     - Khi repo đã có `HEAD`: `git restore --staged -- <cac-tep-ngoai-nhom>`
     - Khi repo mới chưa có `HEAD`: `git rm --cached -- <cac-tep-ngoai-nhom>`
   - **Cấm tuyệt đối** chạy `git restore <file>` thiếu cờ `--staged` (vì sẽ làm mất thay đổi local).
2. **Stage tường minh đúng tệp của `Nhóm k`:**
   - Chạy `git add -- <path1> <path2> ...` với đúng danh sách tệp của `Nhóm k` (bao gồm cả đường dẫn tệp đã xóa để ghi nhận thao tác xóa).
   - Không dùng `git add -A` hay `git add .`.
3. **Xác minh index khớp tuyệt đối trước khi commit:**
   - Chạy `git diff --cached --name-only` để chắc chắn index không rỗng và **chỉ chứa đúng các tệp thuộc `Nhóm k`** (không lọt tệp của nhóm sau hay tệp bị loại trừ).

## 2. Chạy `git commit` An Toàn Đa Shell

Chọn cú pháp phù hợp với shell hiện hành và nội dung của `Message k` để tránh lỗi diễn giải ký tự đặc biệt:

1. **Commit 1 dòng không chứa dấu nháy đơn hoặc ký tự mở rộng biến:**
   - **Windows PowerShell & Bash:** Dùng dấu nháy đơn bọc thông điệp để ngăn shell diễn giải biến (`$var`) hoặc ký tự backtick (`` ` ``):
     ```text
     git commit -m 'feat(auth): add jwt refresh flow'
     ```
2. **Commit đa dòng (có body/footer) hoặc chứa dấu nháy/backtick:**
   - Luôn truyền thông điệp qua chuẩn đầu vào (`stdin`) với cờ `-F -`:
   - **Windows PowerShell:** Dùng Here-String nháy đơn (trên PowerShell 5.1 không nối lệnh bằng `&&`, dùng `;` và kiểm tra `$LASTEXITCODE -eq 0`):
     ```powershell
     @'
     feat(auth): add jwt refresh flow

     Rotate refresh tokens on each renewal to limit replay exposure.
     '@ | git commit -F -
     ```
   - **Bash / Zsh (Linux/macOS):** Dùng Here-Doc nháy đơn:
     ```bash
     git commit -F - <<'EOF'
     feat(auth): add jwt refresh flow

     Rotate refresh tokens on each renewal to limit replay exposure.
     EOF
     ```

## 3. Tôn Trọng Git Hook, Dừng Ngay Khi Lỗi & Cấm Lệnh Phá Hủy

1. **Không vượt rào hook:** Tuyệt đối không truyền cờ `--no-verify` (`-n`) để bỏ qua `pre-commit` hoặc `commit-msg` hook trừ khi người dùng yêu cầu trực tiếp.
2. **Không phá hủy thay đổi:** Tuyệt đối không chạy `--amend`, `git reset --hard`, `git checkout -- .`, hay `git clean -fd`.
3. **Dừng chuỗi ngay lập tức khi `Nhóm k` thất bại (mã thoát khác `0`):**
   - Không chạy tiếp sang `Nhóm k+1` và không tự thử lại với `--no-verify`.
   - Kiểm tra `git status --short` để xem hook (như Prettier/ESLint/Ruff) có tự động sửa tệp nào hay không.
   - Trả về `LỖI_HOOK` (hoặc `LỖI_COMMIT`), báo rõ danh sách các nhóm `1..(k-1)` đã commit thành công (kèm `short SHA`), chỉ rõ `Nhóm k` bị dừng cùng nguyên nhân gốc để người dùng xử lý.

## 4. Xác Minh Sau Commit & Đầu Ra Bắt Buộc

Sau mỗi `git commit` thành công (mã thoát `0`), ghi nhận mã hash rút gọn bằng `git rev-parse --short HEAD` cùng danh sách tệp và thống kê dòng bằng `git show --shortstat --name-status --format="" HEAD`. Khi toàn bộ `1..N` hoàn tất, bàn giao cho Rule 6 và Rule 7:
- `Trạng thái tổng`: `THÀNH_CÔNG` (hoặc `LỖI_HOOK` / `LỖI_COMMIT`).
- `Trạng thái Git hook`: `Vượt qua`, `Không có hook`, hoặc `Lỗi hook`.
- `Danh sách commit đã tạo`: từng mục gồm `short SHA`, `tên nhánh`, `commit message tiếng Anh`, `danh sách tệp (A/M/D/R)`, và `thống kê số tệp + dòng thêm/xóa`.
