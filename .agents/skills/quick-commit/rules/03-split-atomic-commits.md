# Rule 3: Tách Nhiều Commit Nguyên Tử

- **Phạm vi đơn logic:** Chỉ phụ trách phân tích tập tệp đã duyệt an toàn và nội dung diff để quyết định giữ 1 commit hay lập kế hoạch tách thành nhiều commit nguyên tử (`1..N`) theo đúng thứ tự phụ thuộc.
- **Đầu vào:** Danh sách đường dẫn tệp an toàn (từ Rule 2), nội dung diff tương ứng và chỉ dẫn tách/gộp từ người dùng (nếu có, ví dụ: *"tự tách nhiều commit luôn"* hoặc *"gộp hết vào 1 commit"*).
- **Đầu ra:** Kế hoạch commit có thứ tự `[Nhóm 1 .. Nhóm N]` (mỗi nhóm gồm số thứ tự, mục đích cốt lõi và danh sách tệp tường minh) kèm trạng thái `KẾ_HOẠCH_1_COMMIT`, `ĐÃ_CHO_PHÉP_TÁCH`, hoặc `DỪNG_XÁC_NHẬN_TÁCH`.

## 1. Tiêu Chí Quyết Định Giữ 1 Commit vs. Tách Nhiều Commit

1. **Giữ 1 commit (`KẾ_HOẠCH_1_COMMIT`) khi:**
   - Toàn bộ thay đổi phục vụ **một mục đích thống nhất** (ví dụ: thêm 1 tính năng kèm unit test và cập nhật tài liệu cho chính tính năng đó).
   - Người dùng yêu cầu rõ ràng gộp toàn bộ vào 1 commit duy nhất.
   - Tách ra sẽ khiến commit trung gian bị lỗi biên dịch, thiếu phụ thuộc hoặc mất ngữ nghĩa trọn vẹn.
2. **Tách thành `N` commit nguyên tử (`N ≥ 2`) khi phát hiện các nhóm độc lập rõ rệt:**
   - **Khác bản chất công việc (Separation of Concerns):** Trộn lẫn tính năng mới (`feat`), sửa lỗi không liên quan (`fix`), tái cấu trúc lớn (`refactor`), định dạng hàng loạt (`style`) hoặc cập nhật tài liệu độc lập (`docs`).
   - **Hạ tầng/cấu hình tách khỏi nghiệp vụ:** Nâng cấp dependency (`package.json`/lockfile), cấu hình CI/CD, hoặc migration/schema tách sạch khỏi logic nghiệp vụ mới nếu không gây gãy build.
   - **Khác phạm vi module độc lập:** Sửa đổi nhiều module/tính năng hoàn toàn không liên hệ nhau trong cùng một lần làm việc.

## 2. Quy Tắc Sắp Xếp Thứ Tự Phụ Thuộc (Dependency Order)

Khi kế hoạch có `N ≥ 2` nhóm commit, bắt buộc sắp xếp theo thứ tự sao cho **mỗi commit sau khi tạo đều giữ repository ở trạng thái hợp lệ/build được**:

1. **Lớp nền & hạ tầng trước:** Dependency, cấu hình build/CI, schema/migration cơ sở dữ liệu.
2. **Tái cấu trúc & lớp lõi:** Refactor chuẩn bị nền tảng, model/service/backend API.
3. **Lớp tiêu thụ & giao diện:** Frontend/UI, CLI hoặc tích hợp sử dụng lớp lõi vừa tạo.
4. **Kiểm thử độc lập, tài liệu & dọn dẹp:** Bài kiểm thử bổ sung độc lập, tài liệu (`README`/docs), định dạng/dọn mã thừa.

## 3. Xử Lý Trường Hợp Nhiều Mục Đích Nằm Trong Cùng 1 Tệp

1. **Ưu tiên tách ở cấp độ tệp (File-Level):** Mỗi tệp thuộc đúng 1 nhóm commit để đảm bảo nhanh, sạch và không lỗi index.
2. **Cấm chạy `git add -p` tương tác trực tiếp** vì shell không tương tác của agent sẽ bị treo chờ nhập liệu.
3. **Khi phát hiện 1 tệp duy nhất chứa ≥ 2 thay đổi khác mục đích xen kẽ nhau:**
   - Ghi chú rõ đường dẫn tệp bị trộn trong kế hoạch tách.
   - Đề xuất phương án an toàn nhất cho người dùng: gộp tệp đó vào nhóm chính có mức liên quan cao nhất, hoặc để người dùng tự tách hunk thủ công bằng `git add -p` trước khi chạy lại.

## 4. Quy Tắc Tự Động vs. Dừng Xác Nhận Kế Hoạch Tách

1. Nếu chỉ có **1 nhóm duy nhất:** Trả về `KẾ_HOẠCH_1_COMMIT` và cho phép đi thẳng sang Rule 4 không cần hỏi.
2. Nếu tách thành **`N ≥ 2` nhóm và người dùng đã yêu cầu rõ *"tự tách nhiều commit luôn"*** ngay trong câu lệnh đầu: Trả về `ĐÃ_CHO_PHÉP_TÁCH` và đi thẳng sang Rule 4.
3. Nếu tách thành **`N ≥ 2` nhóm trong lượt gọi commit nhanh mặc định:** Trả về `DỪNG_XÁC_NHẬN_TÁCH`, trình bày bảng kế hoạch ngắn gọn (`Thứ tự` | `Mục đích nhóm` | `Danh sách tệp`) và hỏi người dùng chọn:
   - Tách đúng theo kế hoạch `N` commit,
   - Điều chỉnh lại nhóm tệp, hoặc
   - Gộp tất cả vào 1 commit.

## 5. Định Dạng Đầu Ra Bắt Buộc

Bàn giao cho Rule 4 và Rule 5:
- `Trạng thái`: `KẾ_HOẠCH_1_COMMIT`, `ĐÃ_CHO_PHÉP_TÁCH`, hoặc `DỪNG_XÁC_NHẬN_TÁCH`.
- `Kế hoạch commit`: danh sách có thứ tự `[Nhóm 1 .. Nhóm N]`, mỗi nhóm gồm `mục đích ngắn gọn`, `danh sách đường dẫn tệp tường minh` và `lưu ý tệp trộn hunk` (nếu có).
