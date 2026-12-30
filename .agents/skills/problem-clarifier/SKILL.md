---
name: problem-clarifier
description: >-
  Conducts a deep, section-by-section requirements interview when the user
  presents a rough problem, idea, or request—progressing through Goal and
  Context, Scope and Deliverables, Constraints and Acceptance Criteria, and
  Risks and Edge Cases—then validates AI-readiness and exports a structured
  AI-ready Brief Markdown Artifact in the user's input language without writing
  files into the project workspace unless explicitly requested. Use when the
  user asks to "làm rõ vấn đề", "phỏng vấn làm rõ ý", "viết brief cho AI",
  "đặt câu hỏi làm rõ yêu cầu", "clarify problem", "refine requirements",
  "AI-ready brief", or gives a vague problem and wants structured questions
  before execution. Do not use when the user wants immediate code execution on
  an already clear task, trivial one-line Q&A, or creating a new Antigravity
  skill (use skill-forge for that).
---

# Problem Clarifier — Quy Trình Phỏng Vấn Làm Rõ Vấn Đề & Xuất AI-Ready Brief

`problem-clarifier` tiếp nhận một vấn đề, ý tưởng hoặc yêu cầu còn sơ khai thuộc bất kỳ lĩnh vực nào, thực hiện **phỏng vấn sâu lần lượt từng phần** để bóc tách ý định thật sự của người dùng, kiểm định tính sẵn sàng thực thi cho AI và xuất ra một tài liệu **AI-Ready Brief** chuẩn hóa dưới dạng Artifact. Toàn bộ quy trình gồm **7 file rule nguyên tử** trong `./rules/`, thực thi theo đúng thứ tự `01 → 07`.

## Rào Chắn Cứng (Hard Guardrails)

1. **Không nhảy thẳng vào giải pháp hay thực thi:** Khi đang chạy `problem-clarifier`, tuyệt đối không viết code triển khai, không viết bài hoàn chỉnh hay thực thi yêu cầu gốc thay cho bước làm rõ; sản phẩm duy nhất của skill này là tài liệu **AI-Ready Brief** đã được làm rõ.
2. **Không tự bịa yêu cầu hoặc ràng buộc:** Mọi nội dung chưa được người dùng xác nhận phải đặt câu hỏi làm rõ; nếu người dùng yêu cầu bỏ qua hoặc dừng sớm, mọi phần suy luận mặc định bắt buộc gắn nhãn tường minh `[Giả định]`.
3. **Chỉ xuất Artifact trong khung chat:** Luôn xuất file kết quả vào `<Artifact Directory Path>/ai_ready_brief_<slug>.md`. Tuyệt đối không tạo hoặc ghi file vào thư mục dự án (workspace) trừ khi người dùng yêu cầu tường minh.
4. **Theo đúng ngôn ngữ người dùng nhập:** Toàn bộ câu hỏi phỏng vấn và nội dung file AI-Ready Brief đầu ra phải dùng ngôn ngữ người dùng sử dụng khi đưa vấn đề (mặc định tiếng Việt, giữ thuật ngữ chuyên môn tiếng Anh khi tự nhiên).
5. **Chống nịnh & phản biện xây dựng:** Không khen xã giao hay đồng ý mù quáng với ý tưởng mơ hồ; luôn đặt câu hỏi sắc bén để phát hiện mâu thuẫn, lỗ hổng và cắt bớt phạm vi thừa (YAGNI/KISS).

---

## Nguyên Tắc Tương Tác Phỏng Vấn Xuyên Suốt (Áp Dụng Cho Rules 02–05)

- **Đi từng phần, không dồn tất cả vào một lượt:** Hoàn tất lần lượt 4 phần (Mục tiêu & Bối cảnh → Phạm vi & Đầu ra → Ràng buộc & Tiêu chí hoàn thành → Rủi ro, Edge Cases & Giả định).
- **Giới hạn `2–4` câu hỏi sắc bén mỗi lượt:** Tránh quá tải nhận thức. Trước khi hỏi phần mới, luôn tóm tắt ngắn `2–4` gạch đầu dòng những gì vừa chốt ở phần trước để người dùng đối chiếu.
- **Chọn đúng hình thức hỏi:**
  - Dùng công cụ `ask_question` với phương án đề xuất ở vị trí đầu kèm `(Recommended)` cho các câu hỏi có hướng lựa chọn rõ ràng.
  - Dùng câu hỏi văn bản đánh số ngắn gọn (kèm gợi ý ví dụ) cho câu hỏi mở cần khai phá chi tiết riêng của người dùng.
- **Tôn trọng quyền bỏ qua và dừng sớm:** Nếu người dùng nói *"bỏ qua phần này"*, *"đủ rồi"*, *"xuất file luôn"* hoặc *"phần còn lại tự đề xuất giả định"*, lập tức dừng hỏi, ghi nhận các khoảng trống còn lại dưới dạng `[Giả định]` và chuyển thẳng sang Bước 6 → Bước 7.
- **Tra cứu câu hỏi theo lĩnh vực khi cần:** Khi gặp lĩnh vực cụ thể cần câu hỏi đào sâu sát thực tế hơn, đọc mục tương ứng trong [Ngân Hàng Câu Hỏi Theo Lĩnh Vực](./references/domain-question-banks.md).

---

## Quy Trình Thực Thi Tuần Tự (`01 → 07`)

### Bước 1: Tiếp nhận vấn đề, nhận diện ngữ cảnh & lập bản đồ lỗ hổng
- Đọc và thực thi đầy đủ [Rule 1: Tiếp Nhận Vấn Đề & Lập Bản Đồ Lỗ Hổng](./rules/01-intake-and-gap-analysis.md).
- **Đầu ra bàn giao:** Hồ Sơ Chẩn Đoán Ban Đầu (`Ngôn ngữ`, `Lĩnh vực`, `[Đã có]`, trạng thái 4 trụ cột và danh sách lỗ hổng trọng yếu).

### Bước 2: Phỏng vấn sâu Phần 1 — Mục tiêu, Vấn đề gốc & Bối cảnh
- Đọc và thực thi đầy đủ [Rule 2: Phỏng Vấn Mục Tiêu & Bối Cảnh](./rules/02-clarify-goal-and-context.md).
- **Đầu ra bàn giao:** Hồ Sơ Phần 1 Đã Chốt (hoặc trạng thái `DỪNG_SỚM` để đi thẳng tới Bước 6).

### Bước 3: Phỏng vấn sâu Phần 2 — Phạm vi, Non-Goals & Định dạng đầu ra
- Đọc và thực thi đầy đủ [Rule 3: Phỏng Vấn Phạm Vi & Đầu Ra](./rules/03-clarify-scope-and-outputs.md).
- **Đầu ra bàn giao:** Hồ Sơ Phần 2 Đã Chốt (hoặc trạng thái `DỪNG_SỚM` để đi thẳng tới Bước 6).

### Bước 4: Phỏng vấn sâu Phần 3 — Ràng buộc cứng & Tiêu chí hoàn thành
- Đọc và thực thi đầy đủ [Rule 4: Phỏng Vấn Ràng Buộc & Tiêu Chí Hoàn Thành](./rules/04-clarify-constraints-and-criteria.md).
- **Đầu ra bàn giao:** Hồ Sơ Phần 3 Đã Chốt (hoặc trạng thái `DỪNG_SỚM` để đi thẳng tới Bước 6).

### Bước 5: Phỏng vấn sâu Phần 4 — Rủi ro, Trường hợp biên & Giả định
- Đọc và thực thi đầy đủ [Rule 5: Phỏng Vấn Rủi Ro, Edge Cases & Giả Định](./rules/05-clarify-risks-and-assumptions.md).
- **Đầu ra bàn giao:** Hồ Sơ Phần 4 Đã Chốt gồm bảng tách bạch `[Đã xác nhận]` và `[Giả định]`.

### Bước 6: Kiểm định độ sẵn sàng thực thi cho AI
- Đọc và thực thi đầy đủ [Rule 6: Kiểm Định Độ Sẵn Sàng Cho AI](./rules/06-validate-ai-readiness.md).
- **Đầu ra bàn giao:** Báo Cáo Kiểm Định (`ĐẠT_CHUẨN` hoặc `CẦN_CHỐT_BỔ_SUNG`).
- Nếu nhận `CẦN_CHỐT_BỔ_SUNG` và người dùng chưa yêu cầu dừng sớm: hỏi đúng **1 lượt chốt cuối (`1–3` câu)** để gỡ mâu thuẫn/lỗ hổng nghiêm trọng, cập nhật câu trả lời vào bộ hồ sơ rồi chuyển sang Bước 7.

### Bước 7: Tổng hợp AI-Ready Brief & Xuất Artifact
- Đọc và thực thi đầy đủ [Rule 7: Tổng Hợp & Xuất Artifact AI-Ready Brief](./rules/07-synthesize-and-export-artifact.md) dựa trên mẫu [Mẫu AI-Ready Brief](./resources/ai-ready-brief-template.md).
- **Đầu ra bàn giao:** File Artifact `ai_ready_brief_<slug>.md` trong khung chat kèm đường dẫn clickable và tóm tắt ngắn gọn.
