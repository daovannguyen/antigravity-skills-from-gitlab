# Rule 1: Hỏi Làm Rõ Khi Chưa Hiểu Hoặc Còn Mơ Hồ

- **Phạm vi đơn logic:** Chỉ phụ trách phát hiện các điểm chưa hiểu, còn mơ hồ hoặc thiếu thông tin quan trọng và đặt câu hỏi làm rõ có cấu trúc cho người dùng thay vì tự suy đoán.
- **Đầu vào:** Yêu cầu gốc của người dùng hoặc bất kỳ điểm chưa rõ / xung đột nào phát sinh ở bất kỳ bước nào trong quy trình.
- **Đầu ra:** Bản xác nhận yêu cầu rõ ràng (hoặc các quyết định đã được người dùng trả lời dứt khoát) làm đầu vào sạch cho bước tiếp theo.

## 1. Khi Nào Bắt Buộc Phải Hỏi (Tuyệt Đối Không Tự Đoán)

Phải dừng lại đặt câu hỏi làm rõ ngay khi gặp một trong các dấu hiệu sau:
1. **Thiếu mục tiêu hoặc phạm vi cốt lõi:** Chưa rõ skill cần giải quyết bài toán cụ thể nào, áp dụng cho công nghệ/quy trình gì, hoặc đầu ra mong đợi ra sao.
2. **Có từ 2 hướng thiết kế khác biệt đáng kể:** Nếu tự chọn sai hướng sẽ phải sửa lại nhiều (ví dụ: phạm vi workspace hay toàn máy, cách chia nhỏ, mức độ tự động hóa, ngôn ngữ đầu ra).
3. **Ngữ cảnh hoặc yêu cầu mâu thuẫn:** Yêu cầu mới xung đột với file hiện có trong workspace hoặc với quy định người dùng vừa nêu trước đó.
4. **Thuật ngữ hoặc ý định nhiều cách hiểu:** Một từ khóa/cụm từ có thể hiểu theo nhiều nghĩa khác nhau làm thay đổi trực tiếp hành vi của skill.

## 2. Khi Nào Không Nên Hỏi Lan Man

- **Đọc trước khi hỏi:** Nếu thông tin đã có sẵn trong file hoặc cấu trúc workspace, tự đọc kiểm tra trước thay vì hỏi người dùng.
- **Không hỏi chi tiết vụn vặt dễ đảo ngược:** Với các lựa chọn kỹ thuật nhỏ mang tính hiển nhiên, chỉ cần chọn phương án hợp lý nhất và ghi chú ngắn để người dùng thấy ở bước preview.

## 3. Cách Đặt Câu Hỏi Hiệu Quả

1. **Gom câu hỏi trong 1 lượt:** Không hỏi lắt nhắt từng câu rời rạc; gom tối đa `2–4` câu hỏi quan trọng nhất vào cùng một lượt.
2. **Chọn đúng hình thức hỏi:**
   - Với câu hỏi có các phương án rõ ràng: ưu tiên dùng công cụ `ask_question` dạng chọn nhanh và đặt phương án đề xuất ở vị trí đầu tiên kèm nhãn `(Recommended)`.
   - Với câu hỏi Có/Không đơn giản hoặc câu hỏi mở ngắn: hỏi trực tiếp bằng văn bản ngắn gọn, đánh số rõ ràng.
3. **Nêu ngắn gọn lý do cần chốt:** Mỗi câu hỏi kèm 1 ý ngắn cho biết câu trả lời ảnh hưởng gì đến kết quả, và kèm phương án mặc định gợi ý nếu phù hợp.
4. **Chờ phản hồi trước khi đi tiếp:** Khi đã đặt câu hỏi làm rõ cho điểm quyết định, **dừng lại chờ người dùng trả lời**, không tự chạy tiếp bằng giả định.

## 4. Định Dạng Đầu Ra Bắt Buộc

- **Trường hợp yêu cầu đã đủ rõ (không còn điểm mơ hồ):** Ghi nhận ngắn gọn mục tiêu đã hiểu rõ và chuyển sang bước kế tiếp.
- **Trường hợp đã hỏi và nhận phản hồi:** Tóm tắt ngắn các điểm người dùng vừa chốt thành danh sách **Yêu cầu đã xác nhận** để truyền sang bước tiếp theo.
