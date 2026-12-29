# Rule 3: Chia Nhỏ Skill (Skill Decomposition)

- **Phạm vi đơn logic:** Chỉ phụ trách đánh giá độ phức tạp của yêu cầu để quyết định cấp độ chia nhỏ skill và phân bổ nội dung vào đúng các lớp Progressive Disclosure.
- **Đầu vào:** Mô tả chức năng đã làm rõ + tập rule/tài liệu đã sàng lọc (từ Rule 2 hoặc do người dùng cung cấp sẵn).
- **Đầu ra:** Bảng Phân Tách Skill (cấp độ kiến trúc + phân bổ nội dung vào từng lớp).

## 1. Ma Trận Quyết Định 4 Cấp Độ Chia Nhỏ

Chọn cấp độ **nhỏ nhất đủ đáp ứng** yêu cầu thực tế:

| Cấp độ | Điều kiện áp dụng | Mô hình cấu trúc |
| :--- | :--- | :--- |
| **Cấp 1: Skill gọn đơn lẻ** | Quy trình đơn giản, tổng hướng dẫn ước tính `< 200` dòng, không có nhiều nhóm rule phức tạp hay script. | Chỉ 1 file `SKILL.md` (các thư mục con để trống). |
| **Cấp 2: 1 Skill + Rule nội bộ *(Mặc định khuyên dùng)*** | Xoay quanh 1 mục tiêu chính nhưng có nhiều bước/nhóm quy tắc, tài liệu tra cứu, template hoặc script kiểm chứng. | `SKILL.md` gọn (`< 250` dòng) làm khung điều phối + tách chi tiết sang `rules/` (và `references/`, `resources/`, `scripts/` khi thực sự cần). |
| **Cấp 3: Nhiều Skill ngang hàng** | Yêu cầu chứa từ 2 năng lực hoàn toàn độc lập cần kích hoạt riêng biệt trong các ngữ cảnh khác nhau. | Các thư mục ngang hàng dưới `skills/<ten-skill>/` (Antigravity chỉ quét sâu 1 cấp). Chỉ chọn khi giải thích rõ và được người dùng đồng ý. |
| **Cấp 4: Plugin trọn gói** | Cần đóng gói kèm rule luôn bật (`rules/AGENTS.md`), `hooks.json` hoặc `mcp_config.json`. | Cấu trúc plugin có `plugin.json`. |

## 2. Nguyên Tắc Phân Bổ Nội Dung Vào Đúng Lớp

Phân loại toàn bộ tri thức/yêu cầu vào đúng 1 lớp duy nhất (không lặp lại cùng nội dung ở nhiều lớp):

1. **`SKILL.md` (Tầng điều phối):** Frontmatter, mục tiêu tổng thể, thứ tự gọi từng rule/thành phần và các rào chắn cứng.
2. **`rules/` (Tầng quy tắc thực thi):** Các quy tắc chuyên biệt và quy trình bắt buộc mà agent phải đọc và tuân thủ khi chạy skill.
3. **`references/` (Tầng tra cứu theo nhu cầu):** Tài liệu tra cứu dài, đặc tả chi tiết chỉ mở đọc khi phát sinh tình huống tương ứng (để trống nếu không cần).
4. **`resources/` (Tầng mẫu đầu ra):** Template, cấu hình mẫu, boilerplate dùng để sao chép hoặc điền dữ liệu (để trống nếu không cần).
5. **`scripts/` (Tầng xử lý xác định):** Tác vụ cần chạy bằng code để đạt độ chính xác tuyệt đối (để trống nếu không cần).

## 3. Ngưỡng Bắt Buộc Phải Tách

- `SKILL.md` dự kiến vượt **250 dòng** (trần cứng `500` dòng): bắt buộc đẩy chi tiết xuống `rules/` hoặc `references/`.
- Nhóm kiến thức chỉ dùng trong tình huống đặc thù (không phải lần chạy nào cũng cần): tách sang `references/` để tiết kiệm token.
- Không dạy lại kiến thức phổ thông mà mô hình đã biết; chỉ giữ phần đặc thù của chức năng.

## 4. Định Dạng Đầu Ra Bắt Buộc

Xuất **Bảng Phân Tách Skill** gồm:
1. Cấp độ chia nhỏ được chọn và lý do ngắn gọn.
2. Bảng ánh xạ từng hạng mục nội dung vào đúng lớp (`SKILL.md`, `rules/`, `references/`, `resources/`, `scripts/`).
