# Rule 4: Lập Kế Hoạch Chuẩn Hóa An Toàn File `.meta`

- **Phạm vi đơn logic:** Chỉ lập kế hoạch di chuyển và chuẩn hóa các thư mục/tài sản hiện hữu trong dự án Unity sao cho bảo toàn tuyệt đối cặp tệp `<item>` + `<item>.meta` (giữ nguyên GUID tham chiếu) và cách ly an toàn gói bên thứ ba.
- **Đầu vào:** `ProjectProfile` (từ Rule 1), `ValidatedTargetTree` và `ValidationReport` (từ Rule 3).
- **Đầu ra:** `MigrationPlan` (bảng ánh xạ cặp di chuyển kèm `.meta`, danh sách khu vực khoanh vùng giữ nguyên, phương thức thực thi an toàn) và trạng thái `ĐÃ_DUYỆT` / `CHỜ_DUYỆT_MIGRATION` / `CHẶN_UNITY_ĐANG_MỞ`.

## 1. Kiểm Tra Điều Kiện Tiên Quyết An Toàn (Hard Gate)

1. **Kiểm tra trạng thái Unity Editor:**
   - Nếu `ProjectProfile.isUnityEditorOpen == true` (`Temp/UnityLockfile` tồn tại):
     - **Tuyệt đối không cho phép thực thi di chuyển trên filesystem.**
     - Vẫn lập xong bảng `MigrationPlan` để người dùng tham khảo, nhưng gán trạng thái `CHẶN_UNITY_ĐANG_MỞ` kèm 2 lựa chọn rõ ràng:
       - *Phương án A (Khuyên dùng cho di chuyển nhiều):* Đóng hoàn toàn Unity Editor, sau đó xác nhận để agent thực thi di chuyển cặp `.meta`.
       - *Phương án B (Giữ Unity mở):* Người dùng tự kéo-thả thư mục trực tiếp bên trong Unity Project Window theo bảng ánh xạ trong `MigrationPlan`.
2. **Cảnh báo trạng thái Git chưa sạch:**
   - Nếu `ProjectProfile.isGitRepo == true` và `ProjectProfile.hasDirtyAssets == true`: ghi cảnh báo nổi bật khuyến nghị commit hoặc stash trước khi di chuyển hàng loạt để dễ hoàn tác nếu cần.

## 2. Nguyên Tắc Phân Loại Tài Sản Nội Bộ vs. Gói Bên Thứ Ba

Trước khi xếp bất kỳ thư mục/tệp nào vào danh sách di chuyển, phân loại chặt chẽ thành 3 nhóm:

1. **Nhóm A — Tài sản tự phát triển (Được phép lập kế hoạch gom vào `Assets/_Project/`):**
   - Các thư mục/tệp do dự án tự tạo đang nằm rời ngoài `Assets/_Project/` (ví dụ: `Assets/Scripts`, `Assets/Prefabs`, `Assets/Scenes`, `Assets/Art`, `Assets/Audio`, `Assets/Materials`, `Assets/Animations`).
2. **Nhóm B — Unity Special Folders cố định gốc (TUYỆT ĐỐI GIỮ NGUYÊN VỊ TRÍ):**
   - `Assets/StreamingAssets`, `Assets/Gizmos`, `Assets/Editor Default Resources`, `Assets/WebGLTemplates`, `Assets/Plugins`, `Assets/Standard Assets`.
   - Ngoại lệ duy nhất: nếu một Special Folder gốc đang bị đặt nhầm sâu bên trong thư mục con (được Rule 3 gắn `LỖI_NGHIÊM_TRỌNG`), mới đề xuất đưa về đúng gốc `Assets/` kèm cảnh báo kiểm tra lại đường dẫn trong code.
3. **Nhóm C — Gói bên thứ ba / Asset Store / SDK (KHOANH VÙNG MẶC ĐỊNH — KHÔNG TỰ Ý DI CHUYỂN):**
   - Các thư mục do package bên ngoài sinh ra (ví dụ: `TextMesh Pro`, `Demigiant`, `Odin`, `Cinemachine`, `DOTween`, `ProCore`, các thư mục vendor...).
   - **Quy tắc mặc định:** Giữ nguyên tại vị trí gốc để tránh phá vỡ đường dẫn cứng (hardcoded path) nội bộ hoặc gây nhân đôi thư mục khi cập nhật từ Asset Store; chỉ đề xuất di chuyển vào `Assets/_Project/ThirdPartyPackages/` khi người dùng yêu cầu tường minh và xác nhận đã hiểu rủi ro.

## 3. Quy Tắc Ánh Xạ Di Chuyển Bảo Toàn `.meta` & GUID

Mọi dòng trong bảng di chuyển phải tuân thủ nghiêm ngặt 4 quy tắc:
1. **Di chuyển theo cặp nguyên tử:**
   - Di chuyển cả thư mục nguyên khối (đích chưa tồn tại): ánh xạ cặp `SourceDir → DestDir` **và** `SourceDir.meta → DestDir.meta`. (Các tệp con bên trong tự mang theo `.meta` tương ứng.)
   - Gộp nội dung vào thư mục đích đã tồn tại (merge): ánh xạ từng phần tử con `SourceDir/<child>` + `SourceDir/<child>.meta` sang `DestDir/<child>` + `DestDir/<child>.meta`; sau cùng mới đánh dấu dọn thư mục nguồn rỗng `SourceDir` + `SourceDir.meta`.
2. **Kiểm tra xung đột tên ở đích:** Nếu ở đích đã tồn tại tệp trùng tên, **không ghi đè**; đánh dấu mục đó là `XUNG_ĐỘT_CẦN_CHỌN_TAY` để người dùng quyết định.
3. **Phát hiện `.meta` mồ côi hoặc thiếu `.meta`:**
   - Nếu phát hiện tệp `<name>.meta` không còn tệp/thư mục gốc tương ứng, hoặc tài sản chưa có `.meta`, ghi rõ vào mục cảnh báo (không tự ý xóa ngầm `.meta` mồ côi nếu chưa có xác nhận).
4. **Chọn phương thức di chuyển chuẩn:**
   - Dự án có Git và tài sản đã được Git theo dõi (`git ls-files`): chỉ định `GIT_MV` (giữ nguyên lịch sử Git cho cả tài sản và `.meta`).
   - Tài sản chưa được Git theo dõi hoặc dự án không dùng Git: chỉ định `OS_MV_PAIR` (di chuyển đồng thời cả cặp tệp qua shell).
   - Đổi tên chỉ khác chữ hoa/thường trên hệ điều hành không phân biệt hoa/thường (Windows/macOS, ví dụ `scripts` → `Scripts`): bắt buộc đánh dấu `TWO_STEP_CASE_RENAME` (qua tên tạm trung gian cho cả thư mục lẫn `.meta`).

## 4. Trình Bày Kế Hoạch & Dừng Chờ Phê Duyệt

- Nếu `ProjectProfile.auditOnly == true`: gán trạng thái `CHỈ_KIỂM_TRA` và chuyển thẳng sang Rule 7.
- Nếu có ít nhất 1 thao tác di chuyển/đổi tên tài sản hiện hữu và chưa bị `CHẶN_UNITY_ĐANG_MỞ`:
  - Hiển thị bảng `MigrationPlan` ngắn gọn, rõ ràng gồm: `Loại thao tác` | `Nguồn (+ .meta)` | `Đích (+ .meta)` | `Phương thức` | `Ghi chú`.
  - Liệt kê riêng danh sách thư mục Nhóm B & Nhóm C được giữ nguyên.
  - Gán trạng thái `CHỜ_DUYỆT_MIGRATION` và **dừng chờ người dùng xác nhận** trước khi chuyển sang Rule 5.
