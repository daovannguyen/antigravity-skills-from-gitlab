# Rule 5: Phân Luồng Tự Động Dọn & Duyệt Nhóm Chờ Xem

- **Phạm vi đơn logic:** Chỉ phụ trách phân luồng kết quả quét từ Rule 3 và Rule 4 theo `ExecutionMode` (`AUTO_CLEAN` mặc định, `DRY_RUN_ONLY` khi có `--dry-run`, hoặc `FOLLOW_UP_CLEAN` khi người dùng chọn dọn tiếp từ Rule 7) để tạo hàng đợi thực thi cho Rule 6 và danh sách giữ lại báo cáo cho Rule 7.
- **Đầu vào:** `Bảng Kết Quả Quét Rác Windows` (từ Rule 3) + `Bảng Kết Quả Quét Mục .gitignore` (từ Rule 4) + `Hồ Sơ Ổ Đĩa Mục Tiêu` (`DriveLetter`, `DriveType`, `RecycleBinSupported`, `IsAdmin`, `ExecutionMode`, `DeleteMode`).
- **Đầu ra:** `Danh Sách Thực Thi Ngay` (`ExecutionQueue` kèm phương thức xóa tường minh `Permanent` / `ClearRecycleBin` / `NativeTool` / `RecycleBin`) + `Danh Sách Giữ Lại Để Báo Cáo` (`DeferredReviewList`) — hoặc trạng thái dừng khi ở chế độ `DRY_RUN_ONLY` / người dùng hủy bỏ.

## 1. Nhánh A: Chế Độ Mặc Định `AUTO_CLEAN` (Không Dừng Hỏi Duyệt Trước)

Áp dụng khi `ExecutionMode = AUTO_CLEAN` (người dùng gọi `/windows-disk-cleanup <Ổ>` bình thường):

1. **Tự động lập `Danh Sách Thực Thi Ngay` (`ExecutionQueue`):**
   - Đưa toàn bộ nhóm được gắn `AUTO_CLEAN` từ Rule 3 (`OS_DRIVE`: `W1..W6` trừ `Spotify\Storage`; `DATA_DRIVE`: `W1..W4`).
   - Đưa toàn bộ mục `.gitignore` tái tạo được (`GIT_REGENERABLE`) từ Rule 4 trên **mọi repo Git của ổ — không phân biệt ngày hoạt động**.
   - Gán phương thức thực thi tương ứng:
     - Nhóm Thùng rác ổ đích (`<Drive>:\$Recycle.Bin`): `ClearRecycleBin`.
     - Mọi nhóm tệp/thư mục rác Windows & `.gitignore` khác: dùng đúng `DeleteMode` từ Rule 1 (**`Permanent` mặc định**, hoặc `RecycleBin` nếu người dùng truyền `--recycle-bin` và `RecycleBinSupported = True`).
2. **Tự động tách `Danh Sách Giữ Lại Để Báo Cáo` (`DeferredReviewList` — KHÔNG xóa):**
   - Giữ nguyên toàn bộ mục `.gitignore` Mức Vàng (`GIT_REVIEW_NEEDED`: `output\_work/`, `input/*.mp4`, `UserSettings/`, `*.csproj`...).
   - Giữ nguyên nhóm `W5` Mức Vàng trên ổ phụ, `Spotify\Storage`, các nhóm cần Admin (`W7..W10`) và công cụ chuẩn Microsoft (`W11..W13`) trên ổ OS.
3. **Chuyển tiếp thẳng sang Rule 6 hoặc Rule 7:**
   - Nếu `ExecutionQueue` có ít nhất 1 mục `> 0 B`: xuất 1–2 câu tóm tắt ngắn tổng dung lượng `AUTO_CLEAN` chuẩn bị dọn (nêu rõ số nhóm rác Windows + số repo Git) rồi **chuyển thẳng sang Rule 6 thực thi ngay, KHÔNG dừng hỏi phê duyệt**.
   - Nếu `ExecutionQueue` rỗng (`0 B`): bỏ qua Rule 6, **chuyển thẳng sang Rule 7** để báo cáo ổ đã sạch phần tự động, hiển thị `DeferredReviewList` cùng phân bổ Top thư mục còn lại trên ổ.

## 2. Nhánh B: Chế Độ Xem Trước `DRY_RUN_ONLY` (Chỉ Khi Người Dùng Yêu Cầu `--dry-run`)

Chỉ kích hoạt khi `ExecutionMode = DRY_RUN_ONLY` (*"--dry-run"*, *"chỉ quét thử"*, *"xem trước chưa xóa"*):

1. Nếu cả `ExecutionQueue` và `DeferredReviewList` đều `= 0 B`: thông báo ổ `<DriveLetter>:` đã sạch và **kết thúc ngay**.
2. Nếu có dữ liệu: trình bày đầy đủ báo cáo Dry-run hợp nhất (tách riêng **Tầng Tự Động Dọn** và **Tầng Mức Vàng / Admin**), kèm các cảnh báo ngữ cảnh bắt buộc (ổ Removable/Network không có Thùng rác, `Clear-RecycleBin` xóa vĩnh viễn, số lượng tệp nhạy cảm đã tự động bảo vệ, đường dẫn mẫu Mức Vàng, nhắc đóng ứng dụng đang khóa tệp).
3. Dùng `ask_question` cho phép chọn từng nhóm & chế độ xóa (`Permanent` mặc định hoặc `RecycleBin`), sau đó **dừng lượt chạy chờ người dùng phản hồi** trước khi sang Rule 6.

## 3. Nhánh C: Dọn Tiếp Theo Chọn Lọc (`FOLLOW_UP_CLEAN` Từ Rule 7)

Kích hoạt khi ở bước cuối của Rule 7, người dùng chọn dọn tiếp một hoặc nhiều mục trong `DeferredReviewList` (ví dụ `output\_work/`, nhóm Admin `W7..W10`, công cụ chuẩn Microsoft `W11..W13`, hoặc `W5`):

1. Đóng gói **chỉ đúng các đường dẫn/nhóm người dùng vừa phê duyệt tường minh** vào `ExecutionQueue` với phương thức tương ứng (`Permanent` mặc định, `RecycleBin` nếu người dùng yêu cầu, hoặc `NativeTool` cho `W11..W13`).
2. Kiểm tra lại điều kiện `IsAdmin` nếu nhóm yêu cầu quyền Administrator (nếu thiếu quyền, báo rõ thay vì chạy lỗi).
3. Chuyển thẳng sang Rule 6 thực thi và quay lại Rule 7 kiểm chứng dung lượng sau lượt dọn tiếp.

## 4. Định Dạng Đầu Ra Bắt Buộc

Bàn giao cho Rule 6 và Rule 7:
- **`ExecutionQueue`:** `[Mã nhóm / Repo | Tập đường dẫn tường minh đã lọc | Phương thức (Permanent / ClearRecycleBin / NativeTool / RecycleBin)]`
- **`DeferredReviewList`:** `[Mã nhóm / Repo | Đường dẫn mẫu & tổng dung lượng | Lý do giữ lại (Mức Vàng / Cần Admin / Công cụ Microsoft)]`
- **`ProtectedSummary`:** Tổng hợp các vùng cấm & tệp nhạy cảm đã tự động bảo vệ ở Rule 2–4 để hiển thị minh bạch ở Rule 7.
