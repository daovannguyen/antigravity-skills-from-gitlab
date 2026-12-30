# Rule 6: Kiểm Định Độ Sẵn Sàng Thực Thi Cho AI

- **Phạm vi đơn logic:** Chỉ phụ trách kiểm toán toàn bộ bộ hồ sơ đã thu thập (Phần 1–4) để phát hiện mâu thuẫn, ngôn từ mơ hồ hoặc khoảng trống nghiêm trọng trước khi cho phép tổng hợp thành file AI-Ready Brief.
- **Đầu vào:** Hồ Sơ Chẩn Đoán Ban Đầu (Rule 1) và Bộ Hồ Sơ Phần 1, Phần 2, Phần 3, Phần 4 Đã Chốt (Rules 2–5).
- **Đầu ra:** **Báo Cáo Kiểm Định AI-Readiness** với trạng thái `ĐẠT_CHUẨN` (bàn giao thẳng sang Rule 7) hoặc `CẦN_CHỐT_BỔ_SUNG` (kèm tối đa `1–3` câu hỏi chốt cuối gọn nhẹ để khung điều phối `SKILL.md` hỏi bổ sung đúng 1 lượt).

## 1. Bảng Kiểm 6 Tiêu Chí AI-Readiness Bắt Buộc

Kiểm tra nội bộ toàn bộ dữ liệu từ 4 hồ sơ theo đúng 6 tiêu chí dưới đây:

1. **Nhất quán xuyên suốt (No Contradictions):** Mục tiêu (Phần 1), Phạm vi `In-Scope`/`Non-Goals` (Phần 2), Ràng buộc (Phần 3) và Cách xử lý rủi ro (Phần 4) không triệt tiêu hoặc mâu thuẫn lẫn nhau.
2. **Khử mơ hồ (Zero Vague Adjectives):** Không còn tính từ định tính trôi nổi (*"nhanh"*, *"đẹp"*, *"hay"*, *"hợp lý"*, *"tối ưu"*) nằm trong Yêu cầu cốt lõi hay Tiêu chí hoàn thành mà chưa kèm định nghĩa hoặc ngưỡng kiểm chứng được.
3. **Biên giới rõ ràng (Explicit Boundaries):** Có tối thiểu `1` ranh giới `Non-Goals` rõ ràng và định dạng đầu ra cụ thể giúp AI thực thi biết chính xác điểm dừng.
4. **Khả năng kiểm chứng (Testable Criteria):** Mọi tiêu chí hoàn thành đều có thể kiểm tra `Đạt / Không đạt` một cách khách quan.
5. **Trung thực dữ liệu (Strict Attribution):** Mọi điểm chưa được người dùng xác nhận trực tiếp đều đã gắn nhãn `[Giả định]`; tuyệt đối không trộn lẫn dữ kiện người dùng nói với chi tiết AI tự suy luận.
6. **Quy tắc bất định rõ ràng (Uncertainty Handling):** Đã quy định cụ thể cách AI thực thi phản ứng khi gặp trường hợp thiếu dữ liệu hoặc ngoại lệ chưa lường hết.

## 2. Quy Tắc Ra Quyết Định Trạng Thái Kiểm Định

1. **Trường hợp người dùng đã yêu cầu `DỪNG_SỚM` ở bất kỳ bước nào:**
   - **Không** chặn lại để hỏi thêm.
   - Chuyển toàn bộ các mục chưa kịp phỏng vấn sang bảng `[Giả định]` hợp lý (hoặc mục `Điểm cần lưu ý khi thực thi`), ghi rõ các mục còn thiếu để người dùng biết, và trả về trạng thái `ĐẠT_CHUẨN`.
2. **Trường hợp phỏng vấn bình thường — tất cả 6 tiêu chí đều Đạt (hoặc chỉ có chi tiết phụ dễ tự chuẩn hóa bằng `[Giả định]`):**
   - Trả về trạng thái `ĐẠT_CHUẨN` và bàn giao bộ dữ liệu sạch sang Rule 7.
3. **Trường hợp phỏng vấn bình thường — phát hiện lỗi mức Nghiêm trọng:**
   - Lỗi Nghiêm trọng gồm: mâu thuẫn trực tiếp giữa hai yêu cầu người dùng vừa chốt; thiếu hoàn toàn định dạng đầu ra; hoặc mục tiêu và phạm vi lệch nhau hoàn toàn.
   - Trả về trạng thái `CẦN_CHỐT_BỔ_SUNG` kèm **tối đa `1–3` câu hỏi chốt cuối** (mỗi câu nêu rõ điểm mâu thuẫn/khoảng trống và đề xuất phương án mặc định). Tuyệt đối không lặp lại câu đã hỏi và không kéo dài sang vòng kiểm định thứ hai.

## 3. Định Dạng Đầu Ra Bắt Buộc

Xuất **Báo Cáo Kiểm Định AI-Readiness** (giữ nội bộ nếu `ĐẠT_CHUẨN` để chuyển thẳng sang Rule 7, chỉ hiển thị câu hỏi chốt cuối cho người dùng nếu `CẦN_CHỐT_BỔ_SUNG`):
- **Trạng thái:** `ĐẠT_CHUẨN` | `CẦN_CHỐT_BỔ_SUNG`
- **Kết quả 6 tiêu chí:** Đạt / Cần gắn `[Giả định]` / Lỗi nghiêm trọng
- **Danh sách câu hỏi chốt cuối (chỉ khi `CẦN_CHỐT_BỔ_SUNG`):** `1–3` câu hỏi trực diện kèm gợi ý mặc định
- **Bộ Hồ Sơ Đã Chuẩn Hóa:** Tập dữ liệu sạch đã gắn đủ nhãn `[Đã xác nhận]` và `[Giả định]` sẵn sàng cho Rule 7
