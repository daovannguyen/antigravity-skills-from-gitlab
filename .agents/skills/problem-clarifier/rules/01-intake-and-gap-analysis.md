# Rule 1: Tiếp Nhận Vấn Đề & Lập Bản Đồ Lỗ Hổng

- **Phạm vi đơn logic:** Chỉ phụ trách phân tích vấn đề ban đầu người dùng đưa ra để xác định ngôn ngữ làm việc, phân loại nhóm lĩnh vực, trích xuất dữ kiện đã có và lập bản đồ lỗ hổng theo 4 trụ cột phỏng vấn.
- **Đầu vào:** Mô tả vấn đề/ý tưởng ban đầu của người dùng, kèm tệp đính kèm, đường dẫn hoặc ngữ cảnh cuộc trò chuyện hiện có (nếu được nêu).
- **Đầu ra:** **Hồ Sơ Chẩn Đoán Ban Đầu** gồm `Ngôn ngữ làm việc`, `Nhóm lĩnh vực`, danh sách dữ kiện `[Đã có]`, trạng thái từng trụ cột (`CHƯA_RÕ` / `RÕ_MỘT_PHẦN` / `ĐÃ_ĐỦ_RÕ`) và danh sách lỗ hổng cần làm rõ.

## 1. Xác Định Ngôn Ngữ Làm Việc

1. Ghi nhận chính xác ngôn ngữ người dùng sử dụng khi trình bày vấn đề (mặc định tiếng Việt nếu người dùng nhập tiếng Việt hoặc pha trộn Việt–Anh).
2. Giữ nguyên thuật ngữ chuyên môn tiếng Anh khi đã quen dùng trong ngành, trừ khi người dùng yêu cầu dịch hoàn toàn hoặc xuất Brief bằng ngôn ngữ khác.

## 2. Đọc Trước Ngữ Cảnh Sẵn Có (Không Hỏi Lại Điều Đã Biết)

1. Nếu người dùng đính kèm tài liệu, dẫn link nội bộ trong workspace hoặc nêu ngữ cảnh ở các tin nhắn trước, đọc nhanh để trích xuất toàn bộ sự kiện có sẵn trước khi đánh giá lỗ hổng.
2. Tuyệt đối không đưa suy đoán của AI vào danh sách `[Đã có]`; mọi chi tiết chưa xuất hiện rõ ràng trong dữ liệu gốc đều xếp vào nhóm lỗ hổng cần hỏi.

## 3. Phân Loại Nhóm Lĩnh Vực Vấn Đề

Phân loại bài toán vào 1 nhóm chính (hoặc gắn nhãn `Hỗn hợp` nêu rõ 2 nhóm chi phối) để điều hướng bộ câu hỏi đào sâu phù hợp ở các bước sau:

1. **Lập trình & Phát triển phần mềm:** Tính năng mới, kiến trúc, refactor, tích hợp API, sửa lỗi phức tạp, công cụ developer.
2. **Nội dung, Marketing & Sáng tạo:** Bài viết, kịch bản, chiến dịch truyền thông, tài liệu thuyết trình, thiết kế thông điệp, nội dung đào tạo.
3. **Kế hoạch, Chiến lược & Kinh doanh:** Lộ trình sản phẩm, kế hoạch dự án, đề xuất giải pháp, phân tích bài toán vận hành/kinh doanh.
4. **Nghiên cứu, Phân tích & Học thuật:** Tổng hợp kiến thức, so sánh lựa chọn, phân tích dữ liệu, phản biện tài liệu, đề cương nghiên cứu.
5. **Quy trình, Tự động hóa & Vận hành:** SOP, workflow tự động, checklist chuẩn hóa, phối hợp nhiều bước/nhiều bên.

## 4. Đánh Giá Trạng Thái 4 Trụ Cột Phỏng Vấn

Đối chiếu dữ kiện `[Đã có]` với 4 trụ cột và gắn 1 trong 3 mức trạng thái cho từng trụ cột:
- `CHƯA_RÕ`: Thiếu hầu hết thông tin cốt lõi, bắt buộc phỏng vấn kỹ.
- `RÕ_MỘT_PHẦN`: Đã có ý sơ bộ nhưng còn mơ hồ, chứa tính từ định tính hoặc thiếu biên giới quan trọng.
- `ĐÃ_ĐỦ_RÕ`: Đã nêu đầy đủ, cụ thể, đo kiểm được và không có mâu thuẫn (cho phép xác nhận nhanh hoặc bỏ qua vòng hỏi sâu của trụ cột đó).

Bốn trụ cột bắt buộc đánh giá:
1. **Trụ cột 1 — Mục tiêu & Bối cảnh:** Vấn đề gốc, lý do thực hiện, đối tượng thụ hưởng, hiện trạng.
2. **Trụ cột 2 — Phạm vi & Đầu ra:** Hạng mục `In-Scope`, ranh giới loại trừ `Non-Goals`, đầu vào sẵn có, định dạng sản phẩm đầu ra.
3. **Trụ cột 3 — Ràng buộc & Tiêu chí hoàn thành:** Giới hạn cứng, chuẩn chất lượng, tiêu chí nghiệm thu đo kiểm được, ví dụ mẫu.
4. **Trụ cột 4 — Rủi ro, Trường hợp biên & Giả định:** Ngoại lệ, điểm dễ hiểu sai, quy tắc khi AI thiếu thông tin, giả định ngầm.

## 5. Định Dạng Đầu Ra Bắt Buộc

Tóm tắt cực gọn (tối đa `6–8` dòng) gửi cho người dùng trước khi mở câu hỏi Phần 1 để đồng bộ điểm xuất phát, đồng thời lưu cấu trúc **Hồ Sơ Chẩn Đoán Ban Đầu** truyền sang Bước 2:
- **Ngôn ngữ & Lĩnh vực:** `<ngôn ngữ>` | `<nhóm lĩnh vực>`
- **Đã nắm được (`[Đã có]`):** `1–3` ý ngắn gọn bám sát lời người dùng.
- **Lộ trình phỏng vấn sâu:** Hiển thị trạng thái 4 trụ cột và báo rõ bắt đầu từ Phần 1 (hoặc phần chưa rõ đầu tiên).
