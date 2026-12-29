# Rule 4: Soạn Commit Message Chuẩn Conventional Commits

- **Phạm vi đơn logic:** Chỉ phụ trách phân tích từng nhóm thay đổi trong kế hoạch commit để soạn chuỗi commit message chuẩn Conventional Commits v1.0.0 bằng tiếng Anh tương ứng cho từng nhóm (`1..N`).
- **Đầu vào:** Kế hoạch commit có thứ tự `[Nhóm 1 .. Nhóm N]` (từ Rule 3), nội dung diff tương ứng của từng nhóm, 5 commit gần nhất của repository (để đồng bộ quy ước scope nếu có) và ghi chú ngữ cảnh từ người dùng (nếu có).
- **Đầu ra:** Danh sách chuỗi commit message hoàn chỉnh tương ứng `[Message 1 .. Message N]` (mỗi message gồm dòng tiêu đề bắt buộc, thân bài và footer tùy chọn) đã đạt kiểm tra nội bộ theo chuẩn Conventional Commits v1.0.0 tiếng Anh.

## 1. Cấu Trúc Bắt Buộc (Conventional Commits v1.0.0)

Áp dụng cấu trúc sau cho **mỗi** nhóm commit trong kế hoạch:

```text
<type>[optional scope][!]: <description>

[optional body]

[optional footer(s)]
```

## 2. Quy Tắc Chọn `<type>`

Chọn đúng 1 `<type>` phản ánh bản chất chính của nhóm thay đổi theo `@commitlint/config-conventional`:

| Type | Khi nào sử dụng |
| :--- | :--- |
| `feat` | Thêm tính năng mới có tác động tới người dùng hoặc API công khai |
| `fix` | Sửa lỗi chức năng hoặc hành vi sai trong mã nguồn |
| `refactor` | Tái cấu trúc mã nguồn không sửa lỗi và không thêm tính năng mới |
| `perf` | Tối ưu hiệu năng, bộ nhớ hoặc tốc độ xử lý |
| `docs` | Chỉ thay đổi tài liệu (README, comment hướng dẫn, tài liệu API) |
| `style` | Chỉ định dạng lại mã nguồn (khoảng trắng, dấu chấm phẩy, lint format) không đổi logic |
| `test` | Thêm mới hoặc cập nhật bài kiểm thử (unit/integration/e2e test) |
| `build` | Thay đổi hệ thống build hoặc dependency bên ngoài (`package.json`, `pyproject.toml`, `Dockerfile`) |
| `ci` | Thay đổi cấu hình hoặc script CI/CD (GitHub Actions, GitLab CI) |
| `chore` | Tác vụ bảo trì khác không tác động trực tiếp vào mã nguồn chính hay test (ví dụ: `.gitignore`) |
| `revert` | Hoàn tác một commit trước đó |

## 3. Quy Tắc `<scope>` & Breaking Change

1. **`<scope>` (tùy chọn):** Dùng danh từ ngắn gọn dạng `kebab-case` chỉ module hoặc khu vực bị ảnh hưởng (ví dụ: `auth`, `api`, `sidebar`, `deps`). Tham khảo 5 commit gần nhất để ưu tiên dùng đồng nhất tên scope sẵn có của repository. Bỏ trống scope nếu thay đổi mang tính toàn cục.
2. **Breaking Change:** Nếu thay đổi làm vỡ tương thích ngược (API, schema, CLI flag, cấu hình bắt buộc), gắn `!` ngay trước dấu `:` (ví dụ: `feat(api)!: remove legacy v1 login endpoint`) **và** thêm footer `BREAKING CHANGE: <mô tả tác động và cách chuyển đổi>`.

## 4. Quy Tắc Viết `<description>`, `[body]` & `[footer]`

1. **Ngôn ngữ & thể động từ:** Viết hoàn toàn bằng **tiếng Anh**, sử dụng **thể mệnh lệnh (imperative mood)** hoàn thành câu *"If applied, this commit will..."* (ví dụ: `add`, `fix`, `remove`, `update` — không dùng `added`, `fixes`, `updating`).
2. **Chữ hoa & dấu câu:** Bắt đầu `<description>` bằng **chữ thường** (`lower-case`) theo chuẩn `@commitlint/config-conventional` và **không** đặt dấu chấm `.` ở cuối dòng tiêu đề.
3. **Độ dài dòng tiêu đề (Header):** Toàn bộ dòng `<type>(<scope>): <description>` đặt mục tiêu `≤ 50` ký tự và **tối đa cứng `72` ký tự**.
4. **Thân bài `[body]` (chỉ thêm khi thực sự cần):**
   - Với nhóm thay đổi đơn giản, rõ ràng: chỉ cần 1 dòng header duy nhất.
   - Với nhóm thay đổi phức tạp: cách header đúng 1 dòng trống, giải thích ngắn gọn *cái gì (what)* và *tại sao (why)* thay vì kể lại chi tiết *như thế nào (how)*, ngắt dòng khoảng `72` ký tự.
5. **Footer & chống nhiễu AI:** Chỉ thêm footer chuẩn (`BREAKING CHANGE:`, hoặc mã issue như `Closes #123` nếu người dùng cung cấp). Tuyệt đối không tự chèn dòng ký tên AI (`Co-authored-by`, `Generated with...`).

## 5. Checklist Tự Kiểm Cho Từng Message (`1..N`)

- Dòng đầu tiên khớp mẫu `<type>(<scope>)?: <description>` hoặc `<type>(<scope>)!: <description>`?
- Tiếng Anh thể mệnh lệnh, viết thường đầu mô tả, không dấu chấm cuối, độ dài `≤ 72` ký tự?
- Phản ánh chính xác phạm vi riêng của từng nhóm (không lặp nguyên văn tiêu đề giữa hai nhóm khác nhau và tránh câu mơ hồ như `update files`, `misc changes`)?
