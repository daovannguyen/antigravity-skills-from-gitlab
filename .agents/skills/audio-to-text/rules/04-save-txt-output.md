# Rule 4: Lưu File `.txt` Vào Thư Mục Con Mới An Toàn

- **Phạm vi đơn logic:** Chỉ phụ trách xác định thư mục con đích, đặt tên file `.txt` khớp tên gốc, xử lý chống ghi đè an toàn và ghi Bản Text Thuần ra đĩa.
- **Đầu vào:** Đường dẫn tuyệt đối file audio gốc + Bản Text Thuần Đã Chuẩn Hóa (từ Rule 3) + tên thư mục con đích tùy chọn (nếu người dùng có chỉ định).
- **Đầu ra:** **Kết Quả Lưu File** gồm đường dẫn tuyệt đối file `.txt` vừa ghi và trạng thái (`THÀNH_CÔNG` | `ĐỔI_TÊN_TRÁNH_GHI_ĐÈ`).

## 1. Quy Ước Thư Mục Con Mới & Đặt Tên File

1. **Vị trí thư mục con mới:** Tạo một thư mục con mới nằm ngay bên trong thư mục chứa file audio gốc (hoặc tại vị trí người dùng chỉ định rõ).
   - Tên thư mục con mặc định khi người dùng không chỉ định: `extracted_texts`.
   - Ví dụ: file âm thanh nằm tại `<thư-mục-audio>/ghi-am-01.mp3` → file text lưu tại `<thư-mục-audio>/extracted_texts/ghi-am-01.txt`.
2. **Quy ước tên file `.txt`:** Giữ nguyên phần tên gốc của file audio và đổi phần mở rộng thành `.txt`.
   - Đảm bảo mỗi file audio tương ứng đúng **1 file `.txt` riêng biệt**.

## 2. Quy Tắc Chống Ghi Đè An Toàn

1. Trước khi ghi file, kiểm tra xem file `<ten_audio_goc>.txt` đã tồn tại trong thư mục con đích hay chưa.
2. **Không tự ý ghi đè dữ liệu cũ:**
   - Nếu file đích chưa tồn tại: ghi trực tiếp bằng `write_file` (không đặt `Overwrite: true`).
   - Nếu file đích đã tồn tại (trừ khi người dùng đã yêu cầu rõ *"ghi đè file cũ"*): tự động tạo tên mới có hậu tố tăng dần `<ten_audio_goc>_1.txt`, `<ten_audio_goc>_2.txt`, ... để bảo toàn bản cũ và đánh dấu trạng thái `ĐỔI_TÊN_TRÁNH_GHI_ĐÈ`.

## 3. Quy Chuẩn Nội Dung Ghi Ra Đĩa

1. Ghi nguyên văn **Bản Text Thuần Đã Chuẩn Hóa** từ Rule 3 bằng bảng mã UTF-8 chuẩn (hỗ trợ đầy đủ dấu tiếng Việt và ký tự ngôn ngữ gốc).
2. Tuyệt đối không chỉnh sửa, di chuyển, đổi tên hay xóa file audio gốc.

## 4. Định Dạng Đầu Ra Bắt Buộc

Bàn giao **Kết Quả Lưu File** sang Rule 5:
- **File audio gốc:** `<tên file audio gốc>`
- **Đường dẫn file `.txt` đã lưu:** `<đường dẫn tuyệt đối tới file .txt>`
- **Trạng thái lưu:** `THÀNH_CÔNG` | `ĐỔI_TÊN_TRÁNH_GHI_ĐÈ`
