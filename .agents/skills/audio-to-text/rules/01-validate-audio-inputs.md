# Rule 1: Phân Loại & Kiểm Tra Hợp Lệ Đầu Vào Audio

- **Phạm vi đơn logic:** Chỉ phụ trách nhận diện chế độ đầu vào (1 file lẻ hay thư mục hàng loạt) và lọc danh sách file audio cục bộ hợp lệ theo giới hạn đọc trực tiếp của AI.
- **Đầu vào:** Đường dẫn tới 1 file audio cục bộ hoặc 1 thư mục chứa file âm thanh do người dùng cung cấp (kèm tên thư mục con đích nếu người dùng tự chỉ định).
- **Đầu ra:** **Danh Sách Đầu Vào Đã Phân Loại** gồm `Chế độ chạy` (`SINGLE` | `BATCH`), `Thư mục chứa audio nguồn`, danh sách `File hợp lệ` (đường dẫn tuyệt đối + dung lượng), và danh sách `File bỏ qua / Báo lỗi` (kèm nguyên nhân cụ thể).

## 1. Kiểm Tra Rào Chắn Nguồn Đầu Vào

1. **Từ chối đường dẫn mạng (URL):** Nếu đầu vào là link online (`http://`, `https://`, YouTube, Podcast, Google Drive...), lập tức đưa vào danh sách lỗi với lý do *"Skill chỉ xử lý file audio cục bộ có sẵn trên máy, không tải file từ mạng"* và dừng xử lý mục đó.
2. **Kiểm tra tồn tại cục bộ:** Xác minh đường dẫn tồn tại trên hệ thống tệp. Nếu không tồn tại, báo rõ đường dẫn không tìm thấy và dừng.

## 2. Xác Định Chế Độ Chạy (`SINGLE` vs. `BATCH`)

1. **Chế độ `SINGLE`:** Khi đường dẫn trỏ trực tiếp tới 1 file audio duy nhất.
2. **Chế độ `BATCH`:** Khi đường dẫn trỏ tới 1 thư mục (hoặc người dùng liệt kê từ 2 file audio trở lên).
   - Quét các file nằm trực tiếp trong thư mục đó (không tự ý quét đệ quy vào các thư mục con trừ khi người dùng yêu cầu rõ) và sắp xếp theo thứ tự tên file tăng dần để xử lý nhất quán.
   - Bỏ qua các file văn bản/hình ảnh/cấu hình không phải media (như `.txt`, `.md`, `.jpg`, `.json`...) một cách im lặng; chỉ đưa vào danh sách `File bỏ qua / Báo lỗi` những file âm thanh/video không đạt điều kiện đọc trực tiếp.

## 3. Tiêu Chuẩn Lọc File Audio Hợp Lệ Cho AI

Đối chiếu từng file ứng viên với giới hạn đọc trực tiếp của công cụ `read_file` (`AudioOptions`):
1. **7 định dạng audio được hỗ trợ trực tiếp:** Chỉ chấp nhận **`.mp3`, `.wav`, `.m4a`, `.aac`, `.ogg`, `.opus`, `.flac`** (không phân biệt chữ hoa/thường).
   - Với các định dạng audio khác chưa hỗ trợ trực tiếp (ví dụ `.wma`, `.amr`, `.aiff`) hoặc file video (`.mp4`, `.webm`, `.mov`, `.mkv`...): xếp vào danh sách `File bỏ qua / Báo lỗi` với lý do *"Định dạng chưa được hỗ trợ đọc trực tiếp bởi công cụ audio của AI; vui lòng chuyển sang một trong 7 định dạng .mp3/.wav/.m4a/.aac/.ogg/.opus/.flac trước khi chạy lại"*.
2. **Giới hạn dung lượng tệp:** Dung lượng tệp bắt buộc `<= 100 MB`.
   - Với tệp vượt quá `100 MB`: xếp vào danh sách `File bỏ qua / Báo lỗi` với lý do *"Dung lượng vượt giới hạn 100 MB của công cụ đọc trực tiếp; vui lòng nén hoặc cắt nhỏ thủ công trước khi chạy lại"*.
3. **Cấm fallback sang code/thư viện:** Tuyệt đối không dùng FFmpeg, Python hay bất kỳ công cụ nào để tách âm thanh từ video, chuyển định dạng hay nén file.

## 4. Định Dạng Đầu Ra Bắt Buộc

Bàn giao **Danh Sách Đầu Vào Đã Phân Loại** cho Rule 2 (và Rule 5 nếu có file lỗi):
- **Chế độ chạy:** `SINGLE` | `BATCH`
- **Thư mục chứa audio nguồn:** `<đường dẫn thư mục cha của file audio>`
- **Danh sách `File hợp lệ`:** Danh sách đường dẫn tuyệt đối sẵn sàng đọc.
- **Danh sách `File bỏ qua / Báo lỗi`:** Danh sách cặp `<tên file> → <lý do cụ thể>` (để trống nếu không có).
