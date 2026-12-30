# YouTube MP3 Downloader (Python GUI)

Ứng dụng Python có giao diện đồ họa (CustomTkinter) dành cho Windows 10/11, giúp tải tuần tự toàn bộ âm thanh định dạng `.mp3` từ danh sách link YouTube lưu trong file `.txt`.

## Tính năng chính

- **Đường dẫn mặc định tương đối:** Mở ứng dụng lên tự điền sẵn `./links.txt` và `./output` (tính từ thư mục chứa mã nguồn), có thể bấm tải ngay hoặc chọn đường dẫn khác qua nút Browse.
- **Tùy chỉnh MP3 trực tiếp trên giao diện:** Chọn chất lượng bitrate (`128`, `192`, `320 kbps`) và bật/tắt tùy chọn đánh số thứ tự đầu tên file (`001_TenBai.mp3`).
- **Tải tuần tự ổn định, không đơ giao diện:** Chạy trên luồng nền riêng, tải đúng **1 video tại 1 thời điểm** để hạn chế YouTube chặn IP; thanh tiến trình và log trạng thái cập nhật theo thời gian thực.
- **Xử lý ngoại lệ an toàn:** Tự lọc ký tự cấm trên Windows, bỏ qua file đã tồn tại (chống trùng), tự thử lại (retry) tối đa `2` lần khi lỗi mạng tạm thời, bỏ qua link hỏng/private để tiếp tục danh sách và in báo cáo tổng kết cuối phiên (`Thành công / Bỏ qua / Lỗi`).
- **Tự kiểm tra FFmpeg:** Hiển thị cảnh báo kèm hướng dẫn cài đặt ngay trên giao diện nếu máy chưa có `FFmpeg`.
- **Vận hành & dọn dẹp nhanh:** Kèm `run.bat`, `clear.bat` (có xác nhận `Y/N`) và `.gitignore` giữ kho mã nguồn sạch.

## Yêu cầu môi trường

1. **Windows 10/11**
2. **Python 3.10 trở lên** (đã thêm vào `PATH`). Nếu chưa cài, mở PowerShell/CMD chạy:
   ```powershell
   winget install Python.Python.3.12
   ```
3. **FFmpeg** (dùng để chuyển đổi âm thanh sang MP3). Nếu chưa cài, mở PowerShell/CMD chạy:
   ```powershell
   winget install Gyan.FFmpeg
   ```
   *(Sau khi cài xong, đóng cửa sổ terminal/app cũ và mở lại `run.bat` để nhận `PATH` mới.)*

## Hướng dẫn sử dụng

### 1. Chuẩn bị file `links.txt`
Tạo file `links.txt` (mã hóa UTF-8) ngay trong thư mục dự án, mỗi dòng 1 link YouTube thuần. Dòng trống và dòng bắt đầu bằng `#` sẽ tự động được bỏ qua:

```text
# Danh sách nhạc nghe offline
https://www.youtube.com/watch?v=dQw4w9WgXcQ

https://youtu.be/example_video_id
```

### 2. Chạy ứng dụng
Bấm đúp vào file **`run.bat`** (hoặc chạy từ Command Prompt):
- Lần đầu tiên, `run.bat` sẽ tự tạo môi trường ảo `.venv` và cài đặt thư viện từ `requirements.txt`.
- Các lần sau, ứng dụng sẽ mở trực tiếp giao diện ngay lập tức.

### 3. Dọn dẹp file tải về và cache tạm
Bấm đúp vào **`clear.bat`** khi muốn làm sạch dữ liệu tải về:
- Script sẽ hỏi xác nhận **`Y/N`** trước khi thực hiện.
- Chỉ xóa nội dung bên trong `.\output`, file `*.log`, `*.tmp`, `*.part` và `.\__pycache__`.
- **Giữ nguyên 100%** mã nguồn, file `links.txt` và môi trường `.venv`.

## Cấu trúc thư mục

```text
youtube-mp3-downloader/
├── main.py            # Điểm khởi chạy ứng dụng
├── gui.py             # Giao diện đồ họa (CustomTkinter) và quản lý hàng đợi UI
├── downloader.py      # Logic đọc file .txt, kiểm tra FFmpeg và tải tuần tự bằng yt-dlp
├── requirements.txt   # Danh sách thư viện Python (yt-dlp, customtkinter)
├── run.bat            # Tự thiết lập .venv, cài thư viện và chạy ứng dụng
├── clear.bat          # Dọn dẹp ./output và cache tạm có xác nhận Y/N
├── .gitignore         # Loại trừ output/, .venv/, links.txt và file tạm khỏi git
└── README.md          # Tài liệu hướng dẫn này
```

## Các giá trị mặc định đã áp dụng (KISS)

- **Đường dẫn tương đối mặc định:** `./links.txt` và `./output` (có thể chỉnh trực tiếp trên giao diện hoặc qua hằng số đầu file `downloader.py`).
- **Bitrate mặc định:** `192 kbps`.
- **Ổn định luồng tải:** Tải tuần tự 1 video/lần, khoảng nghỉ `1.5` giây giữa các lượt tải thực tế, timeout `30` giây và tự retry tối đa `2` lần (nghỉ `2` giây/lần) với lỗi mạng tạm thời.
- **Độ dài tên file tối đa:** `120` ký tự sau khi lọc ký tự cấm Windows (`\ / : * ? " < > |`).
- **Git hygiene:** File `links.txt` cá nhân và thư mục `output/` được đưa vào `.gitignore` để `git status` luôn chỉ giữ mã nguồn sạch.
