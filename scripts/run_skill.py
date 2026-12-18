#!/usr/bin/env python3
"""Python runner and input validator for ops-secrets-env-vault-hygiene."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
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
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def export_markdown_report(payload: Dict[str, Any], out_path: Path) -> None:
    """Write a complete Markdown audit and checklist report to disk."""
    validation = validate_payload(payload)
    sections = [
        render_runbook(payload),
        "",
        "## Readiness Assessment",
        f"- Ready: {validation['ready']}",
        f"- Readiness Score: {validation['readinessPercent']}%",
        f"- Missing Fields: {', '.join(validation['missingFields']) or 'None'}",
        "",
        "## Key Rules & Guardrails",
    ]
    for rule in SKILL_SPEC["rules"]:
        sections.append(f"- {rule}")
    sections.append("")
    sections.append("## Common Pitfalls")
    for pitfall in SKILL_SPEC["pitfalls"]:
        sections.append(f"- {pitfall}")
    out_path.write_text("\n".join(sections) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
