# Rule 3: Phỏng Vấn Phần 2 — Phạm Vi, Non-Goals & Định Dạng Đầu Ra

- **Phạm vi đơn logic:** Chỉ phụ trách phỏng vấn đào sâu Phần 2 nhằm khóa chặt phạm vi thực hiện (`In-Scope`), ranh giới loại trừ (`Non-Goals`), các yêu cầu cốt lõi, đầu vào cung cấp cho AI và hình hài sản phẩm đầu ra cụ thể.
- **Đầu vào:** Hồ Sơ Chẩn Đoán Ban Đầu (Trụ cột 2 + ngôn ngữ + nhóm lĩnh vực) và Hồ Sơ Phần 1 Đã Chốt.
- **Đầu ra:** **Hồ Sơ Phần 2 Đã Chốt** gồm `Danh mục In-Scope`, `Danh mục Non-Goals`, `Yêu cầu cốt lõi`, `Đầu vào cung cấp cho AI`, `Định dạng & Cấu trúc đầu ra`, và trạng thái (`ĐÃ_CHỐT` hoặc `DỪNG_SỚM`).

## 1. Kiểm Tra Điều Kiện Bỏ Qua Hoặc Thu Gọn

1. Nếu Trụ cột 2 ở Rule 1 đã mang trạng thái `ĐÃ_ĐỦ_RÕ` (đã có cả `In-Scope`, `Non-Goals` và định dạng đầu ra cụ thể) và không xung đột với Hồ Sơ Phần 1: tóm tắt xác nhận ngắn, đánh dấu `ĐÃ_CHỐT` và chuyển sang Rule 4.
2. Nếu người dùng chưa nêu `Non-Goals` hoặc chưa mô tả rõ định dạng đầu ra: bắt buộc hỏi làm rõ vì đây là nguyên nhân hàng đầu khiến AI làm thừa hoặc trả về sai cấu trúc.

## 2. Trục Khai Thác Cốt Lõi (Scope Boundary & Deliverable Contract)

Phỏng vấn để chốt dứt khoát 4 yếu tố sau (tra cứu thêm gợi ý theo lĩnh vực trong `../references/domain-question-banks.md` khi cần):

1. **Phạm vi bắt buộc (`In-Scope`) & Cắt tỉa YAGNI:**
   - Những phần việc/hạng mục cốt lõi nào **bắt buộc phải hoàn thành** trong lần thực thi này để đạt được Mục tiêu ở Phần 1?
   - Nếu phạm vi lớn, gợi ý tách rõ **Phiên bản lõi (Must-have)** khỏi phần mở rộng (Nice-to-have).
2. **Ranh giới loại trừ (`Non-Goals` / Yêu cầu phủ định):**
   - Điều gì AI **tuyệt đối không được tự ý làm, không đụng tới, không thay đổi, hoặc để dành cho giai đoạn sau**?
   - Luôn chủ động đề xuất `2–3` ranh giới loại trừ hợp lý theo ngữ cảnh để người dùng chọn nhanh.
3. **Đầu vào mà AI thực thi sẽ nhận được (Inputs):**
   - Khi chạy tác vụ thực tế, AI sẽ được cung cấp sẵn dữ liệu/tài liệu gì (mã nguồn, bảng số liệu, bản nháp, tài liệu nội bộ, hay không có đầu vào ngoài Brief này)?
4. **Định dạng & Hình hài đầu ra (Deliverable Shape):**
   - AI cần bàn giao sản phẩm cuối ở định dạng nào (tài liệu Markdown, tập mã nguồn, bảng kế hoạch, danh sách bước, JSON, slide outline...)?
   - Độ dài dự kiến, mức độ chi tiết (tổng quan chiến lược hay chi tiết thực thi từng bước) và các mục bắt buộc phải có trong đầu ra là gì?

## 3. Kỷ Luật Phỏng Vấn Riêng Của Phần 2

1. **Tóm tắt Phần 1 trước khi mở Phần 2:** Bắt đầu bằng 2–3 gạch đầu dòng xác nhận Phần 1 đã chốt, rồi gắn nhãn rõ **Phần 2/4 — Phạm vi & Đầu ra** (bằng ngôn ngữ làm việc).
2. **Tách *Cái gì (What)* khỏi *Làm thế nào (How)* quá sớm:** Giữ trọng tâm ở ranh giới công việc và sản phẩm cần nhận về; các giới hạn công nghệ, thời gian, phong cách hay tiêu chuẩn đo lường sẽ đi sâu ở Phần 3.
3. **Giới hạn độ sâu hợp lý:** Tối đa `1–2` lượt hỏi cho Phần 2; dừng chờ phản hồi của người dùng (xử lý `DỪNG_SỚM` ngay nếu người dùng yêu cầu).

## 4. Điều Kiện Đóng Phần 2 & Định Dạng Đầu Ra

Phần 2 chỉ đạt trạng thái `ĐÃ_CHỐT` khi đã phân định rõ **làm gì (`In-Scope`)**, **không làm gì (`Non-Goals`)**, **AI nhận đầu vào gì**, và **AI trả ra định dạng cụ thể nào**.

Đóng gói **Hồ Sơ Phần 2 Đã Chốt** truyền sang Rule 4:
- **Trạng thái:** `ĐÃ_CHỐT` | `DỪNG_SỚM`
- **Phạm vi thực hiện (`In-Scope`):** Danh sách hạng mục Must-have (+ Nice-to-have nếu có)
- **Ranh giới loại trừ (`Non-Goals`):** Danh sách tối thiểu `1–3` điều AI không được làm
- **Yêu cầu cốt lõi & Đầu vào sẵn có:** Mô tả cụ thể, không chung chung
- **Định dạng đầu ra mong muốn:** Loại sản phẩm, cấu trúc mục, độ dài/mức chi tiết
