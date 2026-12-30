---
name: unity-folder-structure
description: >-
  Designs, scaffolds, audits, and safely reorganizes Unity project folder
  structures under Assets/_Project/ with adaptive Type-based and Hybrid
  Feature-based layouts, Unity Special Folders protection, GUID/.meta-safe
  migration planning, and automatic .gitkeep management for empty leaf
  directories. Use when the user asks to "tạo cấu trúc folder Unity",
  "tạo folder Unity", "tổ chức thư mục Unity", "chuẩn hóa dự án Unity",
  "setup Unity folder structure", "scaffold Unity folders", or add a new
  Unity feature module folder tree. Do not use for writing Unity C# gameplay
  logic, debugging shaders/rendering, configuring CI/CD builds, or installing
  Unity Package Manager dependencies.
---

# Unity Folder Structure — Thiết Lập & Chuẩn Hóa Cấu Trúc Thư Mục Unity

`unity-folder-structure` giúp thiết kế, khởi tạo mới và kiểm tra/chuẩn hóa cấu trúc thư mục dự án Unity dưới gốc `Assets/_Project/`, linh hoạt giữa mô hình **Type-Based** (dự án nhỏ/vừa) và **Hybrid / Feature-Based** (dự án vừa/lớn), bảo vệ toàn vẹn Unity Special Folders cùng cặp tệp `.meta`/GUID, và tự động đồng bộ `.gitkeep` cho các thư mục lá rỗng. Quy trình gồm **7 file rule nguyên tử** trong `./rules/`, thực thi theo thứ tự DAG từ `01 → 07`.

## Rào Chắn Cứng (Hard Guardrails)

1. **Không bao giờ tách rời tài sản và tệp `.meta`:** Mọi thao tác di chuyển hoặc đổi tên tệp/thư mục đã có `.meta` bắt buộc phải thực hiện đồng thời theo cặp `<item>` và `<item>.meta`. Tuyệt đối không chỉnh sửa tay GUID bên trong tệp `.meta`.
2. **Chặn di chuyển ngoài Editor khi Unity đang mở:** Nếu phát hiện tệp khóa `Temp/UnityLockfile`, tuyệt đối không chạy lệnh di chuyển/đổi tên tài sản hiện hữu trên hệ thống tệp; dừng lại yêu cầu người dùng đóng Unity Editor trước (hoặc thao tác kéo-thả trực tiếp trong Unity Project Window).
3. **Bắt buộc xác nhận trước khi tổ chức lại dự án có sẵn:** Mọi thao tác di chuyển/gộp tài sản hiện hữu (chế độ `AUDIT_AND_MIGRATE`) chỉ được thực thi sau khi trình bày rõ `MigrationPlan` và nhận xác nhận từ người dùng.
4. **Không tùy tiện di chuyển gói bên thứ ba và Unity Special Folders cố định gốc:** Giữ nguyên các thư mục đặc biệt bắt buộc ở gốc `Assets/` (`StreamingAssets`, `Gizmos`, `Editor Default Resources`, `WebGLTemplates`) và không tự ý di chuyển thư mục gói Asset Store / SDK đã import nếu có nguy cơ vỡ đường dẫn tham chiếu nội bộ.
5. **Không đặt `.gitkeep` trong `Assets/StreamingAssets/`:** Unity không bỏ qua tệp bắt đầu bằng dấu `.` bên trong `StreamingAssets`; tuyệt đối loại trừ thư mục này khỏi bước thêm `.gitkeep`.
6. **Không xóa dữ liệu tài sản:** Tuyệt đối không xóa tệp tài sản thật của người dùng; chỉ xóa thư mục nguồn sau khi đã kiểm tra chắc chắn thư mục đó hoàn toàn trống rỗng.

---

## Nguyên Tắc Điều Phối Theo Chế Độ

- **Chế độ tạo mới (`SCAFFOLD_NEW` hoặc `SCAFFOLD_MODULE`):** Khi dự án chưa có tài sản cần di chuyển, chạy `01 → 02 → 03`, **bỏ qua Bước 4**, rồi chạy tiếp `05 → 06 → 07`. Có thể thực thi thẳng sau khi chốt mô hình nếu không gây ghi đè.
- **Chế độ kiểm tra & chuẩn hóa (`AUDIT_AND_MIGRATE`):** Chạy đủ `01 → 07`. Nếu người dùng chỉ yêu cầu *"kiểm tra / audit thử, chưa sửa"*, dừng sau Bước 4 và chuyển thẳng sang Bước 7 để xuất báo cáo kiểm tra kèm kế hoạch đề xuất.

---

## Quy Trình Thực Thi Tuần Tự (`01 → 07`)

### Bước 1: Khảo sát dự án Unity, Git & chốt chế độ chạy
- Đọc và thực thi đầy đủ [Rule 1: Khảo Sát Dự Án Unity & Chốt Chế Độ](./rules/01-inspect-unity-project.md).
- **Đầu ra bàn giao:** `ProjectProfile` (đường dẫn gốc Unity, trạng thái Git, trạng thái `Temp/UnityLockfile`, cây `Assets/` hiện tại, chế độ thực thi) và trạng thái `SẴN_SÀNG` hoặc `DỪNG_HỎI`.

### Bước 2: Chọn mô hình kiến trúc & thiết kế cây thư mục mục tiêu
- Đọc và thực thi đầy đủ [Rule 2: Chọn Kiến Trúc & Thiết Kế Cây Thư Mục](./rules/02-select-folder-architecture.md) (tra cứu chi tiết tại [Mẫu Cây Thư Mục Chuẩn](./references/folder-presets.md)).
- **Đầu ra bàn giao:** `TargetTree` (mô hình `Type-Based` / `Hybrid / Feature-Based` / `Feature Module` kèm danh sách đường dẫn mục tiêu dưới `Assets/_Project/`).

### Bước 3: Kiểm chuẩn quy ước đặt tên & bảo vệ Unity Special Folders
- Đọc và thực thi đầy đủ [Rule 3: Kiểm Chuẩn Tên & Bảo Vệ Unity Special Folders](./rules/03-validate-naming-and-special-folders.md) (tra cứu tại [Danh Mục Unity Special Folders](./references/unity-special-folders.md)).
- **Đầu ra bàn giao:** `ValidationReport` và `ValidatedTargetTree` đã loại bỏ mọi xung đột tên/vị trí Special Folder.

### Bước 4: Lập kế hoạch di chuyển bảo toàn `.meta` / GUID *(Chỉ chạy khi có tài sản cần chuẩn hóa)*
- Đọc và thực thi đầy đủ [Rule 4: Lập Kế Hoạch Chuẩn Hóa An Toàn File .meta](./rules/04-plan-meta-safe-migration.md).
- **Đầu ra bàn giao:** `MigrationPlan` kèm trạng thái `ĐÃ_DUYỆT`, `CHỜ_DUYỆT_MIGRATION`, hoặc `CHẶN_UNITY_ĐANG_MỞ`. Nếu bị chặn hoặc chờ duyệt, dừng lại trình bày rõ cho người dùng trước khi qua Bước 5.

### Bước 5: Thực thi tạo thư mục mới & di chuyển cặp tài sản + `.meta`
- Đọc và thực thi đầy đủ [Rule 5: Thực Thi Tạo Thư Mục & Di Chuyển Cặp .meta](./rules/05-execute-folder-operations.md).
- **Đầu ra bàn giao:** `OperationLog` (danh sách thư mục đã tạo mới, đã tồn tại sẵn, các cặp `<item>` + `<item>.meta` đã di chuyển và lỗi nếu có).

### Bước 6: Đồng bộ `.gitkeep` cho thư mục lá rỗng & dọn `.gitkeep` thừa
- Đọc và thực thi đầy đủ [Rule 6: Đồng Bộ & Dọn Tệp .gitkeep](./rules/06-manage-gitkeep-files.md).
- **Đầu ra bàn giao:** `GitkeepLog` (danh sách `.gitkeep` đã tạo mới, đã giữ nguyên, đã dọn bỏ và thư mục ngoại lệ đã bỏ qua).

### Bước 7: Xác minh hậu thực thi & xuất báo cáo tiếng Việt (Luôn chạy ở điểm kết thúc)
- Đọc và thực thi đầy đủ [Rule 7: Xác Minh Toàn Vẹn & Báo Cáo Kết Quả](./rules/07-verify-and-report-structure.md).
- **Đầu ra bàn giao:** Báo cáo kết quả đầy đủ (trạng thái chung, cây thư mục thực tế, kiểm tra `.meta`/GUID & Git, cùng hướng dẫn mở lại Unity Editor để đồng bộ AssetDatabase).
