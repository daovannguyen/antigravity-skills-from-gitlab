# Rule 6: Preview Đầy Đủ Cấu Trúc, Toàn Bộ Rule & Mọi File Kèm Nút Proceed

- **Phạm vi đơn logic:** Chỉ phụ trách đóng gói bản preview đầy đủ 100% thành Artifact có nút **Proceed (Đồng ý)** giống `/plan` và khóa tuyệt đối thao tác ghi đĩa cho tới khi người dùng phê duyệt.
- **Đầu vào:** Sơ đồ cây thư mục hoàn chỉnh + bảng nguồn rule/tài liệu (Rule 2) + bảng kiểm chuẩn rule (Rule 4) + toàn bộ nội dung nguyên văn của mọi file dự kiến (Rule 5).
- **Đầu ra:** File Artifact `<Artifact Directory Path>/skill_preview.md` có nút **Proceed** và trạng thái chờ xác nhận của người dùng.

## 1. Rào Chắn Bắt Buộc (Hard Guardrails)

1. **Tuyệt đối không ghi đĩa trước khi duyệt:** Không gọi `write_file` / `edit_file` vào thư mục workspace đích và không chạy lệnh tạo file/thư mục nào cho đến khi người dùng bấm **Proceed** (hoặc nhắn xác nhận rõ ràng).
2. **Hợp đồng không cắt xén (No-Elision Contract):**
   - Phải hiển thị **đầy đủ 100% nguyên văn** mọi file dự kiến tạo mới hoặc chỉnh sửa — đặc biệt là **đầy đủ toàn bộ từng file rule định tạo** (`rules/*.md` và `AGENTS.md` nếu có).
   - Cấm tuyệt đối dùng `...`, `// phần còn lại tương tự`, `[nội dung giữ nguyên]`, hoặc `TODO` thay cho nội dung thật.
3. **Chống vỡ định dạng Markdown:** Khi hiển thị file `.md` có chứa khối mã 3 dấu backtick (` ``` `), bắt buộc bọc khối preview bên ngoài bằng **4 dấu backtick** (` ````markdown ... ```` `).

## 2. Cơ Chế Hiển Thị Nút Proceed (Đồng Ý) Giống `/plan`

1. Ghi bản preview vào `<Artifact Directory Path>/skill_preview.md` bằng công cụ `write_file` (`Overwrite: true`) kèm **đầy đủ `ArtifactMetadata`**:
   ```json
   {
     "UserFacing": true,
     "RequestFeedback": true,
     "Summary": "Preview đầy đủ cây thư mục, toàn bộ rule định tạo và nguyên văn 100% nội dung các file của skill <ten-skill>. Bấm Proceed để tạo file hoặc bôi đen comment để chỉnh sửa."
   }
   ```
2. Ngay sau khi tạo `skill_preview.md`, **dừng lượt chạy** (không gọi thêm tool tạo file):
   - Nhắn ngắn gọn trỏ link clickable đến `skill_preview.md` (không tóm tắt lặp lại nội dung artifact).
   - Mời người dùng bấm **Proceed** để tạo file hoặc comment trực tiếp vào dòng cần sửa.
3. **Khi người dùng gửi comment chỉnh sửa:** Cập nhật lại `skill_preview.md` (giữ nguyên `UserFacing: true`, `RequestFeedback: true`) và tiếp tục chờ duyệt.
4. **Fallback (chỉ khi môi trường không hỗ trợ ArtifactMetadata):** In đầy đủ 7 mục bên dưới ra khung chat và dừng chờ người dùng xác nhận bằng tin nhắn.

## 3. Cấu Trúc 7 Mục Bắt Buộc Trong `skill_preview.md`

1. **Tóm tắt tổng quan:** Tên skill, đường dẫn đích, cấp độ chia nhỏ, tổng số file, tổng số file rule, tổng số dòng ước tính.
2. **Preview cây thư mục đầy đủ (ASCII Tree):** Đầy đủ mọi thư mục (kể cả thư mục để trống nếu có) và từng file với nhãn `[NEW]` / `[MODIFY]`, vai trò và số dòng từng file.
3. **Sơ đồ luồng hoạt động (Mermaid):** Biểu đồ `flowchart TD` hoặc `flowchart LR` minh họa thứ tự thực thi của `SKILL.md` và các rule.
4. **Bảng kiểm tra chuẩn Antigravity & Kiểm chuẩn Đơn logic / Độc lập logic:** Kiểm tra tên không trùng, `name` khớp tên thư mục (`kebab-case`), `description` ngôi thứ 3, giới hạn dòng/bytes, liên kết nội bộ hợp lệ, và xác nhận từng rule đều đạt chuẩn Đơn logic & Độc lập logic.
5. **Danh sách toàn bộ Rule định tạo kèm nguồn Internet/GitHub:** Liệt kê rõ từng file rule theo đúng thứ tự, nêu 1 logic duy nhất + `Đầu vào` / `Đầu ra` + URL nguồn tham chiếu.
6. **Nội dung nguyên văn 100% TẤT CẢ file định tạo:**
   - Ưu tiên hiển thị `SKILL.md` và **toàn bộ các file `rules/*.md`** trước, tiếp đến các file trong `references/`, `resources/`, `scripts/` (nếu có).
   - Mỗi file một mục riêng: `### File X/N: <đường-dẫn-tương-đối>` (Vai trò | Số dòng | Trạng thái) kèm khối mã nguyên văn 100%.
7. **Hướng dẫn phê duyệt:** Nhắc người dùng bấm **Proceed** để tạo toàn bộ thư mục/file & kiểm tra hoàn thiện, hoặc bôi đen comment chỉnh sửa.
