# Rule 2: Đọc Audio Đa Phương Thức & Chia Chặng Audio Dài

- **Phạm vi đơn logic:** Chỉ phụ trách điều khiển công cụ đọc audio tích hợp (`read_file` với `AudioOptions`) để nghe trực tiếp và tiếp nhận trọn vẹn luồng âm thanh từ đầu đến cuối file, bao gồm chiến lược đọc cuốn chiếu nối tiếp cho audio dài.
- **Đầu vào:** 1 đường dẫn file audio hợp lệ (`.mp3`, `.wav`, `.m4a`, `.aac`, `.ogg`, `.opus` hoặc `.flac`, `<= 100 MB`) từ Danh Sách Đầu Vào Đã Phân Loại (Rule 1).
- **Đầu ra:** **Dữ Liệu Tiếp Nhận Âm Thanh** chứa toàn bộ lời nói nghe được theo từng chặng từ đầu đến cuối file audio, kèm ghi chú nhận diện người nói/ngữ điệu và thông tin điểm nối giữa các chặng (nếu có).

## 1. Cấu Hình Đọc Audio Trực Tiếp Bắt Buộc

1. **Chỉ dùng công cụ đọc tích hợp:** Luôn gọi `read_file` trực tiếp lên đường dẫn file audio với tham số `AudioOptions` (`StartTime`, `EndTime` tính bằng mili-giây); tuyệt đối không chạy lệnh shell, script hay thư viện Speech-to-Text.
2. **Nghe trọn vẹn luồng âm thanh gốc:** Tập trung tối đa vào ngữ nghĩa, sắc thái, nhấn nhá và ngữ cảnh câu chuyện của người nói để nhận diện chính xác từ lóng, từ mượn Anh–Việt và thuật ngữ chuyên ngành.

## 2. Chiến Lược Chia Chặng Nối Tiếp Cho Audio Dài

Công cụ `read_file` (`AudioOptions`) có cửa sổ mặc định `300000` ms (`5` phút) và trần tối đa `1800000` ms (`30` phút) mỗi lượt đọc. Để bảo toàn độ tập trung cao, không sót thoại và tránh trôi nghĩa trên file dài:
1. **Kích thước chặng tiêu chuẩn:**
   - Đọc theo từng cửa sổ **`600000` ms (`10` phút)** mỗi lượt (ví dụ: `0 → 600000`, `585000 → 1185000`, ...).
   - Với file hội thoại nói rất nhanh, nhiều người nói xen kẽ hoặc nhiều thuật ngữ khó: thu nhỏ cửa sổ xuống **`300000` ms (`5` phút)** mỗi lượt để đạt độ chính xác tối đa.
2. **Vùng gối giữa hai chặng liên tiếp (Overlap):** Lùi `StartTime` của chặng sau lại **`15000` ms (`15` giây)** so với `EndTime` của chặng trước để câu thoại nằm ngay biên cắt không bị đứt gãy ý.
3. **Điều kiện dừng đọc audio:** Tiếp tục tăng cửa sổ thời gian cho tới khi `read_file` báo đã chạm cuối file audio (không còn nội dung âm thanh mới sau mốc hiện tại).
4. **Cấm tóm tắt tắt ngang khi nghe:** Ở mỗi chặng, ghi nhận trọn vẹn từng câu thoại được nói ra; tuyệt đối không rút gọn hay nhảy cóc đoạn dù nội dung lặp lại.

## 3. Khai Thác Tín Hiệu Âm Thanh Để Hiểu Đúng Ngữ Cảnh

- Quan sát tín hiệu âm thanh tự nhiên để:
  - Phân biệt chính xác từng người nói trong file hội thoại/phỏng vấn dựa trên âm sắc giọng nói, cách xưng hô và nhịp đối đáp.
  - Ngắt câu, đặt dấu chấm/phẩy/hỏi/cảm đúng theo ngữ điệu và chỗ ngừng nghỉ của người nói.
  - Đối chiếu ngữ cảnh toàn câu để phân biệt các từ đồng âm hoặc từ mượn tiếng Anh phát âm nhanh.

## 4. Định Dạng Đầu Ra Bắt Buộc

Bàn giao **Dữ Liệu Tiếp Nhận Âm Thanh** của 1 file audio sang Rule 3:
- Danh sách các chặng đã nghe theo thứ tự thời gian (`Chặng 1`, `Chặng 2`, ...), mỗi chặng gồm mạch lời thoại thô đã nghe và ghi chú phân biệt người nói phục vụ bước chuẩn hóa.
