# AI-Ready Brief: <Tên Ngắn Gọn Của Vấn Đề>

> **Hướng dẫn cho Rule 7 (xóa dòng blockquote này khi xuất Artifact thật):** Dịch toàn bộ tiêu đề và nhãn mục sang đúng ngôn ngữ làm việc đã xác nhận ở Rule 1. Thay thế mọi phần trong ngoặc nhọn `<...>` bằng dữ liệu thực đã chốt; gắn thẻ `[Đã xác nhận]` hoặc `[Giả định]` rõ ràng; không để lại chỗ trống chưa điền.

| Thuộc tính | Giá trị |
| :--- | :--- |
| **Lĩnh vực** | `<Nhóm lĩnh vực chính>` |
| **Ngôn ngữ thực thi** | `<Ngôn ngữ làm việc>` |
| **Ngày lập** | `<YYYY-MM-DD>` |
| **Mức độ hoàn thiện** | `<Đầy đủ 4 phần / Có mục giả định do dừng sớm>` |

---

## 1. Tóm Tắt Vấn Đề & Bối Cảnh (SCQA)

- **Hiện trạng (Situation):** `<Bối cảnh xuất phát đang tồn tại>`
- **Vấn đề / Nút thắt (Complication):** `<Vấn đề gốc đã tách khỏi triệu chứng và lý do cần xử lý ngay>`
- **Câu hỏi trọng tâm (Core Question):** `<Câu hỏi cốt lõi mà AI thực thi cần giải quyết>`

## 2. Mục Tiêu Cốt Lõi & Đối Tượng Thụ Hưởng

- **Mục tiêu ưu tiên số 1:** `<Kết quả đích quan trọng nhất cần đạt được>`
- **Mục tiêu phụ (nếu có):** `<Mục tiêu bổ trợ hoặc "Không có">`
- **Chủ sở hữu & Người phê duyệt:** `<Vai trò người kiểm duyệt kết quả>`
- **Đối tượng thụ hưởng / Sử dụng cuối:** `<Ai đọc/dùng kết quả, trình độ, kỳ vọng cốt lõi>`

## 3. Phạm Vi Thực Hiện (`In-Scope`) & Ranh Giới Loại Trừ (`Non-Goals`)

### Trong phạm vi (`In-Scope`)
- **Bắt buộc (`Must-have`):**
  - `<Hạng mục 1>`
  - `<Hạng mục 2>`
- **Mở rộng nếu phù hợp (`Nice-to-have`, nếu có):**
  - `<Hạng mục mở rộng hoặc "Không có">`

### Ngoài phạm vi & Điều AI KHÔNG được làm (`Non-Goals`)
- `<Ranh giới loại trừ 1 — điều AI tuyệt đối không tự ý làm hoặc thay đổi>`
- `<Ranh giới loại trừ 2>`

## 4. Yêu Cầu Chi Tiết, Đầu Vào & Định Dạng Đầu Ra

- **Yêu cầu cốt lõi:**
  1. `<Yêu cầu cụ thể 1, không chứa tính từ mơ hồ>`
  2. `<Yêu cầu cụ thể 2>`
- **Dữ liệu / Tài liệu đầu vào cung cấp cho AI:** `<Liệt kê nguồn/tệp/dữ liệu AI sẽ nhận, hoặc nêu rõ AI chỉ làm việc dựa trên Brief này>`
- **Định dạng & Cấu trúc đầu ra mong muốn:**
  - **Loại sản phẩm:** `<Code / Tài liệu Markdown / Kế hoạch / Kịch bản / JSON / ...>`
  - **Cấu trúc mục bắt buộc:** `<Danh sách phần hoặc lược đồ đầu ra>`
  - **Độ dài & Mức chi tiết:** `<Giới hạn độ dài hoặc độ sâu cụ thể>`

## 5. Ràng Buộc Cứng & Nguyên Tắc Đánh Đổi

- **Ràng buộc bất khả xâm phạm (Constraints):**
  - `<Ràng buộc về công nghệ, thời gian, ngân sách, bảo mật, bản quyền hoặc phong cách>`
- **Nguyên tắc ưu tiên khi đánh đổi (Trade-offs):**
  - `<Ưu tiên A hơn B khi xảy ra xung đột>`

## 6. Tiêu Chí Hoàn Thành Kiểm Chứng Được (`Acceptance Criteria`)

Kết quả của AI chỉ được coi là hoàn thành khi thỏa mãn toàn bộ các tiêu chí đo kiểm sau:
- [ ] `<Tiêu chí 1 có thể chấm Đạt / Không đạt khách quan>`
- [ ] `<Tiêu chí 2 có thể chấm Đạt / Không đạt khách quan>`
- [ ] `<Tiêu chí 3 có thể chấm Đạt / Không đạt khách quan>`

## 7. Ví Dụ Mẫu & Phản Ví Dụ

- **Mẫu chuẩn mong muốn (Positive Reference):** `<Mô tả hoặc trích dẫn mẫu đúng kỳ vọng, hoặc "Không có mẫu tham chiếu bắt buộc">`
- **Mẫu cần tránh (Negative Reference):** `<Kiểu đầu ra, giọng văn hoặc lỗi cần tránh tuyệt đối>`

## 8. Rủi Ro, Trường Hợp Biên & Bảng Phân Tách Giả Định

### Rủi ro & Trường hợp biên (Edge Cases)
| Tình huống / Rủi ro | Cách AI thực thi bắt buộc phải xử lý |
| :--- | :--- |
| `<Rủi ro hoặc trường hợp biên 1>` | `<Hành vi phòng tránh hoặc phương án xử lý cụ thể>` |
| `<Rủi ro hoặc trường hợp biên 2>` | `<Hành vi phòng tránh hoặc phương án xử lý cụ thể>` |

### Quy tắc ứng xử khi AI thiếu thông tin
- `<Nguyên tắc dứt khoát đã chốt: dừng hỏi / báo rõ thiếu dữ liệu không tự bịa / chọn phương án an toàn kèm ghi chú>`

### Bảng phân tách Sự thật & Giả định
| Trạng thái | Nội dung | Ghi chú / Rủi ro nếu thay đổi |
| :--- | :--- | :--- |
| `[Đã xác nhận]` | `<Quyết định cốt lõi đã được người dùng chốt>` | `<Nguồn xác nhận từ Phần 1–4>` |
| `[Giả định]` | `<Giả định mặc định nếu có, hoặc ghi "Không có giả định chưa xác nhận">` | `<Ảnh hưởng cần lưu ý khi thực thi>` |

---

## 9. Khối Prompt Sẵn Sàng Cho AI Thực Thi (`AI Execution Prompt`)

> Sao chép nguyên khối bên dưới hoặc đính kèm toàn bộ tài liệu này để giao trực tiếp cho AI thực hiện.

```xml
<role>
<Vai trò chuyên gia phù hợp nhất với nhóm lĩnh vực và đối tượng thụ hưởng>
</role>

<context>
<Tóm tắt súc tích hiện trạng, vấn đề gốc và đối tượng sử dụng cuối>
</context>

<objective>
<Mục tiêu ưu tiên số 1 và kết quả cụ thể cần đạt được>
</objective>

<requirements>
1. <Yêu cầu cốt lõi 1>
2. <Yêu cầu cốt lõi 2>
</requirements>

<non_goals>
- <Điều tuyệt đối không được làm 1>
- <Điều tuyệt đối không được làm 2>
</non_goals>

<constraints>
- <Ràng buộc cứng 1>
- <Nguyên tắc đánh đổi ưu tiên>
</constraints>

<output_format>
<Loại đầu ra, cấu trúc bắt buộc, độ dài và ngôn ngữ thực thi>
</output_format>

<acceptance_criteria>
- <Tiêu chí kiểm chứng 1>
- <Tiêu chí kiểm chứng 2>
- <Tiêu chí kiểm chứng 3>
</acceptance_criteria>

<uncertainty_rule>
<Quy tắc xử lý khi thiếu dữ liệu hoặc gặp trường hợp biên; tuyệt đối không tự bịa thông tin chưa được cung cấp>
</uncertainty_rule>
```
