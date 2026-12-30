# Rule 2: Chọn Kiến Trúc & Thiết Kế Cây Thư Mục

- **Phạm vi đơn logic:** Chỉ lựa chọn mô hình tổ chức thư mục phù hợp với quy mô/thể loại dự án Unity (`Type-Based`, `Hybrid / Feature-Based`, hoặc bổ sung `Feature Module`) và tổng hợp danh sách đường dẫn cây thư mục mục tiêu dưới gốc `Assets/_Project/`.
- **Đầu vào:** `ProjectProfile` (từ Rule 1) và tài liệu tra cứu [Mẫu Cây Thư Mục Chuẩn](../references/folder-presets.md).
- **Đầu ra:** `TargetTree` gồm mô hình đã chọn, lý do ngắn gọn và danh sách đầy đủ các đường dẫn thư mục mục tiêu.

## 1. Nguyên Tắc Gốc Bắt Buộc

1. **Cố định gốc dự án `Assets/_Project/`:** Toàn bộ tài sản, mã nguồn do team phát triển và khu vực gói bên thứ ba (`Assets/_Project/ThirdPartyPackages/`) đều gom gọn dưới `Assets/_Project/` để luôn ghim ở đầu Project Window.
2. **Tách biệt gói bên thứ ba trong `_Project`:** Đặt khu vực gói bên thứ ba tại `Assets/_Project/ThirdPartyPackages/` để tách bạch với tài sản tự phát triển; vẫn giữ nguyên Unity Special Folder `Assets/Plugins/` ở gốc `Assets/` cho thư viện DLL và native plugin biên dịch pha đầu.
3. **Không nhồi thư mục thừa không dùng:** Chỉ đưa vào cây mục tiêu các nhánh phù hợp với thể loại dự án (ví dụ: dự án 2D không cần tạo `Art/Models/` và `Art/Materials/` nếu không sử dụng 3D; dự án không dùng multiplayer không tạo `Features/Networking/`).

## 2. Ma Trận Chọn Mô Hình Tổ Chức

Đọc [Mẫu Cây Thư Mục Chuẩn](../references/folder-presets.md) và chọn đúng 1 mô hình theo ưu tiên sau:

| Điều kiện dự án | Mô hình chọn | Căn cứ áp dụng |
| :--- | :--- | :--- |
| Người dùng chỉ định rõ `Type-Based` hoặc `Feature-Based` / `Hybrid` | Theo yêu cầu người dùng | Tôn trọng lựa chọn tường minh của người dùng. |
| Chế độ `SCAFFOLD_MODULE` (thêm tính năng mới) | `Feature Module` | Thêm nhánh `Assets/_Project/Features/<FeatureName>/` (hoặc khớp đúng cấu trúc hiện có trong `Assets/_Project/` nếu dự án đang dùng `Type-Based`). |
| Game Jam, Prototype, dự án nhỏ/vừa, solo hoặc nhóm 1–3 người, ít hệ thống độc lập | **`Type-Based`** | Dễ tìm theo định dạng tài sản, không tạo tầng lồng quá sâu gây thừa thãi. |
| Dự án vừa–lớn, phát triển dài hạn, nhiều thành viên cùng sửa song song, hoặc định hướng tách Assembly Definition (`.asmdef`) theo module | **`Hybrid / Feature-Based`** | Cô lập từng tính năng trong `Features/<FeatureName>/` để giảm xung đột Git merge, tách `Core/` (hoặc `Shared/`) cho thành phần dùng chung. |

### Trường hợp không rõ quy mô dự án:
- Nếu `ProjectProfile` và yêu cầu ban đầu chưa đủ căn cứ phân biệt giữa `Type-Based` và `Hybrid / Feature-Based`, hỏi ngắn 1 câu duy nhất để người dùng chốt mô hình trước khi ghép cây mục tiêu (gợi ý mặc định `Type-Based` cho dự án nhỏ/vừa và `Hybrid / Feature-Based` cho dự án trung/lớn).

## 3. Tùy Biến Cây Thư Mục Theo Ngữ Cảnh Dự Án

Dựa trên `unityContext` trong `ProjectProfile` và mô tả của người dùng, tinh chỉnh bộ thư mục lấy từ [Mẫu Cây Thư Mục Chuẩn](../references/folder-presets.md):
1. **Dự án 2D:** Trong `Art/` ưu tiên `Sprites/`, `Tilemaps/`, `Animations/`, `Materials/`, `Shaders/`, `Fonts/`; lược bỏ `Models/` và `Meshes/` trừ khi làm 2.5D.
2. **Dự án 3D:** Trong `Art/` dùng đầy đủ `Models/`, `Materials/`, `Textures/`, `Animations/`, `Shaders/`, `VFX/`, `Fonts/`.
3. **Dự án URP / HDRP:** Bổ sung `Assets/_Project/Settings/Rendering/` (hoặc `Settings/`) để chứa Pipeline Asset, Renderer Data và Volume Profiles.
4. **Dự án có ScriptableObjects / Data-driven:** Giữ nhánh `ScriptableObjects/` (ở `Type-Based`) hoặc `Data/` (trong từng Feature ở `Hybrid / Feature-Based`).
5. **Dự án đã có một phần cấu trúc `Assets/_Project/`:** Hòa nhập tôn trọng các nhánh hợp lệ sẵn có, chỉ bổ sung nhánh còn thiếu thay vì tạo song song hai nhánh trùng nghĩa (ví dụ không tạo thêm `SFX/` nếu dự án đã dùng `Audio/SFX/`).

## 4. Định Dạng Đầu Ra Bắt Buộc

Bàn giao `TargetTree` gồm:
- `architecture`: `TYPE_BASED` | `HYBRID_FEATURE_BASED` | `FEATURE_MODULE`.
- `selectionReason`: 1–2 câu giải thích lý do chọn mô hình và các tùy biến 2D/3D/URP đã áp dụng.
- `targetDirectories`: danh sách phẳng các đường dẫn thư mục chuẩn hóa dạng POSIX tương đối từ gốc dự án (ví dụ: `Assets/_Project/Scripts/Runtime`, `Assets/_Project/Prefabs/UI`, ...).
