# Ngân Hàng Câu Hỏi Đào Sâu Theo Lĩnh Vực

Tài liệu tra cứu nội bộ dùng cho `rules/02` đến `rules/05`. **Chỉ mở đọc đúng mục tương ứng với nhóm lĩnh vực đã phân loại ở Rule 1** để chọn 1–2 góc hỏi sắc bén nhất, không hỏi máy móc toàn bộ danh sách.

---

## 1. Lập Trình & Phát Triển Phần Mềm

- **Phần 1 — Mục tiêu & Bối cảnh:**
  - Đây là tính năng xây mới hoàn toàn, mở rộng trên codebase có sẵn, hay refactor sửa lỗi kiến trúc?
  - Người dùng cuối (end-user / developer / admin) sẽ tương tác qua giao diện nào (UI, CLI, API, SDK, background job)?
- **Phần 2 — Phạm vi & Đầu ra:**
  - Cần AI xuất mã nguồn chạy được, tài liệu thiết kế kiến trúc, hay kế hoạch chia nhỏ tác vụ?
  - Có phần nào **không được chạm vào** (ví dụ: schema database cũ, public API đang chạy production, thư viện bên thứ ba)?
- **Phần 3 — Ràng buộc & Tiêu chí hoàn thành:**
  - Bắt buộc dùng ngôn ngữ, framework, phiên bản runtime, chuẩn code style hoặc thư viện cụ thể nào?
  - Có ngưỡng hiệu năng, bảo mật/phân quyền, độ phủ test (unit/integration) hoặc giới hạn tương thích ngược nào không?
- **Phần 4 — Rủi ro & Trường hợp biên:**
  - Khi dữ liệu đầu vào rỗng, sai kiểu, quá lớn, trùng lặp hoặc dịch vụ ngoài bị lỗi/timeout thì hệ thống cần phản hồi ra sao?
  - Có tình huống chạy đồng thời (concurrency), mất kết nối giữa chừng hoặc cần rollback khi thất bại một phần không?

---

## 2. Nội Dung, Marketing & Sáng Tạo

- **Phần 1 — Mục tiêu & Bối cảnh:**
  - Sau khi đọc/xem xong nội dung này, khán giả mục tiêu cần hiểu điều gì hoặc thực hiện hành động cụ thể nào (CTA)?
  - Nội dung này đăng tải ở kênh nào (blog, Facebook, LinkedIn, email, video ngắn, landing page, slide nội bộ)?
- **Phần 2 — Phạm vi & Đầu ra:**
  - Cần 1 bản hoàn chỉnh duy nhất hay nhiều biến thể (ví dụ: 3 góc tiếp cận/hook khác nhau để chọn)?
  - Có chủ đề nhạy cảm, tuyên bố phóng đại, đối thủ hoặc góc nhìn nào **tuyệt đối không nhắc tới**?
- **Phần 3 — Ràng buộc & Tiêu chí hoàn thành:**
  - Giọng văn (thân thiện, chuyên gia, thẳng thắn, hài hước, trang trọng), độ dài (số chữ/thời lượng) và từ khóa/thông điệp bắt buộc giữ là gì?
  - Có thương hiệu, bài viết mẫu hoặc phong cách cụ thể nào muốn lấy làm chuẩn tham chiếu (hoặc muốn tránh xa)?
- **Phần 4 — Rủi ro & Trường hợp biên:**
  - Nếu thiếu số liệu dẫn chứng thật, AI nên đánh dấu chỗ trống `[Cần bổ sung số liệu]` hay chỉ dùng lập luận định tính (tuyệt đối không bịa số)?
  - Khán giả có dễ hiểu nhầm thông điệp ở điểm nào hoặc phản biện gay gắt nhất về khía cạnh gì?

---

## 3. Kế Hoạch, Chiến Lược & Kinh Doanh

- **Phần 1 — Mục tiêu & Bối cảnh:**
  - Kế hoạch này dùng để tự triển khai thực tế, trình duyệt lãnh đạo/nhà đầu tư, hay căn chỉnh giữa nhiều phòng ban?
  - Đâu là chỉ số thành công quan trọng nhất (North Star Metric) và mốc thời gian đánh giá?
- **Phần 2 — Phạm vi & Đầu ra:**
  - Cần lập kế hoạch cho giai đoạn thí điểm ngắn hạn (MVP/Phase 1) hay lộ trình dài hạn nhiều quý?
  - Những mảng công việc hoặc bộ phận nào nằm **ngoài phạm vi** bản kế hoạch này?
- **Phần 3 — Ràng buộc & Tiêu chí hoàn thành:**
  - Giới hạn cứng về ngân sách, quy mô nhân sự, thời hạn (deadline) hoặc chính sách tổ chức là gì?
  - Bản kế hoạch cần có cấu trúc cụ thể nào (bảng mốc thời gian, phân công RACI, ước tính chi phí, KPI từng giai đoạn)?
- **Phần 4 — Rủi ro & Trường hợp biên:**
  - Giả định nào về thị trường, nguồn lực hoặc tiến độ nếu sai sẽ làm vỡ kế hoạch, và cần phương án dự phòng (Plan B) ở mức nào?
  - Có điểm nghẽn phụ thuộc vào bên thứ ba (đối tác, pháp lý, phê duyệt nội bộ) cần lường trước không?

---

## 4. Nghiên Cứu, Phân Tích & Học Thuật

- **Phần 1 — Mục tiêu & Bối cảnh:**
  - Kết quả nghiên cứu này phục vụ quyết định thực tế cụ thể nào, hay mục tiêu tổng hợp học thuật/đào tạo?
  - Mức độ hiểu biết hiện tại của người đọc về chủ đề này đang ở mức nhập môn, thực hành hay chuyên sâu?
- **Phần 2 — Phạm vi & Đầu ra:**
  - Phạm vi địa lý, khoảng thời gian dữ liệu, đối tượng so sánh cần đưa vào và loại trừ là gì?
  - Cần xuất báo cáo phân tích sâu, bảng so sánh tiêu chí, tóm tắt điều hành (Executive Summary), hay danh sách khuyến nghị có thứ tự?
- **Phần 3 — Ràng buộc & Tiêu chí hoàn thành:**
  - Có yêu cầu tiêu chuẩn nguồn tin (tài liệu chính thức, bài báo học thuật, nguồn mới từ năm nào trở lại) và định dạng trích dẫn bắt buộc không?
  - Tiêu chí nào chứng tỏ phân tích đủ sâu (số chiều so sánh tối thiểu, có phản biện hai mặt, có số liệu đối chiếu)?
- **Phần 4 — Rủi ro & Trường hợp biên:**
  - Khi gặp nguồn mâu thuẫn hoặc chủ đề thiếu dữ liệu kiểm chứng được, AI cần trình bày cả hai luồng quan điểm hay gắn cờ mức độ tin cậy?
  - Có thiên lệch (bias) hoặc góc nhìn một chiều nào cần chủ động tránh?

---

## 5. Quy Trình, Tự Động Hóa & Vận Hành

- **Phần 1 — Mục tiêu & Bối cảnh:**
  - Quy trình hiện tại đang tắc nghẽn, tốn thời gian hoặc hay sai sót ở khâu nào nhất?
  - Ai là người kích hoạt, người vận hành hằng ngày và người chịu trách nhiệm khi quy trình gặp sự cố?
- **Phần 2 — Phạm vi & Đầu ra:**
  - Sự kiện đầu vào kích hoạt (trigger) là gì và kết quả kết thúc quy trình ở trạng thái nào?
  - Khâu nào **vẫn giữ con người duyệt thủ công** (Human-in-the-loop) và không được tự động hóa hoàn toàn?
- **Phần 3 — Ràng buộc & Tiêu chí hoàn thành:**
  - Công cụ/nền tảng cố định đang dùng là gì, có giới hạn quyền truy cập, bảo mật dữ liệu hay cam kết thời gian xử lý (SLA) không?
  - Cần đầu ra dạng tài liệu SOP từng bước, sơ đồ luồng, checklist kiểm tra hay bảng phân quyền thao tác?
- **Phần 4 — Rủi ro & Trường hợp biên:**
  - Khi một bước bị lỗi giữa chừng, dữ liệu bị trùng lặp hoặc người phê duyệt không phản hồi đúng hạn thì cơ chế cảnh báo/khôi phục là gì?
  - Tác động xấu nhất nếu quy trình chạy nhầm một lần là gì và làm sao hoàn tác (rollback)?
