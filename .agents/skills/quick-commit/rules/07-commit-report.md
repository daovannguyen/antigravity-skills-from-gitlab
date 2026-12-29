# Rule 7: Báo Cáo Kết Quả Commit & Push

- **Phạm vi đơn logic:** Chỉ phụ trách tổng hợp kết quả thực thi từ các bước trước để xuất báo cáo kết quả đầy đủ bằng tiếng Việt (giữ nguyên commit message tiếng Anh chuẩn Conventional Commits) kèm gợi ý bước tiếp theo khi có cảnh báo, chặn hoặc lỗi.
- **Đầu vào:** Tên nhánh hiện tại, kết quả kiểm tra an toàn (Rule 2), danh sách commit đã tạo gồm `short SHA` / commit message tiếng Anh / danh sách tệp / thống kê `+thêm/-xóa` dòng / trạng thái Git hook (Rule 5), trạng thái push cùng URL tạo PR/MR nếu có (Rule 6), hoặc thông tin dừng/lỗi nếu quy trình kết thúc sớm.
- **Đầu ra:** Bản báo cáo kết quả chuẩn hóa bằng tiếng Việt hiển thị trực tiếp cho người dùng, bao quát đúng kịch bản thực tế (`HOÀN_TẤT`, `CHẶN_PUSH_HOẶC_BỎ_QUA`, hoặc `DỪNG_SỚM_DO_RỦI_RO_HOẶC_LỖI`).

## 1. Nguyên Tắc Trình Bày & Bảo Mật Báo Cáo

1. **Ngôn ngữ nhất quán:** Toàn bộ nhãn mục, trạng thái, nhận xét và hướng dẫn viết bằng **tiếng Việt**; giữ nguyên 100% nguyên văn chuỗi commit message **tiếng Anh** (header, và body/footer nếu có).
2. **Chỉ đọc, không biến đổi Git:** Không chạy bất kỳ lệnh ghi Git nào ở bước này. Nếu thiếu thống kê dòng `+thêm/-xóa` hoặc danh sách tệp của một commit vừa tạo, chỉ được dùng lệnh chỉ đọc `git show --shortstat --name-status --format="" <short-sha>`.
3. **Bảo mật tuyệt đối khi báo lỗi Rule 2:** Tuyệt đối không in lại nguyên văn giá trị secret/token/mật khẩu; luôn hiển thị dạng đã che mờ (ví dụ: `ghp_****`, `AKIA****`).
4. **Giới hạn gọn danh sách tệp:** Nếu một commit thay đổi `≤ 10` tệp thì liệt kê đầy đủ từng đường dẫn (kèm ký hiệu `A`/`M`/`D`/`R`); nếu `> 10` tệp thì liệt kê 10 tệp tiêu biểu và ghi `... và <K> tệp khác` (vẫn giữ tổng số tệp và `+A/-D` dòng đầy đủ).

## 2. Năm Phần Nội Dung Của Báo Cáo Đầy Đủ

1. **Tổng quan trạng thái:** Trạng thái chung, nhánh hiện tại (hoặc `DETACHED HEAD`), tổng số commit đã tạo (`N`), trạng thái kiểm tra bảo mật (Rule 2), trạng thái Git hook (Rule 5) và trạng thái Push (Rule 6).
2. **Chi tiết từng commit (`1..N`):** Hiển thị theo đúng thứ tự thực thi: `short SHA`, commit message tiếng Anh nguyên văn, thống kê (`<số-tệp> tệp, +<thêm>/-<xóa> dòng`) và danh sách tệp thay đổi. *(Bỏ qua phần này nếu chưa tạo được commit nào).*
3. **Trạng thái kiểm tra & đẩy mã:** Ghi rõ kết quả quét secret/tệp nhạy cảm, kết quả Git hook (`Vượt qua` / `Không có hook` / `Lỗi hook`), và chi tiết push (đích `remote/nhánh`, có thiết lập upstream `-u` hay không, hoặc lý do chặn/bỏ qua).
4. **Cảnh báo & Gợi ý bước tiếp theo (hiển thị khi có chặn, lỗi, hoặc URL tạo PR/MR):**
   - **Bị chặn push `main`/`master` hoặc `DETACHED HEAD`:** Khẳng định các commit an toàn ở local; gợi ý `git checkout -b <ten-nhanh-moi>` rồi `git push -u origin <ten-nhanh-moi>`.
   - **Lỗi `non-fast-forward` khi push:** Gợi ý chạy `git pull --rebase`, xử lý xung đột (nếu có) rồi `git push` lại (không gợi ý `--force`).
   - **Lỗi Git hook (`LỖI_HOOK`):** Liệt kê các commit `1..(k-1)` đã thành công (nếu có), nêu rõ nguyên nhân hook thất bại ở nhóm `k` và hướng sửa (không gợi ý `--no-verify`).
   - **Chặn rủi ro bảo mật (`CHẶN_RỦI_RO`):** Liệt kê tệp/vị trí vi phạm (đã che mờ secret), gợi ý loại khỏi commit, cập nhật `.gitignore` và xoay vòng khóa nếu từng lộ vào lịch sử cũ.
   - **Push thành công có link tạo PR/MR:** Đính kèm ngắn gọn đường dẫn tạo Pull Request / Merge Request do remote trả về (nếu có).

## 3. Mẫu Định Dạng Chuẩn

### Mẫu A — Hoàn tất commit (đã push / chặn push nhánh chính / bỏ qua push)

```markdown
### Báo Cáo Quick Commit
- **Trạng thái:** <Thành công (Đã commit & push) | Đã commit — Chặn push nhánh chính | Đã commit — Bỏ qua push theo yêu cầu>
- **Nhánh:** `<tên-nhánh>` | **Số commit:** `<N>`
- **Kiểm tra an toàn:** Sạch secret & tệp nhạy cảm | **Git hook:** <Vượt qua | Không có hook>
- **Push:** <Đã push lên `origin/<nhánh>` (thiết lập upstream mới nếu có) | Đã chặn push thẳng vào `main`/`master` (commit an toàn ở local) | Bỏ qua theo yêu cầu>

#### Chi Tiết Commit
1. **`<short-sha-1>`** — `<commit-header-tiếng-Anh-1>` (`<k1>` tệp, `+<a1>/-<d1>` dòng)
   - Tệp: `M path/to/file1`, `A path/to/file2`
   - *(Nếu có body/footer, hiển thị gọn bên dưới)*

#### Bước Tiếp Theo *(chỉ hiển thị khi bị chặn, có cảnh báo, hoặc có URL tạo PR/MR)*
- <Gợi ý cụ thể theo tình huống>
```

### Mẫu B — Dừng sớm do rủi ro bảo mật, lỗi hook hoặc lỗi hệ thống

```markdown
### Báo Cáo Quick Commit — Dừng Giữa Chừng
- **Trạng thái:** <Dừng ở Rule X — Lý do ngắn gọn>
- **Nhánh:** `<tên-nhánh>`
- **Commit đã tạo trước khi dừng:** <Không có | Liệt kê 1..(k-1) kèm `short SHA` và header>
- **Chi tiết vấn đề:** <Mô tả ngắn nguyên nhân gốc; che mờ tuyệt đối nếu có secret>
- **Push:** Chưa thực hiện

#### Gợi Ý Xử Lý
- <1–3 gạch đầu dòng hành động khắc phục an toàn>
```
