# Rule 4: Độc Lập Logic & Đơn Logic Cho Từng Rule

- **Phạm vi đơn logic:** Chỉ phụ trách kiểm duyệt, tách gộp và sắp xếp thứ tự cho các file trong `rules/` sao cho mỗi rule đảm bảo đúng 2 tính chất: **Đơn logic (Atomic)** và **Độc lập logic (Self-Contained)**.
- **Đầu vào:** Danh sách các nhóm rule dự kiến (từ Rule 3 hoặc từ một bộ rule hiện có cần tái cấu trúc).
- **Đầu ra:** Danh sách Rule Nguyên Tử đã được kiểm chuẩn hợp đồng `Đầu vào → Logic → Đầu ra` và sắp xếp theo thứ tự thực thi hợp lý.

## 1. Tiêu Chuẩn "Đơn Logic" (Single Logic / Atomic)

Mỗi file rule trong `rules/` phải thỏa mãn toàn bộ 4 kiểm tra sau:
1. **Một câu mô tả không nối 2 việc khác bản chất:** Phải tóm gọn được nhiệm vụ của file rule trong đúng 1 mệnh đề duy nhất (ví dụ: *"Chỉ kiểm tra bảo mật đầu vào API"*). Nếu cần nối 2 nhiệm vụ khác bản chất, **bắt buộc tách thành 2 file rule riêng**.
2. **Một lý do thay đổi duy nhất (Single Reason to Change):** Khi thay đổi quy chuẩn của một khía cạnh, chỉ đúng 1 file rule duy nhất phải sửa, không kéo theo việc phải sửa các file rule khác.
3. **Không nhồi nhét quá giới hạn:** Mỗi file rule lý tưởng trong khoảng `40–180` dòng; nếu vượt quá `200` dòng, kiểm tra xem có đang gộp ẩn nhiều logic con hay không để tách tiếp.
4. **Không tách vụn vô nghĩa:** Không xé nhỏ 1 logic thống nhất thành nhiều file rời rạc dưới `20` dòng nếu chúng luôn phải đọc cùng nhau mới có nghĩa.

## 2. Tiêu Chuẩn "Độc Lập Logic" (Logic Independence)

Mỗi file rule phải tự đứng vững được khi đọc hoặc kiểm thử riêng lẻ:
1. **Hợp đồng rõ ràng ở đầu file:** Mọi file rule bắt buộc khai báo rõ 3 dòng ở ngay đầu:
   - **Phạm vi đơn logic:** Rule này chỉ làm việc gì.
   - **Đầu vào:** Dữ liệu/ngữ cảnh cần có để chạy rule này.
   - **Đầu ra:** Kết quả cụ thể mà rule này bàn giao.
2. **Không phụ thuộc trạng thái ngầm:** Không viết kiểu *"như đã quy ước ở bước trên"* mà không nêu rõ đầu vào cần nhận; không tham chiếu chéo vòng tròn (Rule A gọi Rule B rồi Rule B quay lại gọi Rule A).
3. **Có thể thay thế / bảo trì độc lập:** Nếu sửa hoặc thay thế nội dung bên trong 1 file rule mà vẫn giữ nguyên `Đầu vào` và `Đầu ra`, toàn bộ các rule khác vẫn hoạt động bình thường.
4. **Không lặp lại quy tắc của rule khác:** Nếu một ràng buộc đã thuộc trách nhiệm của rule khác, không viết lại ở đây.

## 3. Quy Tắc Sắp Xếp Thứ Tự Các Rule

Sắp xếp danh sách rule theo **đồ thị có hướng không chu trình (DAG)** dựa trên dòng chảy `Đầu ra` → `Đầu vào`:
1. **Nhóm Thu thập / Chuẩn bị dữ liệu** đứng trước.
2. **Nhóm Phân tích / Thiết kế / Kiểm chuẩn logic** đứng giữa.
3. **Nhóm Đóng khung cấu trúc / Sinh đầu ra** đứng tiếp theo.
4. **Nhóm Kiểm định / Preview / Phê duyệt** luôn đứng cuối cùng trước hành động ghi hoặc triển khai.
- Nếu hai rule hoàn toàn không phụ thuộc đầu ra của nhau, ghi rõ chúng có thể áp dụng song song hoặc theo thứ tự ưu tiên từ rộng đến hẹp.

## 4. Định Dạng Đầu Ra Bắt Buộc

Xuất **Bảng Kiểm Chuẩn Rule Nguyên Tử** gồm các cột:
`Thứ tự` | `Tên rule dự kiến` | `1 Logic duy nhất` | `Đầu vào` | `Đầu ra` | `Đạt Đơn logic & Độc lập?`
