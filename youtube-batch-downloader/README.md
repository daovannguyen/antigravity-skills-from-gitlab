# YouTube Batch Downloader (Desktop GUI — Windows)

Ứng dụng Desktop giao diện đồ họa (Python + `CustomTkinter` + `yt-dlp`) giúp tải hàng loạt video YouTube từ tệp `.txt` hoặc `.csv` về máy tính Windows ở định dạng `.mp4` (đầy đủ hình ảnh + âm thanh) để xem offline.

## Tính năng chính

- **Giao diện dễ dùng:** Chọn tệp `.txt`/`.csv`, chọn thư mục lưu (có sẵn thư mục mặc định `downloads/` đặt cùng cấp với `main.py`), chọn chất lượng (`720p`, `1080p`, `Tốt nhất`) và theo dõi tiến trình `%` từng video + tổng tiến độ theo thời gian thực.
- **Đọc danh sách thông minh:**
  - `.txt`: mỗi dòng 1 URL (tự bỏ qua dòng trống và dòng ghi chú bắt đầu bằng `#`).
  - `.csv`: hỗ trợ UTF-8 BOM, tự động nhận diện cột chứa URL YouTube (không phụ thuộc tên cột tiêu đề).
  - Tự động lọc bỏ link trùng lặp và giữ nguyên thứ tự xuất hiện đầu tiên.
- **Ổn định, không đơ UI & không block danh sách:**
  - Tải tuần tự từng video trên đúng `1` background thread riêng để cửa sổ ứng dụng luôn mượt.
  - Tự động thử lại tối đa `2` lần (nghỉ `2.5s`) khi gặp lỗi mạng tạm thời; bỏ qua video lỗi/private/đã xóa để chạy tiếp các link còn lại.
  - Cuối phiên hiển thị tổng kết và tự xuất `failed_links.txt` ngay trong thư mục lưu nếu có link thất bại.
- **An toàn tệp & tự xử lý thiếu `ffmpeg`:**
  - Tự động bỏ qua video đã tồn tại trong thư mục lưu (không ghi đè).
  - Tự lọc ký tự cấm trên Windows (`\ / : * ? " < > |`) khi đặt tên tệp theo tiêu đề video.
  - Nếu máy chưa cài `ffmpeg`, ứng dụng tự cảnh báo và hạ về luồng có sẵn cả hình + tiếng thay vì lỗi chương trình.
- **Dọn dữ liệu nhanh (`clear_data.bat`):** Nhấp đúp `clear_data.bat` cùng cấp với `main.py` để xóa sạch toàn bộ dữ liệu trong thư mục `downloads/` (có hỏi xác nhận `Y/N`, tuyệt đối không đụng vào mã nguồn).

## Cấu trúc thư mục

```text
youtube-batch-downloader/
├── main.py              # Điểm khởi chạy ứng dụng
├── run.bat              # Script Windows nhấp đúp để tự cài thư viện & mở app
├── gui.py               # Giao diện Desktop (CustomTkinter)
├── parser.py            # Đọc & lọc link từ .txt / .csv
├── downloader.py        # Lõi tải tuần tự bằng yt-dlp + retry + xử lý lỗi
├── clear_data.bat       # Script Windows dọn sạch thư mục downloads/
├── requirements.txt     # Danh sách thư viện Python
├── sample_links.txt     # Tệp danh sách .txt mẫu
├── sample_links.csv     # Tệp danh sách .csv mẫu
└── downloads/           # Thư mục lưu mặc định (tự tạo khi chạy app)
```

## Hướng dẫn cài đặt & chạy trên Windows

### Bước 1: Cài Python 3.10+
Tải và cài đặt Python từ [python.org/downloads](https://www.python.org/downloads/). Khi cài, nhớ tích chọn **"Add python.exe to PATH"**.

### Bước 2: Cài thư viện cần thiết
Mở PowerShell hoặc Command Prompt trong thư mục `youtube-batch-downloader` và chạy:

```powershell
pip install -r requirements.txt
```

### Bước 3: `ffmpeg` (đã tích hợp tự động)
Ứng dụng đã tích hợp sẵn `imageio-ffmpeg` trong `requirements.txt`, nên bạn **không cần cài `ffmpeg` thủ công** vẫn có thể tải và ghép chất lượng `720p / 1080p / Tốt nhất` ra tệp `.mp4` có đầy đủ hình + tiếng. Nếu máy bạn đã cài `ffmpeg` trong `PATH`, ứng dụng sẽ tự ưu tiên dùng bản hệ thống.

### Bước 4: Chạy ứng dụng

Cách nhanh nhất: **nhấp đúp vào tệp `run.bat`** (tự kiểm tra Python, tự cài thư viện nếu thiếu và mở giao diện).

Hoặc chạy thủ công bằng lệnh:

```powershell
python main.py
```

### Bước 5: Dọn sạch dữ liệu tải về (khi cần)
Nhấp đúp vào tệp `clear_data.bat` đặt cùng cấp với `main.py`, kiểm tra đường dẫn hiển thị và bấm `Y` để xác nhận xóa toàn bộ video / `failed_links.txt` trong thư mục `downloads/`.

## Ghi chú các lựa chọn mặc định (KISS)

- **Giao diện:** Dùng `CustomTkinter` để giao diện hiện đại, gọn nhẹ và dễ cài qua `pip`.
- **Thư mục lưu mặc định:** `downloads/` nằm cùng cấp với `main.py` (tự tạo khi mở app; vẫn đổi được sang thư mục khác ngay trên giao diện).
- **Vị trí tệp lỗi:** `failed_links.txt` được lưu trực tiếp trong thư mục lưu hiện tại để bạn có thể nạp lại ngay vào app nếu muốn thử tải lại sau.
- **Retry lỗi mạng:** Mặc định thử lại tối đa `2` lần với độ trễ `2.5` giây.
