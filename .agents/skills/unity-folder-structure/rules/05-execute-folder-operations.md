# Rule 5: Thực Thi Tạo Thư Mục & Di Chuyển Cặp `.meta`

- **Phạm vi đơn logic:** Chỉ thực thi các thao tác hệ thống tệp (tạo mới thư mục chuẩn và di chuyển/đổi tên đồng bộ từng cặp `<item>` + `<item>.meta`) đúng theo danh sách đã kiểm chuẩn và được phê duyệt.
- **Đầu vào:** `ValidatedTargetTree` (từ Rule 3), `MigrationPlan` đã có trạng thái `ĐÃ_DUYỆT` (từ Rule 4, có thể rỗng khi chạy chế độ chỉ tạo mới), và ngữ cảnh `ProjectProfile` (OS, Git, `isUnityEditorOpen`).
- **Đầu ra:** `OperationLog` ghi nhận chi tiết từng thư mục đã tạo mới, đã tồn tại sẵn, từng cặp tài sản + `.meta` đã di chuyển, thư mục nguồn rỗng đã dọn và lỗi (nếu có).

## 1. Kiểm Tra Rào Chắn Trước Khi Ghi Đĩa

1. **Nếu có thao tác di chuyển trong `MigrationPlan`:**
   - Bắt buộc xác nhận lại một lần nữa `Temp/UnityLockfile` **không tồn tại** ngay trước khi chạy lệnh di chuyển. Nếu phát hiện Unity Editor vừa được mở lại, dừng ngay lập tức và trả lỗi `CHẶN_UNITY_ĐANG_MỞ`.
   - Bắt buộc `MigrationPlan` đã ở trạng thái `ĐÃ_DUYỆT`.
2. **Không bao giờ ghi đè tệp hiện có:** Trước mỗi bước di chuyển, kiểm tra đường dẫn đích chưa tồn tại tệp cùng tên; nếu có xung đột bất ngờ, bỏ qua mục xung đột, ghi vào danh sách lỗi và tiếp tục hoặc dừng theo mức nghiêm trọng.
3. **Không chỉnh sửa nội dung tệp `.meta`:** Chỉ di chuyển/đổi tên nguyên vẹn tệp `.meta`; không bao giờ sửa GUID hay mở ghi lại nội dung bên trong.

## 2. Thứ Tự Thực Thi An Toàn

Thực hiện đúng theo 3 pha kế tiếp nhau:

### Pha 1: Tạo toàn bộ thư mục mục tiêu (`ValidatedTargetTree`)
- Tạo thư mục theo cơ chế lũy đẳng (idempotent — tương đương `New-Item -ItemType Directory -Force` trên PowerShell hoặc `mkdir -p` trên POSIX shell).
- Với mỗi đường dẫn trong `ValidatedTargetTree`:
  - Nếu chưa tồn tại: tạo mới và ghi vào `createdDirs`.
  - Nếu đã tồn tại: giữ nguyên nội dung bên trong và ghi vào `existingDirs`.
- Không tạo bất kỳ tệp tài sản giả nào bên trong thư mục (việc tạo `.gitkeep` thuộc trách nhiệm độc lập của Rule 6).

### Pha 2: Thực thi di chuyển cặp tài sản + `.meta` *(chỉ khi `MigrationPlan` có mục di chuyển)*
Xử lý lần lượt từng mục trong `MigrationPlan` theo đúng phương thức đã chỉ định:
1. **`GIT_MV`:**
   - Chạy `git mv "<Source>" "<Dest>"`.
   - Nếu tồn tại `<Source>.meta`, chạy ngay `git mv "<Source>.meta" "<Dest>.meta"`.
   - Nếu 1 trong 2 lệnh thất bại, dừng ngay mục đó và hoàn tác bước vừa chạy nếu có thể để không bao giờ để lệch cặp `.meta`.
2. **`OS_MV_PAIR`:**
   - Di chuyển `<Source>` sang `<Dest>` bằng lệnh di chuyển gốc của hệ điều hành (`Move-Item` / `mv`), ngay sau đó di chuyển `<Source>.meta` sang `<Dest>.meta` (nếu có).
3. **`TWO_STEP_CASE_RENAME` (đổi tên chỉ khác hoa/thường trên Windows/macOS):**
   - Bước 1: đổi `<Source>` → `<Source>__case_tmp` và `<Source>.meta` → `<Source>__case_tmp.meta`.
   - Bước 2: đổi `<Source>__case_tmp` → `<Dest>` và `<Source>__case_tmp.meta` → `<Dest>.meta`.
4. **Hợp nhất thư mục (Merge):**
   - Di chuyển từng phần tử con theo cặp `<child>` + `<child>.meta` sang thư mục đích.

### Pha 3: Dọn thư mục nguồn sau khi gộp (chỉ khi rỗng hoàn toàn)
- Chỉ áp dụng cho thư mục nguồn đã được liệt kê rõ trong `MigrationPlan`.
- Kiểm tra lại trên đĩa chắc chắn thư mục nguồn **không còn bất kỳ tệp hay thư mục con nào** (kể cả tệp ẩn).
- Chỉ khi hoàn toàn rỗng: xóa thư mục nguồn **và** xóa tệp `<SourceDir>.meta` tương ứng (ưu tiên `git rm` nếu đã được Git track) để không để lại `.meta` mồ côi.

## 3. Xử Lý Lỗi Thực Thi

- Nếu gặp lỗi quyền truy cập (permission denied), khóa tệp đang mở bởi tiến trình khác, hoặc lỗi `git mv`:
  - Dừng thao tác trên mục lỗi, ghi nguyên văn thông báo lỗi vào `OperationLog.errors`.
  - Không dùng cờ ép ghi đè phá hủy dữ liệu (`-Force` khi di chuyển đè tệp hay `git rm -f` lên tệp có sửa đổi chưa lưu).

## 4. Định Dạng Đầu Ra Bắt Buộc

Bàn giao `OperationLog` gồm:
- `createdDirs`: danh sách thư mục mới tạo.
- `existingDirs`: danh sách thư mục đã tồn tại sẵn.
- `movedPairs`: danh sách các cặp `Source (+ .meta) → Dest (+ .meta)` đã di chuyển thành công.
- `cleanedEmptySources`: danh sách thư mục nguồn rỗng (+ `.meta`) đã dọn sau merge.
- `errors`: danh sách lỗi phát sinh (rỗng nếu thành công 100%).
