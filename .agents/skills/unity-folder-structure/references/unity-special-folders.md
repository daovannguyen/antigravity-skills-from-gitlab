# Danh Mục Unity Special Folders & Quy Tắc Ẩn Tài Sản

Tài liệu tra cứu cho [Rule 3: Kiểm Chuẩn Tên & Bảo Vệ Unity Special Folders](../rules/03-validate-naming-and-special-folders.md) và [Rule 6: Đồng Bộ & Dọn Tệp .gitkeep](../rules/06-manage-gitkeep-files.md). Nguồn chính thức: Unity Manual (*Special folder names*).

---

## 1. Bảng Unity Special Folders Bắt Buộc

| Tên thư mục | Vị trí bắt buộc | Hành vi đặc biệt của Unity | Quy tắc xử lý khi tổ chức thư mục |
| :--- | :--- | :--- | :--- |
| `StreamingAssets` | **Bắt buộc ở gốc `Assets/StreamingAssets`** (chỉ có 1 thư mục duy nhất) | Sao chép nguyên trạng (không nén) vào bản build; đọc qua `Application.streamingAssetsPath`. | **Tuyệt đối không dời vào `_Project/`** và **tuyệt đối không đặt `.gitkeep` bên trong**. |
| `Gizmos` | **Bắt buộc ở gốc `Assets/Gizmos`** | Chứa ảnh icon dùng bởi `Gizmos.DrawIcon` trong Scene View. | Giữ nguyên tại gốc `Assets/Gizmos`. |
| `Editor Default Resources` | **Bắt buộc ở gốc `Assets/Editor Default Resources`** | Chứa tài sản chỉ tải trong Editor qua `EditorGUIUtility.Load`, không đưa vào bản build. | Giữ nguyên tại gốc `Assets/Editor Default Resources`. |
| `WebGLTemplates` | **Bắt buộc ở gốc `Assets/WebGLTemplates`** | Mỗi thư mục con là một mẫu HTML/CSS cho WebGL Player Settings. | Giữ nguyên tại gốc `Assets/WebGLTemplates`. |
| `Plugins` | Khuyến nghị ở gốc `Assets/Plugins` (có thể có thư mục con theo nền tảng `Android`, `iOS`, `x86_64`) | Chứa native plugin, managed DLL; script ở đây biên dịch sớm ở pha `Assembly-CSharp-firstpass`. | Giữ ở gốc `Assets/Plugins`; không đặt tên `Plugins` cho thư mục code gameplay trong `_Project/`. |
| `Standard Assets` | Gốc `Assets/Standard Assets` | Pha biên dịch đầu tiên (`Assembly-CSharp-firstpass`), chủ yếu dùng cho gói cũ. | Không tạo mới cho dự án hiện đại; nếu đã có sẵn thì không dời vào `_Project/`. |
| `Editor` | **Bất kỳ đâu trong `Assets/`** (cho phép nhiều thư mục) | Script bên trong biên dịch vào `Assembly-CSharp-Editor`, chỉ chạy ở Editor và bị loại khỏi bản build; không gắn `MonoBehaviour` từ đây lên GameObject. | Nên đặt tại `_Project/Scripts/Editor/` hoặc `_Project/Features/<Name>/Scripts/Editor/`. |
| `Resources` | **Bất kỳ đâu trong `Assets/`** (cho phép nhiều thư mục) | Cho phép tải động qua `Resources.Load()`; **mọi tài sản bên trong đều bị đóng gói ép vào bản build** kể cả khi không sử dụng. | **Không tạo mặc định.** Khuyến nghị thay thế bằng **Addressables** (hoặc tham chiếu trực tiếp / ScriptableObject). |

---

## 2. Quy Tắc Tệp & Thư Mục Ẩn Của Unity

Trong quá trình import `Assets/`, Unity tự động bỏ qua các mục có tên đặc biệt sau:
1. **Tiền tố dấu chấm (`.`):** Mọi tệp và thư mục bắt đầu bằng `.` (ví dụ `.gitkeep`, `.DS_Store`, `.hidden/`) đều bị Unity bỏ qua, không import và không sinh `.meta`.
   - **Ngoại lệ cực kỳ quan trọng:** Bên trong `Assets/StreamingAssets/`, Unity **không** bỏ qua tệp bắt đầu bằng `.` — chúng vẫn được chép vào bản build.
2. **Hậu tố dấu ngã (`~`):** Mọi tệp và thư mục kết thúc bằng `~` (ví dụ `Docs~`, `Samples~`, `DesignNotes~`) bị Unity bỏ qua hoàn toàn khi import và biên dịch. Phù hợp khi cần giữ tài liệu thiết kế hoặc file nguồn gốc (`.psd`, `.blend`) ngay gần dự án mà không tốn thời gian reimport.
3. **Tiền tố gạch dưới (`_`):** Unity không bỏ qua thư mục bắt đầu bằng `_` (như `_Project`), nhưng do bảng mã ASCII xếp `_` đứng trước chữ cái `A–Z`, thư mục `_Project` luôn được ghim lên vị trí đầu tiên trong Project Window.

---

## 3. Lưu Ý Về `Resources/` vs. `Addressables`

- Tránh dùng `Resources/` trong dự án sản xuất vì:
  1. Làm phình dung lượng build và tăng thời gian khởi động ứng dụng do Unity đóng gói toàn bộ tài sản trong `Resources/` không phân biệt có dùng hay không.
  2. Khó quản lý bộ nhớ và không hỗ trợ cập nhật nội dung từ xa (remote content / CDN).
  3. Khi đánh dấu một tài sản nằm trong `Resources/` thành Addressable, Unity sẽ cảnh báo và tự tách nó ra khỏi `Resources/`.
- Thay vào đó, tổ chức tài sản gọn gàng trong `Assets/_Project/` rồi gom nhóm logic bằng **Addressables Groups** (theo vòng đời tải/giải phóng, Local vs. Remote, và tần suất cập nhật) hoặc **Content Directories** trên Unity 6+.

---

## 4. Lưu Ý Bảo Toàn `.meta` & Version Control

- Mọi tệp và thư mục (không ẩn) trong `Assets/` đều có 1 tệp `<ten>.meta` chứa **GUID** dùng để liên kết trong Scene, Prefab, Material và ScriptableObject.
- Luôn đảm bảo trong Unity Project Settings bật:
  - **Version Control Mode:** `Visible Meta Files`
  - **Asset Serialization Mode:** `Force Text`
- Không bao giờ đưa `Library/`, `Temp/`, `Obj/`, `Logs/`, `UserSettings/` vào Git.
