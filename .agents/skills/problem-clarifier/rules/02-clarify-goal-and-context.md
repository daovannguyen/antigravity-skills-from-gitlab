# Rule 2: Phỏng Vấn Phần 1 — Mục Tiêu, Vấn Đề Gốc & Bối Cảnh

- **Phạm vi đơn logic:** Chỉ phụ trách phỏng vấn đào sâu Phần 1 nhằm tách vấn đề gốc khỏi triệu chứng bề mặt và làm rõ mục tiêu, bối cảnh hiện tại cùng đối tượng thụ hưởng.
- **Đầu vào:** Hồ Sơ Chẩn Đoán Ban Đầu từ Rule 1 (ngôn ngữ làm việc, nhóm lĩnh vực, dữ kiện `[Đã có]` và trạng thái/lỗ hổng của Trụ cột 1).
- **Đầu ra:** **Hồ Sơ Phần 1 Đã Chốt** gồm `Vấn đề gốc`, `Khung bối cảnh SCQA`, `Mục tiêu cốt lõi`, `Chủ sở hữu & Đối tượng thụ hưởng`, và trạng thái (`ĐÃ_CHỐT` hoặc `DỪNG_SỚM`).

## 1. Kiểm Tra Điều Kiện Bỏ Qua Hoặc Thu Gọn

1. Nếu Trụ cột 1 ở Rule 1 đã mang trạng thái `ĐÃ_ĐỦ_RÕ`: chỉ nêu lại bản tóm tắt 2–3 dòng cho Phần 1, đánh dấu `ĐÃ_CHỐT` và chuyển thẳng sang Rule 3.
2. Nếu Trụ cột 1 là `RÕ_MỘT_PHẦN`: chỉ hỏi đúng những mảnh ghép còn thiếu, tuyệt đối không hỏi lại dữ kiện đã nằm trong `[Đã có]`.

## 2. Trục Khai Thác Cốt Lõi (Khung TOSCA & SCQA)

Phỏng vấn để làm sáng tỏ đầy đủ 4 chiều nền tảng sau (tham khảo thêm câu hỏi mẫu theo lĩnh vực tại `../references/domain-question-banks.md` khi cần):

1. **Triệu chứng vs. Vấn đề gốc (Trouble → Root Problem):**
   - Người dùng thường mô tả triệu chứng hoặc nhảy ngay sang giải pháp dự kiến (*"tạo giúp mình công cụ X"*).
   - Đào sâu để làm rõ nỗi đau/nút thắt thực sự phía sau là gì và điều gì khiến vấn đề này cần giải quyết ngay lúc này (*Complication*).
2. **Mục tiêu cốt lõi & Giá trị mong đợi (Success Intent):**
   - Nếu AI thực hiện thành công xuất sắc, kết quả này sẽ được dùng để làm gì tiếp theo và tạo ra thay đổi cụ thể nào?
3. **Chủ sở hữu & Đối tượng thụ hưởng (Owner & Actors):**
   - Ai là người duyệt kết quả cuối cùng, và ai là người trực tiếp sử dụng/đọc/vận hành đầu ra của AI?
   - Trình độ chuyên môn, ngữ cảnh sử dụng và mối quan tâm lớn nhất của đối tượng đó là gì?
4. **Hiện trạng & Điểm xuất phát (Situation):**
   - Đang có sẵn bối cảnh, tài nguyên, hệ thống, sản phẩm hay nỗ lực thử nghiệm nào trước đó mà AI cần biết để không làm lệch hướng?

## 3. Kỷ Luật Phỏng Vấn Riêng Của Phần 1

1. **Gắn nhãn rõ tiến độ:** Mở đầu lượt hỏi bằng tiêu đề rõ ràng kiểu **Phần 1/4 — Mục tiêu & Bối cảnh** (bằng ngôn ngữ làm việc).
2. **Phản biện xây dựng khi mục tiêu quá rộng:** Nếu người dùng đặt mục tiêu mơ hồ hoặc ôm đồm nhiều mục tiêu mâu thuẫn, chỉ rõ sự đánh đổi và đề xuất chọn **1 mục tiêu ưu tiên số 1** để AI tập trung.
3. **Giới hạn độ sâu hợp lý:** Tối đa `1–2` lượt hỏi cho Phần 1; chỉ hỏi lượt 2 khi câu trả lời lượt 1 lộ ra vấn đề gốc khác hẳn giả thuyết ban đầu hoặc mâu thuẫn nghiêm trọng.
4. **Dừng chờ phản hồi:** Sau khi đặt câu hỏi Phần 1, dừng lại chờ người dùng trả lời (nếu người dùng yêu cầu dừng sớm, lập tức chốt phần đã có, gắn `[Giả định]` phần thiếu và trả về `DỪNG_SỚM`).

## 4. Điều Kiện Đóng Phần 1 & Định Dạng Đầu Ra

Phần 1 chỉ đạt trạng thái `ĐÃ_CHỐT` khi xác định rõ được cả 3 câu hỏi nền: **Giải quyết vấn đề gốc gì?**, **Để đạt mục tiêu gì?**, và **Phục vụ đối tượng nào trong bối cảnh nào?**.

Đóng gói **Hồ Sơ Phần 1 Đã Chốt** để truyền sang Rule 3:
- **Trạng thái:** `ĐÃ_CHỐT` | `DỪNG_SỚM`
- **Khung SCQA tóm tắt:** `Situation` | `Complication` | `Core Question`
- **Vấn đề gốc:** 1–2 câu trực diện
- **Mục tiêu cốt lõi:** Mục tiêu chính (+ mục tiêu phụ nếu có)
- **Chủ sở hữu & Đối tượng thụ hưởng:** Vai trò, trình độ, kỳ vọng
