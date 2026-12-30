# Rule 4: Phỏng Vấn Phần 3 — Ràng Buộc Cứng & Tiêu Chí Hoàn Thành

- **Phạm vi đơn logic:** Chỉ phụ trách phỏng vấn đào sâu Phần 3 nhằm chốt các ràng buộc cứng, quy tắc ưu tiên đánh đổi, tiêu chí hoàn thành kiểm chứng được (Acceptance Criteria) và ví dụ mẫu hoặc phản ví dụ.
- **Đầu vào:** Hồ Sơ Chẩn Đoán Ban Đầu (Trụ cột 3 + ngôn ngữ + nhóm lĩnh vực) cùng Hồ Sơ Phần 1 và Hồ Sơ Phần 2 Đã Chốt.
- **Đầu ra:** **Hồ Sơ Phần 3 Đã Chốt** gồm `Ràng buộc cứng`, `Quy tắc đánh đổi (Trade-offs)`, `Tiêu chí hoàn thành đo kiểm được`, `Ví dụ mẫu / Phản ví dụ` (nếu có), và trạng thái (`ĐÃ_CHỐT` hoặc `DỪNG_SỚM`).

## 1. Kiểm Tra Điều Kiện Bỏ Qua Hoặc Thu Gọn

1. Nếu Trụ cột 3 ở Rule 1 đã mang trạng thái `ĐÃ_ĐỦ_RÕ` (đủ ràng buộc cứng và có ít nhất 3 tiêu chí nghiệm thu kiểm chứng được không chứa tính từ mơ hồ): tóm tắt xác nhận ngắn, đánh dấu `ĐÃ_CHỐT` và chuyển sang Rule 5.
2. Nếu các phần trước có chứa tính từ định tính như *"nhanh"*, *"đẹp"*, *"ngắn gọn"*, *"chuyên nghiệp"*, *"tối ưu"*, *"chuẩn"*: bắt buộc đưa vào Phần 3 để chuyển hóa thành tiêu chí quan sát/đo lường được.

## 2. Trục Khai Thác Cốt Lõi (Hard Constraints & Testable DoD)

Phỏng vấn để chốt dứt khoát 4 nhóm tiêu chuẩn sau (tra cứu thêm theo lĩnh vực tại `../references/domain-question-banks.md` khi cần):

1. **Ràng buộc bất khả xâm phạm (Hard Constraints):**
   - Giới hạn về công nghệ/công cụ, ngân sách, thời gian, tài nguyên, quyền riêng tư/bảo mật, tuân thủ pháp lý/bản quyền, hoặc giọng văn/chuẩn thương hiệu bắt buộc phải theo.
2. **Tiêu chí hoàn thành kiểm chứng được (Testable Acceptance Criteria):**
   - Chuyển mọi kỳ vọng mơ hồ thành câu khẳng định có thể chấm **Đạt / Không đạt** (ví dụ: thay vì *"bài viết ngắn gọn dễ hiểu"* → *"dưới 800 từ, mỗi đoạn tối đa 4 câu, có tối thiểu 2 ví dụ thực tế"*).
   - Chủ động đề xuất sẵn `3–5` tiêu chí nghiệm thu cụ thể bám sát Hồ Sơ Phần 1–2 để người dùng chọn, sửa hoặc bổ sung thay vì hỏi trống rỗng.
3. **Nguyên tắc đánh đổi (Priority Trade-offs):**
   - Khi buộc phải cân bằng giữa hai cực (ví dụ: tốc độ vs. độ kỹ lưỡng, sáng tạo vs. tuân thủ khuôn mẫu, chi tiết vs. súc tích), AI phải ưu tiên yếu tố nào trước?
4. **Ví dụ mẫu & Phản ví dụ (Positive / Negative Examples):**
   - Người dùng có mẫu tham chiếu nào thể hiện đúng chất lượng mong muốn, hoặc kiểu kết quả/cách diễn đạt nào muốn AI tránh tuyệt đối không?

## 3. Kỷ Luật Phỏng Vấn Riêng Của Phần 3

1. **Tóm tắt Phần 2 trước khi mở Phần 3:** Mở đầu bằng 2–3 gạch đầu dòng xác nhận Phần 2 đã chốt, sau đó gắn nhãn rõ **Phần 3/4 — Ràng buộc & Tiêu chí hoàn thành** (bằng ngôn ngữ làm việc).
2. **Không nhồi nhét tiêu chuẩn không liên quan:** Chỉ hỏi các ràng buộc có khả năng làm thay đổi trực tiếp cách AI thực hiện tác vụ; bỏ qua các ràng buộc không áp dụng cho lĩnh vực hiện tại.
3. **Giới hạn độ sâu hợp lý:** Tối đa `1–2` lượt hỏi cho Phần 3; dừng chờ người dùng phản hồi (xử lý `DỪNG_SỚM` ngay nếu người dùng yêu cầu).

## 4. Điều Kiện Đóng Phần 3 & Định Dạng Đầu Ra

Phần 3 chỉ đạt trạng thái `ĐÃ_CHỐT` khi có **ràng buộc cứng rõ ràng** (hoặc xác nhận không có ràng buộc đặc biệt) và tối thiểu **3 tiêu chí hoàn thành kiểm chứng được** không chứa từ ngữ định tính mơ hồ.

Đóng gói **Hồ Sơ Phần 3 Đã Chốt** truyền sang Rule 5:
- **Trạng thái:** `ĐÃ_CHỐT` | `DỪNG_SỚM`
- **Ràng buộc cứng:** Danh sách giới hạn bắt buộc (kỹ thuật, thời gian, ngân sách, phong cách, bảo mật...)
- **Nguyên tắc đánh đổi:** Thứ tự ưu tiên khi có xung đột giữa các tiêu chuẩn
- **Tiêu chí hoàn thành (`Acceptance Criteria`):** Danh sách dạng checklist chấm được `Đạt / Không đạt`
- **Ví dụ mẫu / Phản ví dụ:** Tham chiếu tích cực và mẫu cần tránh (nếu có)
