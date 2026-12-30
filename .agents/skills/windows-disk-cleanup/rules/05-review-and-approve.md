# Rule 5: Báo Cáo Dry-Run & Duyệt Từng Nhóm

- **Phạm vi đơn logic:** Chỉ phụ trách hợp nhất và trình bày báo cáo Dry-run minh bạch (cả rác Windows và mục `.gitignore` theo từng repo) kèm các cảnh báo ngữ cảnh bắt buộc, sau đó thu nhận phê duyệt tường minh từng nhóm/repo cùng chế độ xóa trước khi thực thi.
- **Đầu vào:** `Bảng Kết Quả Quét Rác Windows` (từ Rule 3) + `Bảng Kết Quả Quét Mục .gitignore` (từ Rule 4) + cờ `DriveLetter`, `DriveType`, `RecycleBinSupported`, `IsAdmin` từ `Hồ Sơ Ổ Đĩa Mục Tiêu`.
- **Đầu ra:** `Danh Sách Nhóm Đã Được Phê Duyệt` kèm chế độ xóa tường minh (`RecycleBin` mặc định hoặc `Permanent`) — hoặc trạng thái `HỦY_BỎ` / `Ổ_ĐĨA_ĐÃ_SẠCH` để dừng an toàn.

## 1. Xử Lý Trường Hợp Ổ Đĩa Đã Sạch

Nếu cả hai bảng kết quả từ Rule 3 và Rule 4 đều không có mục hợp lệ nào lớn hơn `0 B`, thông báo ngắn gọn rằng ổ `<DriveLetter>:` không có rác hệ thống/ứng dụng hay mục `.gitignore` đáng kể (kèm danh sách vùng đã kiểm tra) và **kết thúc quy trình ngay**.

## 2. Trình Bày Báo Cáo Dry-Run Hợp Nhất & Cảnh Báo Bắt Buộc

Hiển thị tóm tắt ổ đĩa (`<DriveLetter>:`, vai trò `OS_DRIVE`/`DATA_DRIVE`, dung lượng trống hiện tại, tổng dung lượng rác ước tính tách riêng phần **Rác Windows** và phần **Mục `.gitignore`**), hiển thị đầy đủ hai bảng kết quả (nếu có dữ liệu), và đính kèm các cảnh báo khớp ngữ cảnh thực tế:

1. **Cảnh báo ổ rời USB / ổ mạng (`RecycleBinSupported = False`):**
   - Nêu nổi bật rằng Windows **không hỗ trợ Thùng rác** trên ổ Removable/Network — nếu xác nhận dọn, toàn bộ mục được chọn sẽ bị **xóa vĩnh viễn và không thể khôi phục qua Thùng rác**.
2. **Cảnh báo nhóm Thùng rác (`<Drive>:\$Recycle.Bin`):**
   - Nêu rõ `Clear-RecycleBin -DriveLetter <Drive>` là **xóa vĩnh viễn** các tệp đang nằm sẵn trong Thùng rác của đúng ổ `<Drive>:`.
3. **Cảnh báo nhóm cần quyền Administrator (`IsAdmin = False`):**
   - Tách rõ nhóm dọn được ngay bằng quyền hiện tại với nhóm cần chạy phiên PowerShell Administrator (hoặc bỏ qua trong lượt này).
4. **Cảnh báo theo đặc thù tệp rác Windows:**
   - Nhắc đóng trình duyệt/ứng dụng liên quan (`Chrome`, `Edge`, `Steam`, `Adobe`, `Teams`...) để giảm tệp bị khóa (`in use`).
   - Nếu có `GPU Shader Cache`: ghi chú game có thể khựng nhẹ ở lần mở đầu tiên khi tạo lại shader; nếu có `C:\NVIDIA` / `C:\AMD`: nhắc đảm bảo không đang chạy trình cài driver.
   - Nếu có `MEMORY.DMP` / `CrashDumps` / `Minidump`: nhắc giữ lại nếu máy vừa bị BSOD/crash đang cần phân tích lỗi.
5. **Cảnh báo theo đặc thù mục `.gitignore` (nếu có kết quả từ Rule 4):**
   - Hiển thị rõ số lượng/tên mẫu các tệp nhạy cảm (`.env`, `*.key`, `*.db`, `.vscode/`...) đã được **tự động loại trừ bảo vệ** để người dùng yên tâm.
   - Đánh dấu nổi bật những repo có `LastActivityDate` trong vòng **14 ngày gần nhất** (đang làm việc — đặc biệt `Library/` của Unity hoặc `node_modules`/`.venv` lớn sẽ mất thời gian tái tạo nếu xóa).
   - Với nhóm Mức Vàng (`GIT_REVIEW_NEEDED` hoặc nhánh Temp/Cache cục bộ trên ổ phụ), bắt buộc liệt kê đường dẫn mẫu cụ thể để người dùng kiểm tra trước khi tick chọn.

## 3. Thu Nhận Phê Duyệt Tường Minh

1. **Chọn nhóm & repo cần dọn:** Cho phép người dùng chọn từng nhóm rác Windows và từng nhóm/repo `.gitignore` (ưu tiên `ask_question` dạng chọn nhiều khi có nhiều nhóm rõ ràng; nếu danh sách repo dài, gộp lựa chọn theo nhóm logic như *"Tất cả mục tái tạo được của repo cũ > 30 ngày"*, *"Chọn từng repo cụ thể"* hoặc hỏi bằng bảng ngắn gọn).
2. **Chốt chế độ xóa:**
   - **Mặc định bắt buộc:** Chuyển vào Thùng rác (`RecycleBin`) đối với mọi nhóm tệp/thư mục thông thường và mọi mục `.gitignore` đã duyệt trên ổ `Fixed` (`RecycleBinSupported = True`).
   - **Chế độ xóa vĩnh viễn (`Permanent`):** Chỉ kích hoạt khi người dùng **yêu cầu rõ ràng** (hoặc cho các nhóm đặc thù đã cảnh báo: xả Thùng rác ổ chỉ định, công cụ chuẩn Microsoft, ổ USB/UNC).
3. **Khóa dừng tuyệt đối:** Sau khi trình bày báo cáo và đặt câu hỏi phê duyệt, **dừng lượt chạy ngay lập tức chờ người dùng phản hồi**. Không tự giả định đồng ý để chuyển sang Rule 6.

## 4. Định Dạng Đầu Ra Bắt Buộc

Sau khi người dùng phản hồi, bàn giao cho Rule 6:
- **Nếu người dùng hủy / không chọn mục nào:** Trạng thái `HỦY_BỎ` (kết thúc an toàn).
- **Nếu người dùng phê duyệt:** `Danh Sách Nhóm Đã Được Phê Duyệt` gồm: `[Mã nhóm / Repo | Tập đường dẫn tường minh đã lọc | Chế độ xóa (RecycleBin / Permanent / NativeTool / ClearRecycleBin)]`.
