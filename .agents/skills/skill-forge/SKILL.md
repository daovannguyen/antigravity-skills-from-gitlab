---
name: skill-forge
description: >-
  Designs, clarifies, researches, decomposes, previews, and scaffolds custom
  Antigravity skills through six strictly ordered, atomic Vietnamese rules covering
  mandatory ambiguity clarification, flexible internet and GitHub research,
  progressive-disclosure decomposition, single-logic rule independence, standardized
  directory structure, and a full-file Proceed-button preview artifact before any
  disk writes. Use when the user asks to create a new skill, design an agent skill,
  scaffold SKILL.md, or "tạo skill". Do not use for managing plugin lifecycle
  (enable, disable, install, uninstall); use the plugin skill for those.
---

# Skill Forge — Quy Trình Tạo Skill Chuẩn Antigravity

`skill-forge` là skill điều phối toàn bộ quy trình thiết kế và khởi tạo một skill mới chuẩn Antigravity. Mọi bước cốt lõi được tách thành **6 file rule đơn logic và độc lập logic** trong thư mục `./rules/`, thực thi theo đúng trình tự nhân quả dưới đây.

## Rào Chắn Cứng (Hard Guardrails)

1. **Không tự đoán khi chưa hiểu:** Luôn chạy Rule 1 đầu tiên để làm rõ yêu cầu, và gọi lại Rule 1 bất cứ lúc nào ở các bước sau nếu phát sinh điểm mơ hồ hoặc xung đột cần người dùng chốt.
2. **Thực thi đủ 6 rule theo đúng thứ tự (`01 → 06`):** Không bỏ qua bất kỳ rule nào trừ khi người dùng yêu cầu tường minh.
3. **Tuyệt đối không ghi file trước khi được duyệt:** Không tạo thư mục, không ghi file vào workspace đích trước khi hoàn tất Rule 6 và nhận được thao tác bấm **Proceed** (hoặc xác nhận rõ ràng) từ người dùng.
4. **Không trùng tên mặc định:** Luôn kiểm tra tên skill mới không trùng với các skill mặc định hoặc skill đã tồn tại trong workspace/global.
5. **Rule viết bằng tiếng Việt:** Toàn bộ các file trong `rules/` của skill mới được viết bằng tiếng Việt rõ ràng (trừ khi người dùng yêu cầu ngôn ngữ khác).

---

## Quy Trình Thực Thi

### Bước 0: Tiếp nhận yêu cầu & Kiểm tra trùng tên
1. Ghi nhận yêu cầu gốc của người dùng và vị trí lưu đích dự kiến (mặc định `.agents/skills/<ten-skill>/` trong workspace hiện tại, trừ khi người dùng yêu cầu lưu global).
2. Kiểm tra danh sách skill hiện có trong thư mục đích và danh sách skill tích hợp để đảm bảo tên đề xuất không bị trùng.

### Bước 1: Hỏi làm rõ khi chưa hiểu hoặc còn mơ hồ
- Đọc và thực thi đầy đủ [Rule 1: Hỏi Làm Rõ Khi Chưa Hiểu Hoặc Còn Mơ Hồ](./rules/01-clarify-requirements.md).
- **Kết quả bàn giao:** Bản xác nhận yêu cầu rõ ràng (hoặc các câu trả lời đã được người dùng chốt dứt khoát).

### Bước 2: Tìm kiếm rule & tài liệu trên Internet & GitHub
- Đọc và thực thi đầy đủ [Rule 2: Tìm Kiếm Rule & Tài Liệu Trên Internet & GitHub](./rules/02-research-rules.md).
- **Kết quả bàn giao:** Bảng Tổng Hợp Rule & Tài Liệu Đã Sàng Lọc (kèm URL nguồn và mức ưu tiên).

### Bước 3: Chia nhỏ skill theo Progressive Disclosure
- Đọc và thực thi đầy đủ [Rule 3: Chia Nhỏ Skill](./rules/03-decompose-skill.md) dựa trên yêu cầu đã làm rõ và kết quả từ Bước 2.
- **Kết quả bàn giao:** Bảng Phân Tách Skill (cấp độ kiến trúc và phân bổ nội dung vào đúng lớp).

### Bước 4: Kiểm chuẩn Độc lập logic & Đơn logic cho từng rule
- Đọc và thực thi đầy đủ [Rule 4: Độc Lập Logic & Đơn Logic Cho Từng Rule](./rules/04-atomic-independent-rules.md) lên toàn bộ các nhóm rule dự kiến từ Bước 3.
- **Kết quả bàn giao:** Bảng Kiểm Chuẩn Rule Nguyên Tử đã có hợp đồng `Đầu vào → Logic → Đầu ra` và thứ tự thực thi DAG hợp lý.

### Bước 5: Đóng khung cấu trúc thư mục & soạn nháp 100% nội dung file
- Đọc và thực thi đầy đủ [Rule 5: Quy Định Cấu Trúc Thư Mục & Chuẩn File](./rules/05-directory-structure.md) để chốt sơ đồ cây thư mục và soạn hoàn chỉnh toàn bộ nội dung `SKILL.md`, tất cả file `rules/*.md` và các file khác (nếu có) **trong bộ nhớ** (chưa ghi ra đĩa).
- **Kết quả bàn giao:** Cây thư mục chuẩn Antigravity hoàn chỉnh + bản nháp 100% nội dung mọi file.

### Bước 6: Preview đầy đủ & Chờ người dùng bấm Proceed (BẮT BUỘC DỪNG)
- Đọc và thực thi đầy đủ [Rule 6: Preview Đầy Đủ Cấu Trúc, Toàn Bộ Rule & Mọi File Kèm Nút Proceed](./rules/06-preview-and-approve.md).
- Ghi đầy đủ bản preview vào artifact `<Artifact Directory Path>/skill_preview.md` với `ArtifactMetadata: { UserFacing: true, RequestFeedback: true }` để hiển thị nút **Proceed (Đồng ý)** giống `/plan`, rồi **dừng lượt chạy ngay lập tức**.
- Nếu người dùng để lại comment chỉnh sửa, quay lại điều chỉnh ở bước tương ứng (và chạy lại Rule 1 nếu có ý chưa rõ) rồi cập nhật `skill_preview.md` để người dùng duyệt tiếp.

### Bước 7: Ghi file ra đĩa & Tự kiểm tra hoàn thiện (Chỉ chạy sau khi duyệt)
Chỉ thực hiện bước này **sau khi người dùng bấm Proceed** hoặc xác nhận đồng ý:
1. Tạo toàn bộ thư mục (kể cả các thư mục khung `references/`, `resources/`, `scripts/` nếu được chốt để trống) và ghi nguyên văn toàn bộ các file đã duyệt.
2. Thực hiện tự kiểm tra xác minh sau khi ghi:
   - Cây thư mục thực tế khớp 100% với bản preview đã duyệt.
   - `SKILL.md` có YAML frontmatter hợp lệ ngay dòng 1, `name` chuẩn `kebab-case` khớp chính xác tên thư mục cha, `description` ở ngôi thứ ba, tổng số dòng `< 500`.
   - Mọi liên kết tương đối (`./...`, `../...`) trong `SKILL.md` và `rules/*.md` đều trỏ đến file tồn tại.
   - Mọi file trong `rules/` đều viết bằng tiếng Việt và có đủ `Phạm vi đơn logic`, `Đầu vào`, `Đầu ra`.
3. Báo cáo ngắn gọn kết quả kiểm tra kèm danh sách link clickable tới các file đã tạo.
