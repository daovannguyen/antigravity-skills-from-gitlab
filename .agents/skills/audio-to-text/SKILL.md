---
name: audio-to-text
description: >-
  Extracts natural, meaning-faithful plain text (.txt) transcripts from existing
  local audio files using Antigravity's built-in multimodal AI (listening
  directly to the audio stream via read_file AudioOptions without any
  speech-to-text code, scripts, or libraries). Preserves original spoken
  language without translating, removes meaningless filler words while keeping
  full meaning and tone, handles single audio files or batch folders, chunks
  long audio seamlessly, and saves .txt outputs into a new subfolder alongside
  the source audio files. Use when the user asks to "xuất text từ audio",
  "lấy chữ từ file ghi âm", "gỡ băng audio bằng AI", "chuyển audio sang text",
  "audio to text", or "extract text from audio". Do not use for downloading
  online audio/video from URLs, translating audio into another language,
  editing/cutting audio files, or running code-based STT libraries like Whisper
  or FFmpeg.
---

# Audio to Text — Xuất Văn Bản Sát Nghĩa Từ Audio Bằng AI Multimodal

`audio-to-text` giúp AI trực tiếp nghe và hiểu luồng âm thanh từ các file audio có sẵn trên máy để xuất ra bản gỡ lời thuần túy (`.txt`) sát nghĩa nhất với lời người nói, phục vụ tái sử dụng nội dung (viết lại bài, kịch bản, ghi chú học tập/nghiên cứu). Toàn bộ quy trình gồm **5 file rule nguyên tử** trong `./rules/`, thực thi tuần tự theo đúng thứ tự `01 → 05`.

## Rào Chắn Cứng (Hard Guardrails)

1. **100% AI nghe trực tiếp — tuyệt đối cấm code & thư viện STT:** Không được cài đặt, viết hay chạy bất kỳ script, lệnh CLI hay thư viện Speech-to-Text/xử lý âm thanh nào (như Whisper, Python STT, FFmpeg, v.v.). Chỉ sử dụng công cụ đọc audio tích hợp sẵn (`read_file` với `AudioOptions`).
2. **Không tải file từ mạng:** Chỉ xử lý các file audio đã tồn tại cục bộ trên máy. Nếu người dùng đưa link URL (YouTube, Podcast online, Google Drive...), từ chối lịch sự và đề nghị cung cấp file cục bộ.
3. **Không dịch ngôn ngữ gốc:** Audio nói ngôn ngữ nào (Việt, Anh, tiếng nước ngoài hoặc pha trộn Anh–Việt) thì xuất text giữ nguyên ngôn ngữ gốc đó.
4. **Thuần gỡ lời — không tóm tắt hay nhận xét thừa:** File `.txt` đầu ra chỉ chứa bản gỡ lời sát nghĩa được chia đoạn rõ ràng; tuyệt đối không chèn tiêu đề kiểu bài viết, tóm tắt ý chính hay lời bình của AI vào file `.txt`.
5. **Ưu tiên tối đa độ sát nghĩa & sắc thái giọng nói:** Luôn nghe trọn vẹn luồng âm thanh gốc để nắm đúng ngữ cảnh, nhấn nhá, thuật ngữ và phân biệt người nói dù tốn thời gian/token hơn.
6. **Tuyệt đối không tự bịa:** Đoạn nhiễu không nghe rõ ghi đúng `[không nghe rõ]`; tên riêng/thuật ngữ chưa chắc ghi kèm `[?]` và tổng hợp ra khung chat để người dùng rà soát.

---

## Quy Trình Thực Thi Tuần Tự (`01 → 05`)

### Bước 1: Phân loại chế độ & kiểm tra hợp lệ đầu vào audio
- Đọc và thực thi đầy đủ [Rule 1: Phân Loại & Kiểm Tra Hợp Lệ Đầu Vào Audio](./rules/01-validate-audio-inputs.md).
- **Đầu ra bàn giao:** Danh Sách Đầu Vào Đã Phân Loại (`SINGLE` | `BATCH`, danh sách file hợp lệ và danh sách file bỏ qua/báo lỗi).
- Nếu không có file audio hợp lệ nào: chuyển thẳng sang Bước 5 để báo rõ lý do cho người dùng.

### Bước 2: Đọc audio trực tiếp bằng AI cho từng file hợp lệ
- Lặp tuần tự qua từng file trong danh sách hợp lệ; với mỗi file, đọc và thực thi [Rule 2: Đọc Audio Đa Phương Thức & Chia Chặng Audio Dài](./rules/02-multimodal-audio-reading.md).
- **Đầu ra bàn giao:** Dữ Liệu Tiếp Nhận Âm Thanh từ đầu đến hết file audio.

### Bước 3: Chuẩn hóa văn bản sát nghĩa & đánh dấu điểm bất định
- Với từng file sau Bước 2, đọc và thực thi [Rule 3: Chuẩn Hóa Văn Bản Sát Nghĩa, Giữ Ngôn Ngữ Gốc & Chống Bịa](./rules/03-semantic-text-normalization.md).
- **Đầu ra bàn giao:** Bản Text Thuần Đã Chuẩn Hóa + Danh Sách Điểm Cần Rà Soát (`[không nghe rõ]`, `[?]`).

### Bước 4: Lưu file `.txt` vào thư mục con mới an toàn
- Với từng file sau Bước 3, đọc và thực thi [Rule 4: Lưu File `.txt` Vào Thư Mục Con Mới An Toàn](./rules/04-save-txt-output.md).
- **Đầu ra bàn giao:** Kết Quả Lưu File (đường dẫn file `.txt` và trạng thái lưu).

### Bước 5: Kiểm định chất lượng & báo cáo theo chế độ chạy
- Sau khi xử lý xong toàn bộ danh sách file, đọc và thực thi [Rule 5: Kiểm Định Chất Lượng & Báo Cáo Kết Quả Theo Chế Độ Chạy](./rules/05-report-and-verify.md).
- **Đầu ra bàn giao:** Phản hồi hoàn tất cho người dùng kèm link clickable tới file `.txt` đã xuất và danh sách điểm cần rà soát (nếu có).
