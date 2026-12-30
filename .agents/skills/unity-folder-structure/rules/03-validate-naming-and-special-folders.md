# Rule 3: Kiểm Chuẩn Tên & Bảo Vệ Unity Special Folders

- **Phạm vi đơn logic:** Chỉ đối chiếu cây thư mục hiện có và cây thư mục mục tiêu (`TargetTree`) với quy ước đặt tên Unity chuẩn và danh mục Unity Special Folders để phát hiện, hiệu chỉnh hoặc cảnh báo mọi xung đột.
- **Đầu vào:** Cây `Assets/` hiện có (từ Rule 1), `TargetTree` (từ Rule 2) và bảng tra cứu [Danh Mục Unity Special Folders](../references/unity-special-folders.md).
- **Đầu ra:** `ValidationReport` (danh sách vi phạm/cảnh báo phân mức độ), `ValidatedTargetTree` đã hiệu chỉnh sạch lỗi và trạng thái `HỢP_LỆ` hoặc `CẦN_XỬ_LÝ`.

## 1. Quy Chuẩn Đặt Tên Thư Mục Trong Unity

Áp dụng cho toàn bộ đường dẫn trong `TargetTree` và dùng làm chuẩn kiểm tra các thư mục tự làm trong `existingAssetsSnapshot`:
1. **Định dạng `PascalCase`:** Mỗi tên thư mục viết hoa chữ cái đầu từng từ (ví dụ: `ScriptableObjects`, `PlayerController`, `MainMenu`).
2. **Ngoại lệ tiền tố ghim đầu (`_`):** Chỉ dùng tiền tố `_` cho thư mục gốc dự án `Assets/_Project/` (và tùy chọn `_Core` nếu team đã dùng sẵn); không lạm dụng `_` cho mọi thư mục con gây loạn thứ tự sắp xếp.
3. **Không khoảng trắng và không dấu tiếng Việt:** Cấm dùng khoảng trắng (`Main Menu` → `MainMenu`), dấu tiếng Việt, và ký tự đặc biệt (`@`, `#`, `&`, `%`, `+`, `!`, `(`, `)`) để tránh lỗi công cụ dòng lệnh, build pipeline và Addressables.
4. **Tránh ký tự ẩn vô ý của Unity:**
   - Không đặt tên thư mục bắt đầu bằng dấu `.` (Unity tự bỏ qua khi import).
   - Không đặt tên thư mục kết thúc bằng dấu `~` (Unity bỏ qua toàn bộ nội dung khi import và biên dịch), trừ khi người dùng chủ đích tạo thư mục tài liệu/nháp không đưa vào Unity.
5. **Tên ngắn gọn, nhất quán số ít/số nhiều:** Thư mục gom theo loại tài sản dùng danh từ số nhiều nhất quán (`Scripts`, `Prefabs`, `Scenes`, `Materials`, `Textures`, `Animations`, `Shaders`); thư mục tính năng dùng danh từ rõ nghĩa (`Player`, `Combat`, `Inventory`, `UI`, `Audio`).

## 2. Kiểm Soát Unity Special Folders

Tra cứu [Danh Mục Unity Special Folders](../references/unity-special-folders.md) và kiểm tra đủ 5 quy tắc bảo vệ sau:

1. **Thư mục bắt buộc nằm trực tiếp ở gốc `Assets/`:**
   - `Assets/StreamingAssets` (duy nhất 1 thư mục trong cả dự án)
   - `Assets/Gizmos`
   - `Assets/Editor Default Resources`
   - `Assets/WebGLTemplates`
   - **Rào chắn:** Tuyệt đối không đưa các thư mục này vào trong `Assets/_Project/` (sẽ làm mất tác dụng đặc biệt của Unity). Nếu phát hiện đặt sai vị trí trong dự án cũ, ghi cảnh báo mức `LỖI_NGHIÊM_TRỌNG`.
2. **Thư mục `Editor/` (cho phép nhiều vị trí):**
   - Mọi script bên trong bất kỳ thư mục nào tên `Editor/` đều chỉ biên dịch cho Unity Editor và bị loại khỏi bản build game.
   - Đảm bảo không đặt runtime script hoặc `MonoBehaviour` vào `Editor/`, và ngược lại đặt công cụ Editor vào `Assets/_Project/Scripts/Editor/` (hoặc `Features/<Name>/Scripts/Editor/`).
3. **Cảnh báo lạm dụng thư mục `Resources/`:**
   - Không tự động tạo thư mục `Resources/` trong `TargetTree` trừ khi người dùng yêu cầu tường minh.
   - Nếu phát hiện dự án hiện tại đang có `Resources/`, ghi cảnh báo mức `KHUYẾN_NGHỊ`: mọi tài sản trong `Resources/` đều bị đóng gói ép vào bản build dù không dùng, gây phình dung lượng và xung đột khi chuyển sang Addressables.
4. **Thư mục biên dịch pha đầu (`Plugins/`, `Standard Assets/`):**
   - Giữ `Assets/Plugins/` ở gốc `Assets/` cho native plugin / managed DLL; không tạo trùng tên `Plugins` hay `Standard Assets` bên trong `Assets/_Project/` để tránh sai lệch thứ tự biên dịch (`Assembly-CSharp-firstpass`). Các gói bên thứ ba thông thường đặt trong `Assets/_Project/ThirdPartyPackages/`.
5. **Chống tạo nhánh trùng tên hoặc trùng ngữ nghĩa:**
   - Không để tồn tại song song các cặp thư mục trùng vai trò ở cùng cấp (ví dụ: `Script` vs `Scripts`, `Image` vs `Sprites`/`Textures`, `Prefab` vs `Prefabs`).

## 3. Phân Loại Kết Quả Kiểm Chuẩn

- **Tự động hiệu chỉnh trên `TargetTree`:** Nếu tên module/feature người dùng nhập có khoảng trắng hoặc sai kiểu chữ (ví dụ `player inventory`), tự chuẩn hóa thành `PlayerInventory` trong `ValidatedTargetTree` và ghi chú rõ trong báo cáo.
- **Ghi nhận vi phạm trên dự án hiện tại (nếu đang chạy `AUDIT_AND_MIGRATE`):** Phân thành 3 mức:
  - `LỖI_NGHIÊM_TRỌNG`: Sai vị trí Special Folder gốc, trùng tên khác hoa/thường gây lỗi hệ điều hành, hoặc lỗi cấu trúc ảnh hưởng biên dịch/build.
  - `CẦN_CHUẨN_HÓA`: Tài sản tự làm nằm rải rác ngoài `Assets/_Project/`, tên thư mục có khoảng trắng/dấu, hoặc thư mục trùng ngữ nghĩa.
  - `KHUYẾN_NGHỊ`: Có `Resources/` cũ, chưa chuẩn hóa chiều sâu thư mục quá 5–6 cấp.

## 4. Định Dạng Đầu Ra Bắt Buộc

Bàn giao:
- `ValidatedTargetTree`: danh sách đường dẫn mục tiêu đã sạch mọi lỗi đặt tên và xung đột Special Folders.
- `ValidationReport`: bảng các phát hiện (mức độ, đường dẫn, mô tả ngắn, hướng xử lý đề xuất).
- `validationStatus`: `HỢP_LỆ` | `CẦN_XỬ_LÝ`.
