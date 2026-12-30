# Always 2x Video (TikTok, YouTube, Facebook)

Chromium Browser Extension (Manifest V3, thuần Vanilla JS, không cần bước build) giúp tự động phát video ở tốc độ **2x** trên **TikTok**, **YouTube** và **Facebook**, kèm nút bật/tắt nhanh toàn cục 1 chạm.

## Tính năng chính

- **Tự động 2x trên 3 nền tảng:**
  - **TikTok:** Mọi trang trên `tiktok.com` (For You, Following, Profile, Search, trang video chi tiết...).
  - **YouTube:** Video thường (`/watch`) và YouTube Shorts (`/shorts`).
  - **Facebook:** News Feed, Watch và Reels.
- **Bật/tắt 1 chạm toàn cục:** Bấm trực tiếp vào icon extension trên thanh công cụ để chuyển đổi giữa:
  - **BẬT (`2x` — badge xanh lá):** Ép mọi video về tốc độ `2x`.
  - **TẮT (`OFF` — badge xám):** Trả mọi video đang mở về tốc độ `1x`.
- **Đồng bộ & lưu bền vững:** Trạng thái bật/tắt áp dụng tức thời cho tất cả các tab đang mở của 3 trang và được lưu qua `chrome.storage.local` sau khi khởi động lại trình duyệt.
- **Chống nền tảng tự reset tốc độ & nhẹ CPU:** Sử dụng cơ chế event-driven (`play`, `playing`, `loadedmetadata`, `durationchange`, `ratechange`) kết hợp `MutationObserver` (không dùng `setInterval` polling nặng) để hỗ trợ mượt SPA navigation và feed vô hạn mà không cần F5.
- **Tự động bỏ qua livestream:** Giữ nguyên tốc độ `1x` cho TikTok Live, YouTube Live và Facebook Live để tránh giật/buffering ở điểm phát trực tiếp.
- **Quyền tối thiểu:** Chỉ xin quyền `storage` và giới hạn chạy đúng trên 3 domain mục tiêu.

## Hướng dẫn cài đặt (Load unpacked)

Áp dụng cho **Chrome**, **Edge**, **Brave**, **Cốc Cốc**, **Arc** và các trình duyệt nhân Chromium khác:

1. Mở trang quản lý tiện ích của trình duyệt:
   - Chrome / Brave / Cốc Cốc / Arc: nhập `chrome://extensions` vào thanh địa chỉ rồi nhấn Enter.
   - Microsoft Edge: nhập `edge://extensions` vào thanh địa chỉ rồi nhấn Enter.
2. Bật công tắc **Developer mode** (Chế độ dành cho nhà phát triển) ở góc trên bên phải (hoặc bên trái trên Edge).
3. Bấm nút **Load unpacked** (Tải tiện ích đã giải nén).
4. Chọn thư mục `video-2x-extension` (thư mục chứa file `manifest.json`).
5. *(Khuyên dùng)* Bấm biểu tượng mảnh ghép Extensions trên thanh công cụ và **Ghim (Pin)** extension **Always 2x Video** ra ngoài để theo dõi badge `2x`/`OFF` và bật/tắt nhanh chỉ bằng 1 click.

## Cách sử dụng

- Khi cài mới, extension mặc định ở trạng thái **BẬT (`2x`)**.
- Mở TikTok, YouTube hoặc Facebook: mọi video (trừ livestream) sẽ tự động chạy ở tốc độ `2x` kể cả khi bạn lướt sang video mới.
- Muốn xem lại ở tốc độ `1x`: bấm vào icon extension trên thanh công cụ (badge chuyển sang `OFF`). Bấm thêm lần nữa để bật lại `2x`.

## Ghi chú các lựa chọn kỹ thuật mặc định

- **Mặc định khi cài mới:** BẬT (`2x`), màu badge BẬT là xanh lá (`#16A34A`) và TẮT là xám (`#6B7280`).
- **Ưu tiên ép `2x` tuyệt đối khi đang BẬT:** Khi extension đang BẬT, mọi sự kiện thay đổi tốc độ trên player (kể cả tự chỉnh tay hay do nền tảng tự reset) sẽ được đưa về `2x` ngay lập tức. Khi muốn xem `1x`, hãy bấm icon extension để chuyển sang `OFF`.
- **Phạm vi `all_frames: true`:** Áp dụng trong các iframe thuộc 3 domain mục tiêu; không can thiệp video nhúng trên các trang web bên thứ ba để tuân thủ nguyên tắc quyền tối thiểu (không xin `<all_urls>`).
- **Nhận diện livestream:** Kết hợp kiểm tra chuẩn HTML5 `video.duration === Infinity` với tín hiệu URL/DOM an toàn của từng nền tảng (`.ytp-live` trên YouTube, `/live` và `data-e2e` trên TikTok, `/live` và nhãn `Live`/`Trực tiếp` trong phạm vi player gần nhất trên Facebook).
- **Quảng cáo phát trước video (ví dụ trên YouTube):** Xử lý chung ở tốc độ `2x` khi đang BẬT giống video thường, không can thiệp chặn quảng cáo.
