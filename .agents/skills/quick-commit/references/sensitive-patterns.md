# Tài Liệu Tra Cứu: Mẫu Nhận Diện Secret & Tệp Nhạy Cảm

Tài liệu tra cứu chuyên sâu hỗ trợ cho [Rule 2: Kiểm Tra An Toàn Secret & Tệp Nhạy Cảm](../rules/02-secret-and-safety-guard.md) khi cần kiểm chứng các chuỗi cấu hình hoặc tệp nghi ngờ (tổng hợp theo chuẩn Gitleaks và GitHub Secret Scanning).

## 1. Danh Mục Mẫu Tên Tệp Nhạy Cảm

| Nhóm rủi ro | Mẫu tên tệp cần chặn | Ngoại lệ an toàn thường gặp |
| :--- | :--- | :--- |
| Biến môi trường | `.env`, `.env.local`, `.env.development`, `.env.staging`, `.env.production`, `.env.*`, `*.env` | `.env.example`, `.env.sample`, `.env.template` (chỉ chứa placeholder) |
| Khóa riêng tư & chứng chỉ | `*.pem`, `*.key`, `*.p12`, `*.pfx`, `*.jks`, `id_rsa*`, `id_ed25519*`, `id_ecdsa*`, `*.ppk` | Khóa công khai `*.pub` (nếu dự án chủ đích lưu) |
| Thông tin xác thực dịch vụ | `*credentials*.json`, `*service-account*.json`, `secrets.yml`, `secrets.yaml`, `*.secret`, `kubeconfig` | Tệp schema hoặc fixture giả lập trong `tests/fixtures/` |
| Cấu hình registry có token | `.npmrc`, `.pypirc`, `.netrc`, `.dockercfg`, `.docker/config.json` | `.npmrc` chỉ cấu hình registry URL công khai, không có `_authToken` |

## 2. Biểu Thức Chính Quy (Regex) Phát Hiện Secret Phổ Biến

| Loại secret | Mẫu regex tham chiếu |
| :--- | :--- |
| Khối Private Key (RSA/EC/OpenSSH/PGP) | `-----BEGIN (RSA\|DSA\|EC\|PGP\|OPENSSH\|ENCRYPTED )?PRIVATE KEY-----` |
| AWS Access Key ID | `(A3T[A-Z0-9]\|AKIA\|AGPA\|AIDA\|AROA\|AIPA\|ANPA\|ANVA\|ASIA)[A-Z0-9]{16}` |
| AWS Secret Access Key | `(?i)aws(.{0,20})?['"][0-9a-zA-Z/+]{40}['"]` |
| GitHub Classic PAT | `ghp_[0-9a-zA-Z]{36}` |
| GitHub Fine-Grained PAT | `github_pat_[0-9a-zA-Z_]{82}` |
| GitHub OAuth / App Token | `(gho\|ghu\|ghs\|ghr)_[0-9a-zA-Z]{36}` |
| Slack Token | `xox[baprs]-[0-9a-zA-Z-]{10,48}` |
| Stripe Live Secret Key | `sk_live_[0-9a-zA-Z]{24,}` |
| Google / Firebase API Key | `AIza[0-9A-Za-z\-_]{35}` |
| Chuỗi kết nối DB chứa mật khẩu | `(postgres\|postgresql\|mysql\|mongodb\+srv\|redis)://[^:\s/]+:[^@\s]+@` |
| Phép gán biến bí mật tổng quát | `(?i)(api_key\|apikey\|api-key\|secret\|password\|passwd\|auth_token\|access_token)(.{0,20})?['"][0-9a-zA-Z\-_/+]{24,}['"]` |

## 3. Quy Tắc Loại Trừ Cảnh Báo Giả (False Positives)

Trước khi kết luận là rò rỉ thật, đối chiếu các dấu hiệu an toàn sau:

1. **Giá trị đọc từ môi trường:** Mã nguồn tham chiếu động như `process.env.API_KEY`, `os.getenv("SECRET")`, `${{ secrets.TOKEN }}` không phải secret gán cứng.
2. **Giá trị giữ chỗ (Placeholder):** Chuỗi chứa rõ các từ như `your_api_key`, `YOUR_TOKEN_HERE`, `<SECRET>`, `changeme`, `dummy`, `example`, `placeholder`, hoặc chuỗi lặp ký tự (`xxxxxx`, `1234567890`).
3. **Dữ liệu kiểm thử giả lập:** Tệp nằm trong `tests/`, `__tests__/`, `fixtures/`, `mocks/` có ghi chú rõ là giá trị giả (vẫn chặn nếu khớp chữ ký khóa thật đang hoạt động như `AKIA...` hoặc `-----BEGIN PRIVATE KEY-----` không đánh dấu test).

## 4. Lưu Ý Khi Secret Từng Lỡ Bị Commit Trước Đó

Nếu phát hiện một khóa thật đã nằm sẵn trong lịch sử commit cũ (không chỉ ở thay đổi hiện tại):

1. Cảnh báo ngay cho người dùng rằng việc xóa tệp hoặc thêm vào `.gitignore` ở commit mới **không xóa secret khỏi lịch sử Git**.
2. Khuyến nghị **thu hồi và xoay vòng (revoke/rotate) khóa bị lộ ngay lập tức** trên trang quản trị nhà cung cấp, sau đó mới cân nhắc làm sạch lịch sử bằng `git-filter-repo` hoặc BFG Repo-Cleaner nếu cần.
