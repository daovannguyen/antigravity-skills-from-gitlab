# Rule 4: Quy Định Cấu Trúc Thư Mục & Chuẩn File Của Skill Cần Tạo

- **Phạm vi đơn logic:** Chỉ phụ trách áp đặt chuẩn cấu trúc thư mục, quy ước đặt tên, ngôn ngữ, giới hạn kỹ thuật và định dạng liên kết tương đối cho toàn bộ các file của skill sắp tạo.
- **Đầu vào:** Tên skill đề xuất + Bảng Phân Tách Skill (Rule 2) + Danh sách Rule Nguyên Tử đã sắp thứ tự (Rule 3).
- **Đầu ra:** Sơ đồ cây thư mục chuẩn Antigravity hoàn chỉnh và toàn bộ bản nháp file đạt chuẩn (giữ trong bộ nhớ, chưa ghi ra đĩa).

## 1. Vị Trí Lưu Trữ & Quy Tắc Quét Của Antigravity

- **Workspace (mặc định):** `.agents/skills/<ten-skill>/` tại thư mục gốc workspace.
- **Toàn máy (Global, khi người dùng yêu cầu):** `~/.gemini/config/skills/<ten-skill>/` hoặc đăng ký qua `~/.gemini/config/skills.json`.
- **Quy tắc quét sâu 1 cấp:** Antigravity chỉ tự khám phá `skills/<ten-skill>/SKILL.md` ở độ sâu 1 cấp. Không đặt `SKILL.md` lồng bên trong thư mục con khác.
- **Chống trùng tên:** Tên skill mới tuyệt đối không được trùng với các skill mặc định (như `skill-creator`, `plugin`, `theme`...) hoặc skill đã tồn tại trong workspace/global.

## 2. Khung Cây Thư Mục Chuẩn

Mọi skill mới áp dụng đúng khung thư mục chuẩn sau (các thư mục `references/`, `resources/`, `scripts/` có thể **để trống** nếu skill chưa cần file bên trong, để sẵn khung thống nhất dễ mở rộng về sau):

```text
<root-skills>/<ten-skill>/
├── SKILL.md                  # BẮT BUỘC: YAML frontmatter + luồng điều phối ngắn gọn
├── rules/                    # Các file rule đơn logic & độc lập logic (tiếng Việt)
│   ├── 01-<ten-rule>.md
│   └── 02-<ten-rule>.md
├── references/               # Tài liệu tra cứu chuyên sâu (có thể để trống)
├── resources/                # File template / cấu hình mẫu (có thể để trống)
└── scripts/                  # Script tự động hóa / kiểm định (có thể để trống)
```

## 3. Quy Ước Đặt Tên Bắt Buộc

1. **Tên thư mục skill (`<ten-skill>`):** Chữ thường, nối bằng gạch ngang (`kebab-case`), khớp `^[a-z0-9]+(-[a-z0-9]+)*$`, không dấu tiếng Việt, không khoảng trắng, không gạch dưới `_`, **trùng khớp 100%** với trường `name` trong `SKILL.md`.
2. **File trong `rules/`:** Đánh số 2 chữ số theo đúng thứ tự từ Rule 3 nếu chạy tuần tự (`01-...`, `02-...`), dùng `kebab-case`, đuôi `.md`. Nếu áp dụng song song theo chủ đề thì dùng tên chủ đề `kebab-case.md`.
3. **File trong `references/`, `resources/` (nếu có):** Dùng `kebab-case` (ví dụ `api-spec.md`, `template.md`).
4. **File trong `scripts/` (nếu có):** Dùng `snake_case.py` cho Python hoặc `kebab-case` cho shell/Node.

## 4. Quy Chuẩn Nội Dung, Ngôn Ngữ & Liên Kết

1. **Ngôn ngữ của toàn bộ file trong `rules/`:** Viết bằng **tiếng Việt** rõ ràng, trực diện (chỉ giữ nguyên định danh kỹ thuật như `SKILL.md`, `kebab-case`, tên lệnh/tham số API trong backtick), trừ khi người dùng yêu cầu ngôn ngữ khác.
2. **Frontmatter của `SKILL.md`:** Bắt đầu ngay dòng 1 với khối YAML `--- ... ---` có đủ `name` và `description`. Trường `description` viết ở **ngôi thứ ba**, nêu rõ công dụng, điều kiện kích hoạt (cả từ khóa tiếng Việt & tiếng Anh nếu phù hợp) và điều kiện không kích hoạt.
3. **Giới hạn kích thước chuẩn Antigravity:**
   - `SKILL.md`: mục tiêu `< 250` dòng, tối đa cứng `500` dòng.
   - File rule thư mục (`AGENTS.md` / `GEMINI.md`, nếu có): tối đa `24,000 bytes` (`24 KB`).
4. **Đường dẫn tương đối nội bộ:**
   - Từ `SKILL.md` tới file con dùng `./` (ví dụ: `[Rule 1](./rules/01-ten-rule.md)`).
   - Từ thư mục con trỏ sang thư mục anh em trong cùng skill dùng `../`.
   - Không hardcode đường dẫn tuyệt đối cá nhân (`C:\Users\...`, `E:\...`) bên trong nội dung skill.

## 5. Định Dạng Đầu Ra Bắt Buộc

Bàn giao cho Rule 5:
1. Sơ đồ cây thư mục đích đầy đủ (đã kiểm tra đúng khung chuẩn và quy ước đặt tên).
2. Toàn bộ nội dung hoàn chỉnh 100% của từng file (`SKILL.md`, tất cả `rules/*.md`, và các file khác nếu có) giữ trong bộ nhớ.
