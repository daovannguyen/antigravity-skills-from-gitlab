# Rule 7: Xác Minh Toàn Vẹn & Báo Cáo Kết Quả

- **Phạm vi đơn logic:** Chỉ xác minh lại trạng thái thực tế trên đĩa sau khi thực thi (độ khớp cây thư mục, tính toàn vẹn cặp tệp `.meta`, trạng thái `.gitkeep` và `git status`) rồi tổng hợp báo cáo kết quả bằng tiếng Việt cho người dùng.
- **Đầu vào:** `ProjectProfile` (Rule 1), `ValidatedTargetTree` & `ValidationReport` (Rule 3), `MigrationPlan` (Rule 4, nếu có), `OperationLog` (Rule 5, nếu có), và `GitkeepLog` (Rule 6, nếu có).
- **Đầu ra:** Bản báo cáo tiếng Việt hoàn chỉnh gửi cho người dùng kèm cây thư mục thực tế, kết quả kiểm tra an toàn và hướng dẫn bước tiếp theo trong Unity Editor.

## 1. Danh Sách Kiểm Tra Xác Minh Hậu Thực Thi

Chỉ chạy các kiểm tra đĩa sau đây khi Bước 5 hoặc Bước 6 đã thực thi ghi đĩa (bỏ qua nếu dừng sớm ở chế độ `auditOnly` hoặc `CHẶN_UNITY_ĐANG_MỞ`):

1. **Kiểm tra độ khớp cây thư mục:**
   - Xác minh 100% đường dẫn trong `ValidatedTargetTree` đều đã tồn tại thực tế trên đĩa.
2. **Kiểm tra toàn vẹn cặp `.meta` (cho mọi mục đã di chuyển):**
   - Với mọi phần tử trong `OperationLog.movedPairs`, xác minh tại đường dẫn đích có đủ cả `<Dest>` và `<Dest>.meta` (nếu nguồn ban đầu có `.meta`), đồng thời xác minh đường dẫn nguồn cũ không còn tồn tại sót lại `<Source>.meta` mồ côi.
3. **Kiểm tra vệ sinh `.gitkeep`:**
   - Xác minh không có `.gitkeep` nằm trong `Assets/StreamingAssets/`.
   - Xác minh không có thư mục nào trong phạm vi thao tác chứa đồng thời tài sản thật và `.gitkeep` sót lại.
4. **Kiểm tra trạng thái Git (nếu `ProjectProfile.isGitRepo == true`):**
   - Chạy `git status --short` (chỉ đọc) trong phạm vi `Assets/` để xác nhận các thay đổi sạch sẽ, không có tệp rác hay xung đột bất ngờ.
   - Nếu dùng `git mv`, xác nhận Git ghi nhận rõ thao tác đổi tên/di chuyển thay vì để lại trạng thái hỏng.

## 2. Xác Định Trạng Thái Tổng Thể

Gán đúng 1 trong 4 trạng thái đầu báo cáo:
- **`HOÀN_TẤT`:** Toàn bộ thao tác thực thi và kiểm tra xác minh đều đạt 100%, không có lỗi.
- **`HOÀN_TẤT_CÓ_CẢNH_BÁO`:** Tạo/chuẩn hóa thành công nhưng có lưu ý cần người dùng tự xem thêm (ví dụ: có thư mục `Resources/` cũ, `.meta` mồ côi sẵn có, hoặc gói `ThirdParty` được giữ nguyên vị trí).
- **`CHỈ_KIỂM_TRA_HOẶC_CHỜ_DUYỆT`:** Đang ở chế độ `auditOnly`, bị chặn do `Temp/UnityLockfile`, hoặc đang chờ người dùng duyệt `MigrationPlan`.
- **`LỖI_THỰC_THI`:** Có ít nhất 1 lỗi trong `OperationLog.errors` hoặc phát hiện lệch cặp `.meta` khi xác minh.

## 3. Cấu Trúc Báo Cáo Tiếng Việt Bắt Buộc

Trình bày ngắn gọn, trực diện theo đúng 5 mục sau:

1. **Tóm tắt trạng thái:** Trạng thái tổng thể, đường dẫn dự án Unity, chế độ chạy và mô hình kiến trúc (`Type-Based` / `Hybrid / Feature-Based` / `Feature Module`).
2. **Cây thư mục kết quả (ASCII Tree):** Hiển thị cây thực tế của `Assets/_Project/` (và các nhánh liên quan vừa tạo/chỉnh sửa).
3. **Thống kê thao tác & kiểm tra an toàn:**
   - Số thư mục tạo mới / đã có sẵn.
   - Số cặp tài sản + `.meta` đã di chuyển (nếu có) và xác nhận toàn vẹn `.meta`/GUID.
   - Số `.gitkeep` đã thêm / đã dọn bỏ / ngoại lệ bỏ qua.
   - Tóm tắt kiểm tra Special Folders và `git status` (nếu có Git).
4. **Cảnh báo & hạng mục giữ nguyên (nếu có):** Liệt kê gọn các phát hiện từ `ValidationReport`, vùng gói bên thứ ba được giữ nguyên vị trí (`Assets/_Project/ThirdPartyPackages/` hoặc thư mục vendor ở gốc `Assets/`) hoặc lỗi cần xử lý tay.
5. **Bước tiếp theo trong Unity Editor:**
   - Nhắc mở (hoặc focus lại) Unity Editor để Unity tự động sinh tệp `.meta` cho các thư mục mới tạo và làm mới `AssetDatabase`.
   - Nếu vừa chạy `AUDIT_AND_MIGRATE`: nhắc kiểm tra cửa sổ **Console** không có lỗi `Missing Script` / `Missing Prefab` và kiểm tra nhanh `git diff --stat` trước khi commit.
   - Nếu chưa bật *Visible Meta Files* và *Force Text*: nhắc bật trong `Project Settings > Editor > Asset Serialization`.
