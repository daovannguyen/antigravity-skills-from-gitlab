# Rule 5: Phỏng Vấn Phần 4 — Rủi Ro, Trường Hợp Biên & Giả Định

- **Phạm vi đơn logic:** Chỉ phụ trách phỏng vấn đào sâu Phần 4 nhằm phát hiện rủi ro thực thi, trường hợp biên (edge cases), quy tắc ứng xử khi AI thiếu dữ liệu và phân tách tường minh `[Đã xác nhận]` với `[Giả định]`.
- **Đầu vào:** Hồ Sơ Chẩn Đoán Ban Đầu (Trụ cột 4 + ngôn ngữ + nhóm lĩnh vực) cùng Bộ Hồ Sơ Phần 1, Phần 2 và Phần 3 Đã Chốt.
- **Đầu ra:** **Hồ Sơ Phần 4 Đã Chốt** gồm `Rủi ro & Cách phòng tránh`, `Trường hợp biên & Ngoại lệ`, `Quy tắc xử lý khi thiếu dữ liệu`, `Bảng phân tách [Đã xác nhận] vs. [Giả định]`, và trạng thái (`ĐÃ_CHỐT` hoặc `DỪNG_SỚM`).

## 1. Kiểm Tra Điều Kiện Bỏ Qua Hoặc Thu Gọn

1. Nếu Trụ cột 4 ở Rule 1 đã `ĐÃ_ĐỦ_RÕ` và không phát hiện giả định ngầm hay trường hợp biên mới nào phát sinh từ Phần 1–3: tóm tắt xác nhận ngắn, đánh dấu `ĐÃ_CHỐT` và chuyển sang Rule 6.
2. Trong đa số trường hợp, các lựa chọn ở Phần 1–3 sẽ tạo ra những rủi ro hoặc giả định ngầm mới; luôn rà soát lại toàn bộ Phần 1–3 để đặt câu hỏi Phần 4 sát thực tế nhất.

## 2. Trục Khai Thác Cốt Lõi (Failure Modes, Edge Cases & Assumptions)

Phỏng vấn để bịt kín 4 lỗ hổng thường khiến AI thực thi thất bại (tham khảo thêm mẫu tình huống biên theo lĩnh vực tại `../references/domain-question-banks.md`):

1. **Bẫy hiểu nhầm & Rủi ro chất lượng (Misinterpretation & Failure Modes):**
   - Trong bài toán này, lỗi sai nào sẽ gây hậu quả nặng nhất hoặc khiến người dùng phải làm lại từ đầu nếu AI hiểu lệch?
   - Có thuật ngữ đa nghĩa, bối cảnh đặc thù hay quy ước nội bộ nào cần định nghĩa cứng cho AI không?
2. **Trường hợp biên & Ngoại lệ (Edge Cases):**
   - Chủ động chỉ ra `2–3` trường hợp biên thực tế nhất (ví dụ: dữ liệu đầu vào rỗng/thiếu/mâu thuẫn, quy mô vượt ngưỡng, đối tượng ngoài nhóm chính, lỗi phụ thuộc bên ngoài) và hỏi cách xử lý mong muốn.
3. **Quy tắc ứng xử khi AI thiếu thông tin (Uncertainty Protocol):**
   - Trong lúc thực thi thực tế, nếu AI gặp một chi tiết chưa được quy định rõ trong Brief, AI nên:
     - **Dừng lại hỏi người dùng** trước khi đi tiếp;
     - **Báo rõ thiếu dữ liệu** và không tự bịa; hay
     - **Chọn phương án mặc định an toàn nhất** và ghi chú nổi bật phần đã tự chọn?
4. **Công khai & Chốt Giả định ngầm (Tacit Assumptions):**
   - Liệt kê ngắn mọi giả định ẩn chưa được người dùng nói thẳng ở Phần 1–3 để người dùng quyết định: xác nhận thành sự thật (`[Đã xác nhận]`), sửa lại, hoặc cho phép giữ làm `[Giả định]` có kiểm soát.

## 3. Kỷ Luật Phỏng Vấn Riêng Của Phần 4

1. **Tóm tắt Phần 3 trước khi mở Phần 4:** Mở đầu bằng 2–3 gạch đầu dòng xác nhận Phần 3 đã chốt, sau đó gắn nhãn rõ **Phần 4/4 — Rủi ro, Trường hợp biên & Giả định** (bằng ngôn ngữ làm việc).
2. **Hỏi thực tế, không vẽ chuyện xa vời:** Chỉ nêu các rủi ro và ngoại lệ có xác suất xảy ra cao hoặc tác động lớn với đúng bài toán hiện tại.
3. **Giới hạn độ sâu hợp lý:** Tối đa `1` lượt hỏi chốt gọn (chỉ mở lượt 2 nếu phát hiện rủi ro nghiêm trọng làm thay đổi phạm vi); dừng chờ người dùng phản hồi.

## 4. Điều Kiện Đóng Phần 4 & Định Dạng Đầu Ra

Phần 4 đạt trạng thái `ĐÃ_CHỐT` khi đã có quy tắc xử lý khi thiếu dữ liệu, các trường hợp biên trọng yếu và phân tách minh bạch `[Đã xác nhận]` với `[Giả định]`.

Đóng gói **Hồ Sơ Phần 4 Đã Chốt** để bàn giao cùng Hồ Sơ Phần 1–3 sang Rule 6:
- **Trạng thái:** `ĐÃ_CHỐT` | `DỪNG_SỚM`
- **Rủi ro trọng yếu & Cách phòng tránh:** Danh sách cặp `Rủi ro → Biện pháp`
- **Trường hợp biên & Ngoại lệ:** Danh sách cặp `Tình huống → Hành vi mong muốn`
- **Quy tắc khi AI thiếu thông tin:** 1 nguyên tắc hành động dứt khoát
- **Phân tách dữ liệu:** Danh sách điểm `[Đã xác nhận]` và danh sách `[Giả định]` (kèm ảnh hưởng nếu giả định sai)
