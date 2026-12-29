# Antigravity Skills — `skill-forge`

Workspace chứa skill **`skill-forge`** dùng để làm rõ yêu cầu, tìm kiếm rule/tài liệu, chia nhỏ kiến trúc, kiểm chuẩn tính đơn logic/độc lập logic, và preview đầy đủ (kèm nút **Proceed** giống `/plan`) trước khi khởi tạo bất kỳ skill Antigravity mới nào.

## Cấu Trúc Thư Mục

```text
e:\antigravity-skills\
├── README.md
└── .agents\
    └── skills\
        └── skill-forge\
            ├── SKILL.md
            ├── rules\
            │   ├── 01-clarify-requirements.md
            │   ├── 02-research-rules.md
            │   ├── 03-decompose-skill.md
            │   ├── 04-atomic-independent-rules.md
            │   ├── 05-directory-structure.md
            │   └── 06-preview-and-approve.md
            ├── references\
            ├── resources\
            └── scripts\
```

## 6 Rule Nội Bộ Trong `skill-forge`

| Thứ tự | File Rule | Phạm vi đơn logic |
| :--- | :--- | :--- |
| 1 | `rules/01-clarify-requirements.md` | Phát hiện điểm chưa hiểu/mơ hồ và bắt buộc hỏi làm rõ người dùng thay vì tự đoán. |
| 2 | `rules/02-research-rules.md` | Tìm kiếm linh hoạt rule & tài liệu trên Internet và GitHub (không cố định từ khóa/repo). |
| 3 | `rules/03-decompose-skill.md` | Đánh giá độ phức tạp và chia nhỏ skill theo Progressive Disclosure. |
| 4 | `rules/04-atomic-independent-rules.md` | Kiểm chuẩn mỗi rule đều **Đơn logic** và **Độc lập logic** (`Đầu vào → Logic → Đầu ra`). |
| 5 | `rules/05-directory-structure.md` | Chuẩn hóa cây thư mục, đặt tên `kebab-case`, ngôn ngữ tiếng Việt cho rule và liên kết nội bộ. |
| 6 | `rules/06-preview-and-approve.md` | Xuất bản Preview Artifact (`skill_preview.md`) đủ 100% nội dung kèm nút **Proceed (Đồng ý)** trước khi ghi đĩa. |

## Cách Sử Dụng

Mở hội thoại mới trong workspace `e:\antigravity-skills` và gọi tự nhiên, ví dụ:

- *"Dùng skill-forge tạo giúp t skill review code Next.js + Tailwind"*
- *"Tạo giúp t skill viết unit test cho Python FastAPI"*

Agent sẽ chạy tuần tự đủ 6 rule (hỏi làm rõ ngay nếu có điểm mơ hồ) và dừng ở màn hình `skill_preview.md` có nút **Proceed** để bạn duyệt (hoặc comment chỉnh sửa từng dòng) trước khi ghi file.

## Tùy Chọn: Dùng `skill-forge` Ở Mọi Workspace Khác Trên Máy

Nếu bạn muốn Antigravity nhận diện `skill-forge` từ bất kỳ dự án nào khác trên máy, tạo hoặc cập nhật file `~/.gemini/config/skills.json` với nội dung:

```json
{
  "entries": [
    {
      "path": "e:/antigravity-skills/.agents/skills"
    }
  ]
}
```
