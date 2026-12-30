# Rule 7: Tổng Hợp AI-Ready Brief & Xuất Artifact An Toàn

- **Phạm vi đơn logic:** Chỉ phụ trách tổng hợp bộ hồ sơ đã kiểm định thành tài liệu **AI-Ready Brief** chuẩn hóa bằng đúng ngôn ngữ làm việc và xuất ra file Artifact Markdown trong khung chat mà không ghi vào workspace trừ khi người dùng yêu cầu.
- **Đầu vào:** Bộ Hồ Sơ Phần 1–4 Đã Chuẩn Hóa (từ Rule 6, đã gộp câu chốt bổ sung nếu có) + Ngôn ngữ làm việc (Rule 1) + Mẫu cấu trúc `../resources/ai-ready-brief-template.md`.
- **Đầu ra:** File Artifact `<Artifact Directory Path>/ai_ready_brief_<slug>.md` (`UserFacing: true, RequestFeedback: false`) kèm tin nhắn bàn giao ngắn gọn có đường dẫn clickable.

## 1. Quy Tắc Tổng Hợp Tài Liệu AI-Ready Brief

1. **Áp dụng đúng khung mẫu:** Đọc và dựng nội dung theo đầy đủ 9 phần trong `../resources/ai-ready-brief-template.md` (chỉ lược bỏ Mục 7 — Ví dụ mẫu nếu người dùng xác nhận không có mẫu tham chiếu và ghi chú ngắn *"Không có mẫu tham chiếu bắt buộc"*).
2. **Viết đúng ngôn ngữ làm việc:** Toàn bộ tiêu đề, nội dung, bảng biểu và khối Prompt thực thi phải viết bằng đúng **ngôn ngữ làm việc** đã xác nhận ở Rule 1 (mặc định tiếng Việt, giữ nguyên thuật ngữ chuyên môn tiếng Anh khi tự nhiên).
3. **Truy xuất trung thực & Không để trống:**
   - Bám sát 100% quyết định của người dùng từ 4 phần phỏng vấn; mọi suy luận mặc định bắt buộc gắn thẻ `[Giả định]` ở đúng mục tương ứng và tổng hợp lại tại Mục 8.
   - Xóa sạch toàn bộ dòng hướng dẫn/placeholder của file mẫu; cấm để lại `TODO`, `[điền vào đây]` hay `...`.
4. **Hoàn thiện Mục 9 — Khối Prompt Sẵn Sàng Cho AI Thực Thi:**
   - Biên soạn thành một khối chỉ dẫn tự đứng độc lập, đặt rõ các thẻ phân tách `<role>`, `<context>`, `<objective>`, `<requirements>`, `<non_goals>`, `<constraints>`, `<output_format>`, `<acceptance_criteria>`, `<uncertainty_rule>` (dịch nhãn mô tả nội dung bên trong theo ngôn ngữ làm việc).
   - Mục tiêu là người dùng chỉ cần đưa cả file Artifact này hoặc sao chép riêng Mục 9 cho bất kỳ mô hình AI nào cũng thực thi được chính xác ngay lượt đầu.

## 2. Quy Tắc Đặt Tên, Xuất Artifact & Khóa An Toàn Workspace

1. **Quy ước tên file Artifact:**
   - Dùng định dạng `ai_ready_brief_<slug>.md` (chữ thường, không dấu tiếng Việt, tối đa `5–6` từ khóa mô tả ngắn vấn đề, nối bằng gạch dưới `_`).
   - Ví dụ: `ai_ready_brief_onboarding_email_flow.md` hoặc `ai_ready_brief_ke_hoach_ra_mat_app.md`.
2. **Ghi Artifact trong khung chat:**
   - Gọi công cụ `write_file` lưu vào `<Artifact Directory Path>/ai_ready_brief_<slug>.md` với `Overwrite: true` và đầy đủ `ArtifactMetadata`:
     - `UserFacing: true`
     - `RequestFeedback: false`
     - `Summary`: `1–2` dòng mô tả ngắn gọn vấn đề đã làm rõ, nhóm lĩnh vực và mục đích dùng cho AI thực thi.
3. **Khóa cứng workspace (Hard Workspace Lock):**
   - **Tuyệt đối không** tạo hay ghi file vào thư mục dự án hiện tại.
   - Chỉ ghi thêm bản sao vào workspace khi người dùng **yêu cầu tường minh** trong cuộc trò chuyện (ví dụ chỉ rõ đường dẫn đích hoặc đề nghị *"lưu thêm bản vào thư mục dự án giúp mình"*).

## 3. Tin Nhắn Bàn Giao Sau Khi Xuất Artifact

Sau khi ghi Artifact thành công, gửi phản hồi ngắn gọn (không chép lặp lại toàn bộ nội dung file Artifact ra khung chat):
1. Cung cấp đường dẫn clickable tới file Artifact vừa xuất (`[ai_ready_brief_<slug>.md](file:///...)`).
2. Tóm tắt nhanh `2–3` điểm kiểm soát: số hạng mục phạm vi chính, số tiêu chí hoàn thành đã chốt, và số mục đang gắn `[Giả định]` cần lưu ý (nếu có).
3. Gợi ý bước tiếp theo: người dùng có thể dùng ngay Brief này để giao cho AI thực thi, yêu cầu chỉnh sửa bất kỳ phần nào, hoặc bảo lưu bản sao vào thư mục dự án nếu muốn.
