# YouTube Channel Link Extractor

Công cụ cửa sổ nhỏ chạy bằng Python trên Windows giúp trích xuất toàn bộ URL video công khai từ một kênh YouTube ra **1 file `.txt` duy nhất, mỗi dòng 1 đường link sạch** (`https://www.youtube.com/watch?v=<ID>`), không cần YouTube API Key và không cần đóng gói `.exe`.

## Cấu trúc thư mục

- `run.bat`: Click đúp để tự tạo môi trường ảo `.venv`, tự cài `yt-dlp` ở lần chạy đầu và mở cửa sổ ứng dụng.
- `clean.bat`: Click đúp để dọn sạch `.venv/`, `__pycache__/` và file tạm (có hỏi xác nhận `Y/N` trước khi xóa thư mục `output/`).
- `.gitignore`: Cấu hình bỏ qua độc lập cho thư mục chương trình (`.venv/`, `__pycache__/`, `output/`, `*.txt` kết quả...).
- `app.py`, `gui.py`, `extractor.py`: Mã nguồn ứng dụng Python (`tkinter` + `yt-dlp`).
- `requirements.txt`: Danh sách thư viện phụ thuộc (`yt-dlp`).

## Hướng dẫn sử dụng

1. Đảm bảo máy Windows đã cài **Python 3.9+** (tải tại [python.org](https://www.python.org/downloads/), nhớ tick `Add python.exe to PATH`).
2. Click đúp vào **`run.bat`**. Lần đầu chạy sẽ tự tải `yt-dlp` vào `.venv/` (mất khoảng 10–20 giây), các lần sau mở ngay lập tức.
3. Dán link kênh YouTube (hỗ trợ `@handle`, `/channel/UC...`, `/c/...`, `/user/...`), tick chọn loại nội dung (`Videos`, `Shorts`, `Livestreams`) và bấm **Xuất file .txt**.
4. File `.txt` mặc định được lưu tại `./output/<ten_kenh>_links.txt` (có thể đổi thư mục lưu trực tiếp trên giao diện).

## Dọn dẹp & Cập nhật `yt-dlp`

- **Dọn dẹp để reset hoặc di chuyển thư mục:** Click đúp **`clean.bat`**.
- **Cập nhật `yt-dlp` khi YouTube thay đổi cấu trúc:** Chạy `clean.bat` (chọn `N` để giữ thư mục `output/`) rồi mở lại `run.bat`, hoặc chạy lệnh trong thư mục chương trình:
  ```powershell
  .\.venv\Scripts\python.exe -m pip install -U yt-dlp
  ```
