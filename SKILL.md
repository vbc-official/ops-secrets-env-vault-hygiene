---
name: ops-secrets-env-vault-hygiene
description: >-
  Kích hoạt khi: Phát hiện tệp .env, khóa API, mật khẩu DB hoặc chứng chỉ riêng tư từng bị đẩy nhầm lên kho Git. Thiết lập quy trình quản lý bí mật (Secrets Management) chuẩn mực: loại bỏ khóa bí mật khỏi Git history, phân tách biến môi trường theo từng môi trường, sử dụng Secret Manager (Infisical, Doppler, Vault hoặc GitHub Secrets) và quy trình xoay vòng khóa (Key Rotation). Đầu ra: Báo cáo quét Gitleaks/Trufflehog toàn bộ repository (0 secrets active còn sót).
---

# Quản lý khóa bí mật, biến môi trường .env và xoay vòng API Key an toàn

> **Nhóm chuyên môn:** Hạ tầng Cloud, VPS, DevOps & SecOps | **Repository:** `vbc-official/ops-secrets-env-vault-hygiene`

## 1. Khi nào kích hoạt
- Phát hiện tệp .env, khóa API, mật khẩu DB hoặc chứng chỉ riêng tư từng bị đẩy nhầm lên kho Git.
- Đội nhóm đang chia sẻ tệp .env qua tin nhắn chat rời rạc, khó kiểm soát khi có nhân sự nghỉ việc.
- Cần chuẩn hóa quy trình xoay vòng (rotate) khóa bí mật định kỳ hoặc khẩn cấp khi nghi ngờ rò rỉ.

## 2. Căn cứ pháp lý & Chuẩn nghiệp vụ
- OWASP Secrets Management Cheat Sheet về lưu trữ, truyền tải và xoay vòng khóa bí mật.
- 12-Factor App (Factor III: Config) về tách biệt hoàn toàn cấu hình khỏi mã nguồn.
- NIST SP 800-57 (Recommendation for Key Management) về vòng đời và thay thế khóa mã hóa.

## 3. Dữ liệu đầu vào cần thu thập
| Thông tin cần có | Mô tả & Yêu cầu cụ thể |
| :--- | :--- |
| **Danh mục Secrets hiện có** | Database URL, JWT Secret, API Key thanh toán/AI/Email, SSH Private Key, Webhook Secret. |
| **Kho mã nguồn Git** | Danh sách repository cần rà soát lịch sử commit bằng gitleaks hoặc trufflehog. |
| **Công cụ quản lý tập trung** | Giải pháp dự kiến (Infisical, Doppler, AWS Secrets Manager, HashiCorp Vault hoặc GitHub Environments). |
| **Danh sách nhân sự được cấp quyền** | Ai có quyền xem/sửa biến môi trường của Dev, Staging và Production. |

## 4. Quy trình thực hiện từng bước
### Bước 1: Quét và dọn sạch khóa bí mật đã lộ trong Git
  - Chạy gitleaks detect hoặc trufflehog trên toàn bộ lịch sử Git của các repository để phát hiện khóa bị commit nhầm trong quá khứ.
  - Nguyên tắc bắt buộc: MỌI khóa từng bị đẩy lên Git (kể cả repo private) phải được coi là đã lộ, tiến hành thu hồi/đổi khóa mới ngay trước khi dùng git-filter-repo làm sạch lịch sử.

### Bước 2: Chuẩn hóa tệp .env.example và .gitignore
  - Đảm bảo .gitignore luôn chặn .env, .env.*, *.pem, *.key (chỉ giữ lại .env.example chứa tên biến và mô tả cấu trúc, không chứa giá trị thật).
  - Tách biệt hoàn toàn khóa bí mật giữa môi trường Dev, Staging và Production; tuyệt đối không dùng chung Database hoặc khóa thanh toán thật trên môi trường Dev.

### Bước 3: Đưa Secrets vào hệ thống quản lý tập trung
  - Thiết lập Secret Manager (như Infisical self-host/cloud, Doppler hoặc GitHub Actions Environments Secrets) để cấp phát biến môi trường động khi build/deploy.
  - Phân quyền theo nguyên tắc tối thiểu: lập trình viên chỉ xem được khóa Dev/Staging, chỉ pipeline CI/CD và Lead Ops truy cập được khóa Production.

### Bước 4: Cài đặt chốt chặn tự động (Pre-commit & CI Secret Scanning)
  - Cài đặt pre-commit hook với gitleaks tại máy lập trình viên và bật GitHub Secret Scanning / Push Protection trên kho lưu trữ.
  - Tích hợp bước quét secrets tự động trong pipeline CI để chặn PR nếu phát hiện chuỗi giống API Key.

### Bước 5: Xây dựng quy trình xoay vòng khóa (Key Rotation) không gián đoạn
  - Áp dụng cơ chế Dual-Key (cho phép cả khóa cũ và khóa mới hoạt động song song trong thời gian chuyển tiếp) đối với JWT secret hoặc Webhook secret.
  - Lập lịch xoay vòng định kỳ (90-180 ngày) hoặc xoay vòng khẩn cấp ngay khi có nhân sự kỹ thuật nghỉ việc.

## 5. Công thức & Quy tắc kiểm soát
- Quy tắc Bất biến Git: Xóa commit bằng git revert KHÔNG xóa được khóa khỏi lịch sử Git; phải tạo khóa mới và vô hiệu hóa khóa cũ.
- Không bao giờ nhúng biến môi trường bí mật (DB_PASSWORD, SECRET_KEY) vào biến NEXT_PUBLIC_* hoặc VITE_* vì chúng sẽ bị đóng gói thẳng vào mã JavaScript trình duyệt.
- Khóa JWT/Encryption phải có độ dài tối thiểu 32 bytes ngẫu nhiên (sinh bằng openssl rand -base64 32).

## 6. Lỗi thường gặp & Checklist nghiệm thu
### Lỗi thực tế cần tránh
- [!] Chỉ xóa file .env ở commit mới nhất mà quên đổi API Key cũ vẫn còn nằm trong lịch sử git log.
- [!] Gắn tiền tố công khai của framework frontend (NEXT_PUBLIC_, REACT_APP_) cho API key bí mật của OpenAI/Stripe/AWS.
- [!] Gửi file .env Production qua Zalo/Slack không mã hóa và lưu giữ vĩnh viễn trong lịch sử chat.

### Checklist đầu ra bắt buộc
- [ ] Báo cáo quét Gitleaks/Trufflehog toàn bộ repository (0 secrets active còn sót).
- [ ] Tệp .gitignore và .env.example chuẩn hóa trong mỗi dự án.
- [ ] Kho lưu trữ Secrets tập trung (Vault/Infisical/GitHub Secrets) đã phân quyền theo môi trường.
- [ ] Quy trình Key Rotation định kỳ và danh sách hành động khi thu hồi quyền nhân sự.
