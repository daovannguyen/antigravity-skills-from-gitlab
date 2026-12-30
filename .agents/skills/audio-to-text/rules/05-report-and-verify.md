# Rule 5: Kiểm Định Chất Lượng & Báo Cáo Kết Quả Theo Chế Độ Chạy

- **Phạm vi đơn logic:** Chỉ phụ trách kiểm tra nhanh bộ tiêu chí hoàn thành trước khi bàn giao và định dạng phản hồi trong khung chat phù hợp với chế độ `SINGLE` hoặc `BATCH`.
- **Đầu vào:** `Chế độ chạy` (`SINGLE` | `BATCH`) + danh sách `Kết Quả Lưu File` (Rule 4) + `Danh Sách Điểm Cần Rà Soát` (Rule 3) + danh sách `File bỏ qua / Báo lỗi` (Rule 1).
- **Đầu ra:** Phản hồi bàn giao hoàn chỉnh cho người dùng kèm link clickable tới các file `.txt` đã tạo và cảnh báo rà soát (nếu có).

## 1. Bảng Kiểm Nhanh Trước Khi Bàn Giao

Tự rà soát nhanh 5 tiêu chí bắt buộc trước khi gửi phản hồi cuối:
1. Toàn bộ quá trình 100% dùng AI nghe trực tiếp (`read_file` + `AudioOptions`), không chạy bất kỳ code hay thư viện STT nào.
2. Bản text giữ đúng ngôn ngữ gốc của file audio (không tự ý dịch).
3. Trong file `.txt` không bị dính phần tóm tắt, nhận xét hay lời bình thừa của AI.
4. File audio dài đã đọc nối tiếp trọn vẹn đến hết và không bị lặp câu ở điểm nối chặng.
5. Mỗi file audio hợp lệ đã được lưu thành 1 file `.txt` riêng trong thư mục con mới.

## 2. Định Dạng Báo Cáo Theo Chế Độ `SINGLE` (1 File Audio Lẻ)

Khi xử lý 1 file audio duy nhất:
1. **Link file đã lưu:** Hiển thị đường dẫn clickable tới file `.txt` vừa tạo (nêu rõ nếu có đổi tên tránh ghi đè).
2. **Hiển thị đầy đủ bản text:** In trọn vẹn nội dung bản gỡ lời đã xuất ngay trong khung chat (hoặc Artifact nếu quá dài) để người dùng đọc và sao chép nhanh.
3. **Điểm cần rà soát (nếu có):** Liệt kê ngắn gọn các vị trí gắn `[không nghe rõ]` hoặc `[?]` để người dùng kiểm tra lại (bỏ qua mục này nếu không có điểm nào).

## 3. Định Dạng Báo Cáo Theo Chế Độ `BATCH` (Hàng Loạt Nhiều File Audio)

Khi xử lý từ 2 file audio trở lên trong thư mục:
1. **Không in toàn bộ nội dung text ra khung chat** để tránh làm tràn và rối màn hình.
2. **Bảng tổng hợp kết quả:** Trình bày 1 bảng gọn gồm các cột: `Audio gốc` | `File .txt đã xuất (link clickable)` | `Trạng thái` | `Số điểm cần rà soát ([không nghe rõ] / [?])`.
3. **Tóm tắt số liệu:** Ghi rõ tổng số file thành công, tổng số file bỏ qua/lỗi và đường dẫn thư mục con chứa toàn bộ kết quả.
4. **Chi tiết cần lưu ý (nếu có):**
   - Liệt kê các file bị bỏ qua/lỗi kèm nguyên nhân cụ thể (ví dụ: vượt 100 MB, định dạng chưa hỗ trợ đọc trực tiếp như `.wma`/`.mp4`).
   - Liệt kê ngắn các điểm `[không nghe rõ]` / `[?]` theo từng file để người dùng mở đúng file rà soát.

## 4. Trường Hợp Không Có File Nào Hợp Lệ

Nếu danh sách `File hợp lệ` trống (toàn bộ file đều lỗi/quá giới hạn hoặc đường dẫn là URL mạng):
- Trình bày ngắn gọn nguyên nhân cụ thể cho từng mục và hướng dẫn người dùng cách chuẩn bị đầu vào hợp lệ (file audio cục bộ thuộc 7 định dạng `.mp3`, `.wav`, `.m4a`, `.aac`, `.ogg`, `.opus`, `.flac`, dung lượng `<= 100 MB`), tuyệt đối không đề nghị chạy script tách hay chuyển đổi audio tự động trái rào chắn.
