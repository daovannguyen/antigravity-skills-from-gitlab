# Rule 2: Kiểm Tra An Toàn Secret & Tệp Nhạy Cảm

- **Phạm vi đơn logic:** Chỉ phụ trách rà soát danh sách tệp ứng viên và nội dung thay đổi để phát hiện, chặn rò rỉ secret, tệp nhạy cảm hoặc tệp rác/nhị phân quá lớn trước khi lập kế hoạch commit và stage.
- **Đầu vào:** Danh sách tệp ứng viên cần commit cùng nội dung diff (và nội dung tệp untracked nếu có) từ bước khảo sát Git.
- **Đầu ra:** Trạng thái `AN_TOÀN` kèm danh sách đường dẫn tường minh được phép commit, HOẶC trạng thái `CHẶN_RỦI_RO` kèm danh sách tệp và loại rủi ro cần người dùng xử lý hoặc xác nhận.

## 1. Kiểm Tra Tên Tệp & Đường Dẫn Nhạy Cảm

Rà soát toàn bộ đường dẫn trong danh sách tệp ứng viên; **chặn ngay** nếu phát hiện tệp thuộc nhóm nhạy cảm sau:

1. **Tệp biến môi trường thật:** `.env`, `.env.local`, `.env.development`, `.env.production`, `.env.*` (chỉ cho phép ngoại lệ với `.env.example`, `.env.sample`, `.env.template` khi nội dung không chứa giá trị thật).
2. **Khóa bí mật và chứng chỉ:** `*.pem`, `*.key`, `*.p12`, `*.pfx`, `*.jks`, `id_rsa*`, `id_ed25519*`, `id_ecdsa*`.
3. **Tệp xác thực & cấu hình đăng nhập:** `*credentials*.json`, `*service-account*.json`, `secrets.yml`, `secrets.yaml`, `*.secret`, `.npmrc`, `.pypirc`, `.netrc` (khi có chứa token hoặc mật khẩu thật).

## 2. Quét Mẫu Secret Trong Nội Dung Diff & Tệp Untracked

Kiểm tra mọi dòng được thêm mới (`+` trong diff) và nội dung các tệp untracked văn bản mới tạo:

1. **Khối khóa riêng tư:** Chuỗi mở đầu `-----BEGIN ... PRIVATE KEY-----`.
2. **Token và API key có chữ ký nhận diện rõ:** AWS Access Key (`AKIA...`, `ASIA...`), GitHub PAT (`ghp_...`, `github_pat_...`, `gho_...`), Slack Token (`xox[baprs]-...`), Stripe Live Key (`sk_live_...`), chuỗi JWT thật, hoặc URI kết nối cơ sở dữ liệu chứa mật khẩu thật (`postgres://user:pass@`, `mongodb+srv://...`).
3. **Phép gán biến bí mật gán cứng:** Các dòng gán `API_KEY`, `SECRET`, `PASSWORD`, `ACCESS_TOKEN`, `PRIVATE_KEY` cho chuỗi ngẫu nhiên có độ dài lớn mà không phải biến môi trường (`process.env...`, `os.environ...`) hay giá trị mẫu (`YOUR_API_KEY`, `<TOKEN>`, `changeme`, `example`).
4. Khi gặp chuỗi cấu hình khó phân định hoặc cần đối chiếu danh mục regex đầy đủ, mở đọc tài liệu [Mẫu Nhận Diện Secret & Tệp Nhạy Cảm](../references/sensitive-patterns.md).

## 3. Kiểm Tra Tệp Rác, Thư Mục Build & Tệp Nhị Phân Lớn

Đánh dấu cảnh báo nếu danh sách tệp ứng viên lọt vào các đối tượng không nên commit thông thường:

- Thư mục phụ thuộc hoặc sản phẩm build: `node_modules/`, `dist/`, `build/`, `.next/`, `out/`, `target/`, `__pycache__/`, `.venv/`.
- Tệp log, cache hoặc bản sao lưu tạm: `*.log`, `*.tmp`, `*.bak`, `*.swp`, `*.dump`.
- Tệp nhị phân có kích thước `> 5 MB` (trừ khi repository có cấu hình Git LFS cho loại tệp đó).

## 4. Quy Tắc Phản Hồi & Bàn Giao Danh Sách Trắng

1. **Khi phát hiện secret hoặc tệp nhạy cảm thật:**
   - Trả về `CHẶN_RỦI_RO` và dừng quy trình ngay lập tức.
   - Liệt kê rõ đường dẫn tệp, số dòng (nếu có) và loại rủi ro; **tuyệt đối không in nguyên văn giá trị secret** ra màn hình (chỉ hiển thị dạng che mờ như `ghp_****`).
   - Gợi ý bỏ tệp ra khỏi lần commit này, thêm vào `.gitignore` hoặc chuyển giá trị sang biến môi trường.
2. **Khi chỉ phát hiện tệp rác / tệp nhị phân lớn (không có secret):**
   - Trả về `CHẶN_RỦI_RO` và hỏi ngắn gọn người dùng muốn loại trừ các tệp đó hay vẫn chủ động commit kèm theo.
3. **Khi toàn bộ tập ứng viên sạch:**
   - Trả về `AN_TOÀN` kèm **danh sách đường dẫn tường minh** của từng tệp được phép commit để bàn giao cho Rule 3.
