# Rule 3: Chuẩn Hóa Văn Bản Sát Nghĩa, Giữ Ngôn Ngữ Gốc & Chống Bịa

- **Phạm vi đơn logic:** Chỉ phụ trách chuyển hóa Dữ Liệu Tiếp Nhận Âm Thanh thành bản gỡ lời thuần túy sát nghĩa (Clean Verbatim), giữ nguyên ngôn ngữ gốc, ghép sạch vùng gối và đánh dấu trung thực mọi điểm chưa chắc chắn.
- **Đầu vào:** Dữ Liệu Tiếp Nhận Âm Thanh của 1 file audio (từ Rule 2).
- **Đầu ra:** **Bản Text Thuần Đã Chuẩn Hóa** (nội dung sẵn sàng ghi thẳng vào file `.txt`) + **Danh Sách Điểm Cần Rà Soát** (các vị trí gắn `[không nghe rõ]` hoặc `[?]`, để trống nếu không có).

## 1. Quy Tắc Giữ Nguyên Ngôn Ngữ Gốc (Cấm Dịch)

1. Xuất văn bản theo **đúng ngôn ngữ người nói sử dụng** trong file audio (tiếng Việt ra tiếng Việt, tiếng Anh ra tiếng Anh, ngôn ngữ khác giữ nguyên ngôn ngữ đó).
2. Với audio nói pha trộn Anh–Việt hoặc dùng thuật ngữ chuyên ngành/từ lóng tự nhiên: giữ nguyên các từ mượn và thuật ngữ gốc đúng chính tả theo ngữ cảnh, không cố dịch gượng sang tiếng Việt.

## 2. Quy Tắc "Sát Nghĩa" (Clean Verbatim Chuẩn Hóa)

1. **Dọn sạch nhiễu lời nói vô nghĩa:** Loại bỏ các từ đệm ngập ngừng, nói vấp, lặp âm vô nghĩa (ví dụ: *"à, ừm, ờ, kiểu kiểu như là, uh, um"* hoặc đoạn nói hụt rồi tự sửa ngay sau đó) để câu văn trôi chảy, dễ đọc.
2. **Bảo toàn 100% ý nghĩa & sắc thái:** Tuyệt đối không lược bỏ ý phụ, không rút gọn câu chuyện, không biến đổi giọng điệu cá nhân của người nói thành văn phong khuôn mẫu khác và không thêm ý không có trong audio.
3. **Bỏ qua đoạn không có lời nói:** Không chèn mô tả thừa kiểu `[nhạc nền]`, `[im lặng]` vào bản text đối với các đoạn chỉ có nhạc nền hoặc khoảng lặng kéo dài.
4. **Cấm chèn nội dung ngoài lời thoại:** Không thêm tiêu đề bài viết, không thêm mục *"Tóm tắt"*, không thêm nhận xét, giải thích hay lời bình của AI vào trong bản text.

## 3. Ghép Nối Chặng & Chia Đoạn Mạch Lạc

1. **Khử trùng lặp tại vùng gối (Overlap):** Khi ghép 2 chặng liên tiếp từ Rule 2, đối chiếu đoạn gối 15 giây để giữ duy nhất 1 bản câu thoại hoàn chỉnh, bảo đảm mạch văn liền lạc không mất chữ và không lặp câu.
2. **Chia đoạn rõ ràng theo mạch nói:**
   - Xuống dòng tách đoạn (cách nhau 1 dòng trống) mỗi khi người nói chuyển ý, chuyển chủ đề hoặc kết thúc một lượt nói dài (tránh tạo thành một khối chữ dính liền).
   - Với file audio nhiều người nói / phỏng vấn: tách đoạn mỗi khi đổi người nói và gắn nhãn ngắn gọn, nhất quán ở đầu lượt nói (ví dụ: `Người nói 1:`, `Người nói 2:` hoặc tên/vai trò thật nếu được nhắc rõ trong cuộc trò chuyện).

## 4. Quy Tắc Chống Bịa & Đánh Dấu Bất Định

1. **Đoạn không nghe rõ:** Nếu âm thanh bị nhiễu, rè, quá nhỏ hoặc đè giọng không thể nghe ra từ, ghi đúng nhãn `[không nghe rõ]` tại vị trí đó; tuyệt đối không tự đoán bịa câu chữ.
2. **Từ/tên riêng chưa chắc chắn:** Nếu nghe được âm nhưng không chắc chính tả (tên riêng, thương hiệu, thuật ngữ hiếm), giữ phương án gần nhất kèm dấu `[?]` ngay sau từ đó (ví dụ: `Kuroda[?]`).
3. **Gom danh sách rà soát:** Ghi lại toàn bộ cụm đã gắn `[không nghe rõ]` hoặc `[?]` (kèm câu ngữ cảnh ngắn) vào **Danh Sách Điểm Cần Rà Soát** để bàn giao cho Rule 5 báo ở khung chat (không chèn danh sách này vào file `.txt`).

## 5. Định Dạng Đầu Ra Bắt Buộc

Bàn giao sang Rule 4 và Rule 5:
- **Bản Text Thuần Đã Chuẩn Hóa:** Văn bản thuần không chứa Markdown thừa (`**`, `#`, code block) trừ nhãn người nói và dấu ngắt đoạn sạch.
- **Danh Sách Điểm Cần Rà Soát:** Danh sách các mục `[không nghe rõ]` / `[?]` cần người dùng kiểm tra lại.
