# Rule 1: Khảo Sát Dự Án Unity & Chốt Chế Độ

- **Phạm vi đơn logic:** Chỉ khảo sát thư mục workspace hiện tại để xác thực dự án Unity, kiểm tra trạng thái Git và khóa Unity Editor (`Temp/UnityLockfile`), thu thập cây `Assets/` hiện có và xác định chế độ thực thi phù hợp.
- **Đầu vào:** Đường dẫn workspace đích và yêu cầu ban đầu của người dùng.
- **Đầu ra:** Hồ sơ khảo sát `ProjectProfile` (gốc Unity, thông tin ngữ cảnh dự án, trạng thái Git, trạng thái khóa Unity Editor, cây `Assets/` hiện có, chế độ thực thi đã chốt) kèm trạng thái `SẴN_SÀNG` hoặc `DỪNG_HỎI`.

## 1. Xác Thực Thư Mục Gốc Dự Án Unity

Kiểm tra workspace đích (hoặc thư mục con người dùng chỉ định) theo 3 dấu hiệu nhận diện chuẩn của dự án Unity:
1. Thư mục `Assets/`
2. Thư mục `ProjectSettings/` (đặc biệt là `ProjectSettings/ProjectVersion.txt` và `ProjectSettings/EditorSettings.asset` nếu có)
3. Thư mục `Packages/` (`Packages/manifest.json`)

### Phân loại trạng thái thư mục đích:
- **Dự án Unity đầy đủ:** Có đủ `Assets/` và `ProjectSettings/`. Ghi nhận phiên bản Unity từ `ProjectVersion.txt` (nếu có) và nhận diện nhanh ngữ cảnh 2D/3D/URP/HDRP từ `Packages/manifest.json` để làm đầu vào tham khảo cho bước chọn kiến trúc.
- **Thư mục Unity chưa khởi tạo đầy đủ (chỉ có `Assets/` hoặc thư mục trống):** Không tự ý ghi đè hay đoán bừa vị trí. Trả trạng thái `DỪNG_HỎI` để xác nhận với người dùng có muốn tạo trước cây `Assets/_Project/` ngay tại thư mục này hay trỏ tới đường dẫn dự án Unity khác.
- **Workspace có nhiều dự án Unity con:** Liệt kê các thư mục dự án Unity tìm thấy và trả trạng thái `DỪNG_HỎI` để người dùng chọn đúng thư mục gốc cần thao tác.

## 2. Kiểm Tra Khóa Unity Editor & Trạng Thái Git

1. **Kiểm tra Unity Editor đang mở:**
   - Kiểm tra sự tồn tại của tệp `Temp/UnityLockfile` tại thư mục gốc dự án Unity.
   - Ghi nhận cờ `isUnityEditorOpen = true` nếu tệp tồn tại, ngược lại `false`.
2. **Kiểm tra Git repository:**
   - Kiểm tra xem thư mục dự án có nằm trong một Git repository hay không (`git rev-parse --is-inside-work-tree`).
   - Nếu có Git, ghi nhận thêm có thay đổi chưa commit (`git status --porcelain`) trong `Assets/` hay không để cảnh báo ở bước chuẩn hóa dự án có sẵn.
3. **Kiểm tra chế độ Serialization (chỉ đọc, không sửa):**
   - Nếu tồn tại `ProjectSettings/EditorSettings.asset`, kiểm tra nhanh dự án có bật *Visible Meta Files* và *Force Text* hay không để ghi chú khuyến nghị nếu cần.

## 3. Quét Cây Thư Mục `Assets/` Hiện Tại

- Liệt kê cấu trúc thư mục hiện có bên trong `Assets/` (tối thiểu 2–3 cấp sâu) cùng sự hiện diện của:
  - `Assets/_Project/` (đã có sẵn hay chưa)
  - Các thư mục tài sản rời ở cấp 1 của `Assets/` (như `Scripts`, `Prefabs`, `Scenes`, `Art`...)
  - Các thư mục gói bên thứ ba / SDK (ví dụ `Assets/_Project/ThirdPartyPackages/`, `Assets/Plugins/`, `Assets/ThirdParty/`, `TextMesh Pro`, `Demigiant`...)
  - Các Unity Special Folders (`Editor`, `Resources`, `StreamingAssets`, `Gizmos`, `Editor Default Resources`, `WebGLTemplates`, `Standard Assets`)
  - Đếm sơ bộ có tệp `.meta` hiện hữu trong `Assets/` hay không.

## 4. Xác Định Chế Độ Thực Thi

Phân loại yêu cầu vào đúng 1 trong 3 chế độ:
1. **`SCAFFOLD_NEW` (Khởi tạo cấu trúc mới):** Dự án mới, chưa có `Assets/_Project/` và không có tài sản tự làm rời rạc cần dọn, hoặc người dùng yêu cầu tạo khung thư mục mới từ đầu.
2. **`SCAFFOLD_MODULE` (Thêm module/feature mới):** Dự án đã có `Assets/_Project/` và người dùng yêu cầu tạo thêm cấu trúc cho một tính năng/module cụ thể (ví dụ: `Inventory`, `Combat`, `Dialogue`).
3. **`AUDIT_AND_MIGRATE` (Kiểm tra & chuẩn hóa dự án có sẵn):** Dự án đã có nhiều thư mục/tài sản cũ nằm rải rác hoặc người dùng yêu cầu rà soát, dọn dẹp, gom về chuẩn `Assets/_Project/`.
   - Ghi chú thêm cờ `auditOnly = true` nếu người dùng chỉ muốn kiểm tra và xem đề xuất, chưa muốn sửa đĩa.

## 5. Điểm Dừng Hỏi Làm Rõ (Nếu Thiếu Thông Tin Quyết Định)

Chỉ dừng hỏi tối đa `1–2` câu gọn (trạng thái `DỪNG_HỎI`) khi gặp 1 trong các trường hợp:
- Không xác định được thư mục gốc Unity.
- Người dùng chưa nói rõ tên Feature/Module khi chạy chế độ `SCAFFOLD_MODULE`.
- Dự án đã có nhiều tài sản ở `Assets/` nhưng yêu cầu mơ hồ giữa "chỉ tạo thêm `Assets/_Project/` mới" với "kiểm tra và gom luôn tài sản cũ vào `Assets/_Project/`".

## 6. Định Dạng Đầu Ra Bắt Buộc

Bàn giao đối tượng ngữ cảnh `ProjectProfile` gồm:
- `unityRoot`: đường dẫn gốc dự án Unity.
- `unityContext`: phiên bản Unity & gói chính nhận diện được (2D/3D/URP/HDRP/UI nếu có).
- `isGitRepo` & `hasDirtyAssets`: trạng thái Git hiện tại.
- `isUnityEditorOpen`: `true` / `false` (theo `Temp/UnityLockfile`).
- `existingAssetsSnapshot`: tóm tắt cây thư mục hiện có trong `Assets/` và trạng thái `.meta`.
- `mode`: `SCAFFOLD_NEW` | `SCAFFOLD_MODULE` | `AUDIT_AND_MIGRATE` (kèm `auditOnly` nếu có).
- `status`: `SẴN_SÀNG` | `DỪNG_HỎI`.
