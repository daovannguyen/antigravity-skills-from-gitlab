---
name: quick-commit
description: >-
  Automates fast, safe Git commits and automatic pushes on the current branch using
  English Conventional Commits v1.0.0, with pre-stage secret/sensitive-file checks,
  automatic multi-commit atomic splitting when changes span unrelated concerns, strict
  git hook respect, a hard block against pushing directly to main or master, and
  structured Vietnamese result reporting. Use
  when the user asks to "commit nhanh", "quick commit", "commit và push", "đẩy code
  nhanh", "tách commit", or commit current workspace changes. Do not use for interactive
  rebasing, cherry-picking, merge conflict resolution, history rewriting, or opening
  pull requests.
---

# Quick Commit — Quy Trình Commit Nhanh & Push An Toàn

`quick-commit` giúp gom thay đổi, kiểm tra an toàn, tự phân tích tách thành 1 hoặc nhiều commit nguyên tử theo thứ tự phụ thuộc, tạo commit message chuẩn **Conventional Commits v1.0.0 (tiếng Anh)**, chạy `git commit`, tự động `git push` lên nhánh hiện tại và xuất báo cáo kết quả đầy đủ. Toàn bộ quy trình gồm **7 file rule nguyên tử** trong `./rules/`, thực thi tuần tự từ `01 → 07`.

## Rào Chắn Cứng (Hard Guardrails)

1. **Không bỏ qua kiểm tra an toàn:** Luôn thực thi Rule 2 trên toàn bộ tập tệp ứng viên trước khi lập kế hoạch tách commit hay chạy `git add`/`git commit`.
2. **Không vượt rào Git hook:** Tuyệt đối không thêm `--no-verify` (`-n`) trừ khi người dùng yêu cầu tường minh.
3. **Chặn cứng push thẳng lên `main`/`master`:** Khi đang đứng trên `main`, `master` hoặc `DETACHED HEAD`, vẫn giữ các commit an toàn ở local nhưng tuyệt đối chặn `git push`.
4. **Cấm mọi lệnh phá hủy lịch sử hoặc mất thay đổi:** Không bao giờ chạy `git reset --hard`, `git checkout -- .`, `git restore <file>` (thiếu `--staged`), `git clean -fd`, `git commit --amend` (ghi đè commit cũ), `git push --force` hoặc `git push --force-with-lease`.
5. **Không chèn chữ ký AI thừa:** Không tự thêm `Co-authored-by` hay dòng quảng bá AI vào commit message trừ khi người dùng yêu cầu.

---

## Nguyên Tắc Tự Động vs. Dừng Hỏi

- **Tự động chạy thẳng (`01 → 07`) không cần hỏi xác nhận** khi:
  - Repository hợp lệ, tập thay đổi sạch secret/tệp nhạy cảm/tệp rác và thống nhất **1 mục đích duy nhất** (hoặc người dùng đã chủ động yêu cầu *"tự tách nhiều commit luôn"* ngay từ đầu).
  - Toàn bộ lệnh `git commit` thành công và vượt qua mọi git hook sẵn có.
- **Dừng ngay và hỏi ngắn gọn** khi phát hiện rủi ro hoặc cần lựa chọn: không có thay đổi, đang ở trạng thái `merge`/`rebase`/`cherry-pick` dở dang, mâu thuẫn giữa phần đã stage chọn lọc tay với phần unstaged, nghi ngờ lộ secret/tệp nhạy cảm/tệp rác lớn, phát hiện thay đổi trộn lẫn ≥ 2 mục đích độc lập cần duyệt kế hoạch tách nhiều commit, lỗi git hook, hoặc lỗi `non-fast-forward` khi push.
- **Tùy chọn bỏ qua push:** Nếu người dùng nói rõ chỉ commit ở local (ví dụ: *"chỉ commit"*, *"đừng push"*, *"no push"*), hoàn tất Bước 5, bỏ qua Bước 6 và chuyển thẳng sang Bước 7 để xuất báo cáo.

---

## Quy Trình Thực Thi Tuần Tự (`01 → 07`)

### Bước 1: Khảo sát trạng thái Git & lập tập tệp ứng viên
- Đọc và thực thi đầy đủ [Rule 1: Khảo Sát Trạng Thái Git](./rules/01-inspect-git-state.md).
- **Đầu ra bàn giao:** Ngữ cảnh Git, danh sách tệp ứng viên, diff chi tiết, 5 commit gần nhất và trạng thái `HỢP_LỆ` / `DỪNG_LỖI` / `DỪNG_HỎI`.

### Bước 2: Kiểm tra an toàn secret, tệp nhạy cảm & tệp rác
- Đọc và thực thi đầy đủ [Rule 2: Kiểm Tra An Toàn Secret & Tệp Nhạy Cảm](./rules/02-secret-and-safety-guard.md) (tra cứu thêm [Mẫu Nhận Diện Secret](./references/sensitive-patterns.md) khi gặp chuỗi/tệp nghi ngờ).
- **Đầu ra bàn giao:** `AN_TOÀN` kèm danh sách đường dẫn tường minh được phép commit, hoặc `CHẶN_RỦI_RO`. Nếu `CHẶN_RỦI_RO`, dừng ngay và báo vị trí vi phạm (đã che mờ giá trị secret).

### Bước 3: Phân tích tính nguyên tử & lập kế hoạch tách 1..N commit
- Đọc và thực thi đầy đủ [Rule 3: Tách Nhiều Commit Nguyên Tử](./rules/03-split-atomic-commits.md).
- **Đầu ra bàn giao:** Kế hoạch có thứ tự `[Nhóm 1 .. Nhóm N]` kèm trạng thái `KẾ_HOẠCH_1_COMMIT`, `ĐÃ_CHO_PHÉP_TÁCH`, hoặc `DỪNG_XÁC_NHẬN_TÁCH`. Nếu `DỪNG_XÁC_NHẬN_TÁCH`, hiển thị nhanh kế hoạch tách để người dùng xác nhận (tách theo kế hoạch / chỉnh nhóm / gộp 1 commit) trước khi đi tiếp.

### Bước 4: Soạn commit message chuẩn Conventional Commits (tiếng Anh)
- Đọc và thực thi đầy đủ [Rule 4: Soạn Commit Message Chuẩn Conventional Commits](./rules/04-conventional-commit-message.md).
- **Đầu ra bàn giao:** Danh sách commit message tiếng Anh hoàn chỉnh tương ứng `1..N`, đạt chuẩn Conventional Commits v1.0.0.

### Bước 5: Stage tường minh theo từng nhóm & thực thi `git commit`
- Đọc và thực thi đầy đủ [Rule 5: Stage Tường Minh & Thực Thi Git Commit](./rules/05-execute-commit.md).
- **Đầu ra bàn giao:** Danh sách `short SHA`, header, số tệp của từng commit đã tạo và trạng thái `THÀNH_CÔNG` / `LỖI_HOOK` / `LỖI_COMMIT`. Nếu bất kỳ commit nào lỗi, dừng ngay (không push) và báo rõ các commit đã thành công cùng nguyên nhân lỗi.

### Bước 6: Tự động `git push` 1 lần có rào chắn nhánh chính
- Đọc và thực thi đầy đủ [Rule 6: Tự Động Push An Toàn & Bảo Vệ Nhánh Chính](./rules/06-safe-auto-push.md).
- **Đầu ra bàn giao:** Trạng thái `ĐÃ_PUSH`, `CHẶN_NHÁNH_CHÍNH`, `BỎ_QUA_THEO_YÊU_CẦU`, hoặc `LỖI_PUSH`.

### Bước 7: Xuất báo cáo kết quả đầy đủ (Luôn chạy ở điểm kết thúc)
- Đọc và thực thi đầy đủ [Rule 7: Báo Cáo Kết Quả Commit & Push](./rules/07-commit-report.md).
- **Đầu ra bàn giao:** Bản báo cáo tiếng Việt đầy đủ (trạng thái chung, chi tiết từng commit + `short SHA` + thống kê tệp/`+A/-D` dòng, trạng thái bảo mật/hook/push và gợi ý bước tiếp theo nếu bị chặn hoặc dừng sớm).
