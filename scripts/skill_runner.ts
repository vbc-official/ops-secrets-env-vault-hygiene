import fs from "node:fs";
import path from "node:path";

export interface SkillInputSpec {
  field: string;
  detail: string;
}

export interface WorkflowStepSpec {
  stepTitle: string;
  actions: string[];
}

export interface SkillSpecification {
  id: string;
  slug: string;
  title: string;
  description: string;
  category: string;
  language: string;
  inputsRequired: SkillInputSpec[];
  workflowSteps: WorkflowStepSpec[];
  rules: string[];
  pitfalls: string[];
  checklist: string[];
}

export interface ValidationSummary {
  slug: string;
  ready: boolean;
  readinessPercent: number;
  presentFields: string[];
  missingFields: string[];
}

export const SKILL_SPEC: SkillSpecification = {
  "id": "436",
  "slug": "ops-secrets-env-vault-hygiene",
  "title": "Quản lý khóa bí mật, biến môi trường .env và xoay vòng API Key an toàn",
  "description": "Thiết lập quy trình quản lý bí mật (Secrets Management) chuẩn mực: loại bỏ khóa bí mật khỏi Git history, phân tách biến môi trường theo từng môi trường, sử dụng Secret Manager (Infisical, Doppler, Vault hoặc GitHub Secrets) và quy trình xoay vòng khóa (Key Rotation).",
  "category": "Hạ tầng Cloud, VPS, DevOps & SecOps",
  "language": "vi",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Danh mục Secrets hiện có",
      "detail": "Database URL, JWT Secret, API Key thanh toán/AI/Email, SSH Private Key, Webhook Secret."
    },
    {
      "field": "Kho mã nguồn Git",
      "detail": "Danh sách repository cần rà soát lịch sử commit bằng gitleaks hoặc trufflehog."
    },
    {
      "field": "Công cụ quản lý tập trung",
      "detail": "Giải pháp dự kiến (Infisical, Doppler, AWS Secrets Manager, HashiCorp Vault hoặc GitHub Environments)."
    },
    {
      "field": "Danh sách nhân sự được cấp quyền",
      "detail": "Ai có quyền xem/sửa biến môi trường của Dev, Staging và Production."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Quét và dọn sạch khóa bí mật đã lộ trong Git",
      "actions": [
        "Chạy gitleaks detect hoặc trufflehog trên toàn bộ lịch sử Git của các repository để phát hiện khóa bị commit nhầm trong quá khứ.",
        "Nguyên tắc bắt buộc: MỌI khóa từng bị đẩy lên Git (kể cả repo private) phải được coi là đã lộ, tiến hành thu hồi/đổi khóa mới ngay trước khi dùng git-filter-repo làm sạch lịch sử."
      ]
    },
    {
      "stepTitle": "Chuẩn hóa tệp .env.example và .gitignore",
      "actions": [
        "Đảm bảo .gitignore luôn chặn .env, .env.*, *.pem, *.key (chỉ giữ lại .env.example chứa tên biến và mô tả cấu trúc, không chứa giá trị thật).",
        "Tách biệt hoàn toàn khóa bí mật giữa môi trường Dev, Staging và Production; tuyệt đối không dùng chung Database hoặc khóa thanh toán thật trên môi trường Dev."
      ]
    },
    {
      "stepTitle": "Đưa Secrets vào hệ thống quản lý tập trung",
      "actions": [
        "Thiết lập Secret Manager (như Infisical self-host/cloud, Doppler hoặc GitHub Actions Environments Secrets) để cấp phát biến môi trường động khi build/deploy.",
        "Phân quyền theo nguyên tắc tối thiểu: lập trình viên chỉ xem được khóa Dev/Staging, chỉ pipeline CI/CD và Lead Ops truy cập được khóa Production."
      ]
    },
    {
      "stepTitle": "Cài đặt chốt chặn tự động (Pre-commit & CI Secret Scanning)",
      "actions": [
        "Cài đặt pre-commit hook với gitleaks tại máy lập trình viên và bật GitHub Secret Scanning / Push Protection trên kho lưu trữ.",
        "Tích hợp bước quét secrets tự động trong pipeline CI để chặn PR nếu phát hiện chuỗi giống API Key."
      ]
    },
    {
      "stepTitle": "Xây dựng quy trình xoay vòng khóa (Key Rotation) không gián đoạn",
      "actions": [
        "Áp dụng cơ chế Dual-Key (cho phép cả khóa cũ và khóa mới hoạt động song song trong thời gian chuyển tiếp) đối với JWT secret hoặc Webhook secret.",
        "Lập lịch xoay vòng định kỳ (90-180 ngày) hoặc xoay vòng khẩn cấp ngay khi có nhân sự kỹ thuật nghỉ việc."
      ]
    }
  ],
  "rules": [
    "Quy tắc Bất biến Git: Xóa commit bằng git revert KHÔNG xóa được khóa khỏi lịch sử Git; phải tạo khóa mới và vô hiệu hóa khóa cũ.",
    "Không bao giờ nhúng biến môi trường bí mật (DB_PASSWORD, SECRET_KEY) vào biến NEXT_PUBLIC_* hoặc VITE_* vì chúng sẽ bị đóng gói thẳng vào mã JavaScript trình duyệt.",
    "Khóa JWT/Encryption phải có độ dài tối thiểu 32 bytes ngẫu nhiên (sinh bằng openssl rand -base64 32)."
  ],
  "pitfalls": [
    "Chỉ xóa file .env ở commit mới nhất mà quên đổi API Key cũ vẫn còn nằm trong lịch sử git log.",
    "Gắn tiền tố công khai của framework frontend (NEXT_PUBLIC_, REACT_APP_) cho API key bí mật của OpenAI/Stripe/AWS.",
    "Gửi file .env Production qua Zalo/Slack không mã hóa và lưu giữ vĩnh viễn trong lịch sử chat."
  ],
  "checklist": [
    "Báo cáo quét Gitleaks/Trufflehog toàn bộ repository (0 secrets active còn sót).",
    "Tệp .gitignore và .env.example chuẩn hóa trong mỗi dự án.",
    "Kho lưu trữ Secrets tập trung (Vault/Infisical/GitHub Secrets) đã phân quyền theo môi trường.",
    "Quy trình Key Rotation định kỳ và danh sách hành động khi thu hồi quyền nhân sự."
  ]
};

export function createInputTemplate(): Record<string, string> {
  const template: Record<string, string> = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    template[item.field] = "";
  }
  return template;
}

export function validateSkillInput(payload: Record<string, unknown>): ValidationSummary {
  const presentFields: string[] = [];
  const missingFields: string[] = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const raw = payload[item.field];
    const hasValue = raw !== undefined && raw !== null && String(raw).trim().length > 0;
    if (hasValue) presentFields.push(item.field);
    else missingFields.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const readinessPercent = total > 0 ? Math.round((presentFields.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missingFields.length === 0, readinessPercent, presentFields, missingFields };
}

function runCli(): void {
  const args = process.argv.slice(2);
  if (args.includes("--checklist")) {
    console.log(SKILL_SPEC.checklist.map((item, idx) => `${idx + 1}. [ ] ${item}`).join("\n"));
    return;
  }
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const outPath = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(outPath, JSON.stringify(createInputTemplate(), null, 2) + "\n", "utf8");
    console.log("Wrote template:", outPath);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const parsed = JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")) as Record<string, unknown>;
    const result = validateSkillInput(parsed);
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    inputs: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (process.argv[1] && process.argv[1].endsWith("skill_runner.ts")) {
  runCli();
}
